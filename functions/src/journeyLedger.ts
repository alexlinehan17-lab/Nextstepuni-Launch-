/**
 * The Journey Points ledger (Alex, 4 December 2026).
 *
 * The app writes what happened to progress/{uid}/journeyEvents/{id} (shape
 * checked in firestore.rules). This trigger applies the rules in
 * ./journeyRules.ts in one transaction:
 *  - progress/{uid}/journeyLedger/{id}: the lines the student sees under
 *    "Where your points came from", including the ones that paid nothing and why;
 *  - progress/{uid}/journey/state: the streak and today's counts;
 *  - progress/{uid}/journeyPaid/{bucket}: what has paid once (past questions,
 *    papers, listenings);
 *  - progress/{uid}.pointsData: the totals, by FieldValue.increment.
 * The app never sends a points figure. The event's server receipt time decides
 * the Irish day, so changing the phone's date does nothing.
 *
 * An event whose trigger fails stays in journeyEvents (it is deleted only once it
 * is in the ledger), and the trigger is not retried. So before each new event the
 * student's waiting ones are applied first, oldest first, each at the time it was
 * received (22 December 2026: the database had refused 31 events from five
 * students, and nothing picked them up again).
 *
 * Two kinds come only from the server (firestore.rules refuses them from the app):
 * "gift", points from Nextstepuni as one ledger line, and "replay", which does
 * nothing but apply the waiting events.
 *
 * Every subcollection here is erased and exported by ./dataRights.ts.
 */
import { onDocumentCreated } from "firebase-functions/v2/firestore";
import { logger } from "firebase-functions/v2";
import { getFirestore, FieldValue, Timestamp, type DocumentData, type Firestore } from "firebase-admin/firestore";
import {
  JOURNEY_EVENT_KINDS,
  JOURNEY_SERVER_KINDS,
  applyJourneyEvent,
  giftLine,
  irishDay,
  normaliseJourneyEvent,
  paidBucketFor,
  replayOrder,
  type JourneyState,
  type PaidEntry,
} from "./journeyRules";

/**
 * A waiting event younger than this is left to its own trigger, which is probably
 * still running. Applying it here as well would do no harm (the ledger line makes
 * every event pay once), so this only saves work when several arrive together.
 */
const REPLAY_GRACE_MS = 20_000;
/** The most waiting events read at once: the newest, which are the ones that can still be applied. */
const REPLAY_LIMIT = 300;
/** How long one run may spend on waiting events before it applies the new one. */
const REPLAY_BUDGET_MS = 30_000;

const isAppKind = (kind: string) => (JOURNEY_EVENT_KINDS as readonly string[]).includes(kind);
const isServerKind = (kind: string) => (JOURNEY_SERVER_KINDS as readonly string[]).includes(kind);

export const onJourneyEvent = onDocumentCreated(
  "progress/{uid}/journeyEvents/{eventId}",
  async (event) => {
    const snapshot = event.data;
    if (!snapshot) return;
    const { uid, eventId } = event.params;
    const raw = snapshot.data() ?? {};
    const kind = String(raw.kind ?? "");
    const db = getFirestore();
    if (!isAppKind(kind) && !isServerKind(kind)) {
      await snapshot.ref.delete().catch(() => {});
      return;
    }
    const nowMs = snapshot.createTime?.toMillis() ?? Date.now();
    await replayWaiting(db, uid, eventId, nowMs);
    try {
      if (kind === "gift") await applyGift(db, uid, eventId, raw, nowMs);
      else if (isAppKind(kind)) await applyEvent(db, uid, eventId, raw, nowMs);
    } catch (err) {
      logger.error(`onJourneyEvent: ${kind} failed`, err);
      throw err;
    }
    await snapshot.ref.delete().catch(() => {});
  },
);

/**
 * Applies the student's waiting events, oldest first, each at the time the server
 * received it. Nothing here ever stops the new event: an event that cannot be
 * applied is logged and left where it is, and so is one older than the newest
 * event already applied (the streak and the week have moved past it; it stays in
 * journeyEvents, where it can be found and put right by hand).
 */
async function replayWaiting(db: Firestore, uid: string, currentId: string, nowMs: number): Promise<void> {
  try {
    // Events from the app carry createdAt; the server's own two kinds do not, and are not replayed.
    const found = await db.collection(`progress/${uid}/journeyEvents`).orderBy("createdAt", "desc").limit(REPLAY_LIMIT).get();
    const waiting = found.docs.filter(
      (doc) =>
        doc.id !== currentId &&
        isAppKind(String(doc.data().kind ?? "")) &&
        doc.createTime.toMillis() <= nowMs - REPLAY_GRACE_MS,
    );
    if (waiting.length === 0) return;
    // The newest event already applied. A gift does not count: it changes no state.
    const recent = await db.collection(`progress/${uid}/journeyLedger`).orderBy("at", "desc").limit(10).get();
    const last = recent.docs.find((doc) => !isServerKind(String(doc.data().kind ?? "")));
    const lastAt = last?.data().at as Timestamp | undefined;
    const order = replayOrder(
      waiting.map((doc) => ({ id: doc.id, ms: doc.createTime.toMillis() })),
      lastAt ? lastAt.toMillis() : 0,
      nowMs - REPLAY_GRACE_MS,
    );
    const started = Date.now();
    for (const id of order) {
      if (Date.now() - started > REPLAY_BUDGET_MS) break;
      const doc = waiting.find((item) => item.id === id);
      if (!doc) continue;
      try {
        await applyEvent(db, uid, doc.id, doc.data(), doc.createTime.toMillis());
        await doc.ref.delete().catch(() => {});
      } catch (err) {
        logger.error(`onJourneyEvent: replay of ${String(doc.data().kind ?? "")} failed`, err);
      }
    }
  } catch (err) {
    logger.error("onJourneyEvent: the waiting events could not be read", err);
  }
}

