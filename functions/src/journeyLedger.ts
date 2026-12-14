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
 * Every subcollection here is erased and exported by ./dataRights.ts.
 */
import { onDocumentCreated } from "firebase-functions/v2/firestore";
import { logger } from "firebase-functions/v2";
import { getFirestore, FieldValue, Timestamp } from "firebase-admin/firestore";
import {
  JOURNEY_EVENT_KINDS,
  applyJourneyEvent,
  normaliseJourneyEvent,
  paidBucketFor,
  type JourneyState,
  type PaidEntry,
} from "./journeyRules";

export const onJourneyEvent = onDocumentCreated(
  "progress/{uid}/journeyEvents/{eventId}",
  async (event) => {
    const snapshot = event.data;
    if (!snapshot) return;
    const { uid, eventId } = event.params;
    const raw = snapshot.data() ?? {};
    const kind = String(raw.kind ?? "");
    const db = getFirestore();
    if (!(JOURNEY_EVENT_KINDS as readonly string[]).includes(kind)) {
      await snapshot.ref.delete().catch(() => {});
      return;
    }
    const nowMs = snapshot.createTime?.toMillis() ?? Date.now();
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

    try {
      await db.runTransaction(async (tx) => {
        const [ledgerSnap, stateSnap, progressSnap, paidSnap] = await Promise.all([
          tx.get(ledgerRef),
          tx.get(stateRef),
          tx.get(progressRef),
          paidRef ? tx.get(paidRef) : Promise.resolve(null),
        ]);
        // A retried trigger: this event is already in the ledger.
        if (ledgerSnap.exists || !progressSnap.exists) return;
        const progress = progressSnap.data() ?? {};
        const points = (progress.pointsData ?? {}) as { totalEarned?: unknown; totalSpent?: unknown };
        const paid = (paidSnap?.exists ? paidSnap.data()?.entries : undefined) as Record<string, PaidEntry> | undefined;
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
    } catch (err) {
      logger.error(`onJourneyEvent: ${kind} failed`, err);
      throw err;
    }
    await snapshot.ref.delete().catch(() => {});
  },
);
