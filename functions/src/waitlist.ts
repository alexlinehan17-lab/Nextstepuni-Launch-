import { createHash } from "node:crypto";
import { FieldValue, getFirestore } from "firebase-admin/firestore";
import { HttpsError, onCall } from "firebase-functions/v2/https";
import { CALLABLE_OPTIONS } from "./security";

const hash = (value: string) => createHash("sha256").update(value).digest("hex");
const windowMs = 10 * 60 * 1000;

function normalizeEmail(value: unknown): string {
  const email = typeof value === "string" && value.length <= 320 ? value.trim().toLowerCase() : "";
  const [local, domain, extra] = email.split("@");
  if (
    email.length > 254 || !domain || extra !== undefined ||
    !local || local.length > 64 || local.startsWith(".") || local.endsWith(".") ||
    local.includes("..") || !/^[a-z0-9.!#$%&'*+/=?^_`{|}~-]+$/.test(local) ||
    !domain.includes(".") ||
    !domain.split(".").every(label => /^[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?$/.test(label))
  ) {
    throw new HttpsError("invalid-argument", "Enter a valid email address.");
  }
  return email;
}

/** Public beta launch notification only. Never return whether an address was already on the list. */
export const joinWaitlist = onCall({ ...CALLABLE_OPTIONS, maxInstances: 5 }, async request => {
  const email = normalizeEmail(request.data?.email);
  const db = getFirestore();
  const entry = db.collection("waitlist").doc(hash(email));
  // A bounded set of counters, separate from sign-ups. Leave room for shared school networks.
  const bucket = hash(request.rawRequest.ip || "unknown").slice(0, 5);
  const counter = db.collection("waitlistRateLimits").doc(bucket);
  const window = Math.floor(Date.now() / windowMs);
  await db.runTransaction(async tx => {
    const [rate, existing] = await tx.getAll(counter, entry);
    const count = rate.get("window") === window ? rate.get("count") : 0;
    if (count >= 60) throw new HttpsError("resource-exhausted", "Please try again in a few minutes.");
    tx.set(counter, { window, count: count + 1 });
    if (!existing.exists) tx.create(entry, { email, createdAt: FieldValue.serverTimestamp() });
  });
  return { ok: true };
});
