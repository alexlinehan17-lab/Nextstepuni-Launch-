/** Framework-free release metadata shared by the documents and the server. */
export const PRIVACY_POLICY_VERSION = '2026-12-07';
export const TERMS_VERSION = '2026-10-04';
export const PRIVACY_LAST_UPDATED = '7 December 2026';
export const TERMS_LAST_UPDATED = '4 October 2026';
/**
 * Privacy Notice versions an agreement may name and still count. Version 2026-12-07 changed one sentence (web
 * sign-in now lasts until the student signs out), a minor change: earlier agreements to 2026-10-04 still count and no
 * one is asked again (Alex, 7 December 2026). An app build that still carries 2026-10-04 (iOS build 18) records
 * that version, which is the one its student read.
 */
export const ACCEPTED_PRIVACY_VERSIONS: readonly string[] = [PRIVACY_POLICY_VERSION, '2026-10-04'];

export interface LegalAcceptance {
  privacyVersion: string;
  termsVersion: string;
  acceptedAt: unknown;
  method: 'explicit-checkbox';
  studentAgeConfirmed: boolean;
}

export function hasCurrentLegalAcceptance(value: unknown, student: boolean): value is LegalAcceptance {
  if (!value || typeof value !== 'object') return false;
  const record = value as Partial<LegalAcceptance>;
  return typeof record.privacyVersion === 'string' && ACCEPTED_PRIVACY_VERSIONS.includes(record.privacyVersion)
    && record.termsVersion === TERMS_VERSION
    && record.acceptedAt != null
    && record.method === 'explicit-checkbox'
    && (!student || record.studentAgeConfirmed === true);
}

export function validLegalAgreementRequest(value: unknown, student: boolean): boolean {
  if (!value || typeof value !== 'object' || Array.isArray(value)) return false;
  const request = value as Record<string, unknown>;
  const keys = ['privacyVersion', 'termsVersion', 'agreeTerms', 'acknowledgePrivacy', 'studentAgeConfirmed'];
  return Object.keys(request).every(key => keys.includes(key))
    && typeof request.privacyVersion === 'string' && ACCEPTED_PRIVACY_VERSIONS.includes(request.privacyVersion)
    && request.termsVersion === TERMS_VERSION
    && request.agreeTerms === true
    && request.acknowledgePrivacy === true
    && typeof request.studentAgeConfirmed === 'boolean'
    && (!student || request.studentAgeConfirmed === true);
}