/** One event from the app, applied by the rules in one transaction. `nowMs` is when the server received it. */
async function applyEvent(db: Firestore, uid: string, eventId: string, raw: DocumentData, nowMs: number): Promise<void> {
  const kind = String(raw.kind ?? "");
  // Refs and topics become map-safe keys, exactly as the app predicts them.
  const { ref, data } = normaliseJourneyEvent({
    kind,
    ref: String(raw.ref ?? ""),
    data: raw.data && typeof raw.data === "object" ? (raw.data as Record<string, unknown>) : {},
  });
  const progressRef = db.doc(`progress/${uid}`);
  const stateRef = db.doc(`progress/${uid}/journey/state`);
  const ledgerRef = db.doc(`progress/${uid}/journeyLedger/${eventId}`);
  const bucket = paidBucketFor(kind);
  const paidRef = bucket ? db.doc(`progress/${uid}/journeyPaid/${bucket}`) : null;

  await db.runTransaction(async (tx) => {
    const [ledgerSnap, stateSnap, progressSnap, paidSnap] = await Promise.all([
      tx.get(ledgerRef),
      tx.get(stateRef),
      tx.get(progressRef),
      paidRef ? tx.get(paidRef) : Promise.resolve(null),
    ]);
    // A retried trigger or a replay: this event is already in the ledger.
    if (ledgerSnap.exists || !progressSnap.exists) return;
    const progress = progressSnap.data() ?? {};
    const points = (progress.pointsData ?? {}) as { totalEarned?: unknown; totalSpent?: unknown };
    const paid = (paidSnap?.exists ? paidSnap.data()?.entries : undefined) as Record<string, PaidEntry> | undefined;
    // What the rules return holds no `undefined`, which the database would refuse
    // (see applyJourneyEvent; test/journeyLedger.test.ts refuses it the same way).
    const outcome = applyJourneyEvent({
      nowMs,
      state: stateSnap.exists ? (stateSnap.data() as JourneyState) : null,
      paid: paid ?? {},
      progress: {
        restDays: progress.subjectProfile?.restDays,
        timetableStreak: progress.timetableStreak,
        earned: Number(points.totalEarned) || 0,
        spent: Number(points.totalSpent) || 0,
      },
      event: { kind, ref, data },
    });
    tx.set(stateRef, outcome.state);
    if (outcome.paid && paidRef) tx.set(paidRef, { entries: outcome.paid }, { merge: true });
    tx.set(ledgerRef, {
      kind,
      ref,
      day: outcome.day,
      at: Timestamp.fromMillis(nowMs),
      lines: outcome.lines,
      jp: outcome.earned,
      spent: outcome.spent,
    });
    // The streak state also sits on progress/{uid}.journey, so the counsellor's
    // dashboard (which reads only that doc) shows the streak the student sees.
    const progressUpdate: Record<string, unknown> = { journey: outcome.state };
    if (outcome.earned > 0 || outcome.spent > 0) {
      Object.assign(progressUpdate, {
        "pointsData.totalEarned": FieldValue.increment(outcome.earned),
        "pointsData.totalSpent": FieldValue.increment(outcome.spent),
        // Mirrors journey/state jt and js, so the app can reconcile its total.
        "pointsData.journeyEarned": FieldValue.increment(outcome.earned),
        "pointsData.journeySpent": FieldValue.increment(outcome.spent),
      });
    }
    tx.update(progressRef, progressUpdate);
  });
}

/**
 * Points from Nextstepuni: one line under "Where your points came from" and the
 * same figure on the student's earned total. The streak, the week's tallies and
 * the journeyEarned mirror are left alone, so the app's own running total is
 * unchanged. Paid once: the ledger line carries the event's id.
 */
async function applyGift(db: Firestore, uid: string, eventId: string, raw: DocumentData, nowMs: number): Promise<void> {
  const line = giftLine(raw.data && typeof raw.data === "object" ? (raw.data as Record<string, unknown>) : {});
  if (!line) return;
  const progressRef = db.doc(`progress/${uid}`);
  const ledgerRef = db.doc(`progress/${uid}/journeyLedger/${eventId}`);
  await db.runTransaction(async (tx) => {
    const [ledgerSnap, progressSnap] = await Promise.all([tx.get(ledgerRef), tx.get(progressRef)]);
    if (ledgerSnap.exists || !progressSnap.exists) return;
    tx.set(ledgerRef, {
      kind: "gift",
      ref: "",
      day: irishDay(nowMs),
      at: Timestamp.fromMillis(nowMs),
      lines: [line],
      jp: line.jp,
      spent: 0,
    });
    tx.update(progressRef, { "pointsData.totalEarned": FieldValue.increment(line.jp) });
  });
}
