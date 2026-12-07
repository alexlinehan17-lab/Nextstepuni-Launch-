/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 */
import { afterEach, describe, expect, it, vi } from 'vitest';

import { SHOP_CATALOG } from '@/islandShopData';
import { getJourneyV2BasePrice } from '@/journeyEconomyConfig';
import { KUDOS_MESSAGES } from '@/kudosData';
import {
  GIFTABLE_ITEM_PRICES,
  KUDOS_MESSAGE_IDS,
  giftPrice,
  isKudosMessageId,
} from '@/functions/src/peerInteractionPolicy';
import {
  MAX_PASSWORD_LENGTH as SERVER_MAX_PASSWORD_LENGTH,
  MIN_PASSWORD_LENGTH as SERVER_MIN_PASSWORD_LENGTH,
  RESET_LIFETIME_SECONDS,
  hashTemporaryPassword,
  resetSessionIsEligible,
  validateNewPassword,
} from '@/functions/src/passwordResetPolicy';
import {
  MAX_PASSWORD_LENGTH as CLIENT_MAX_PASSWORD_LENGTH,
  MIN_PASSWORD_LENGTH as CLIENT_MIN_PASSWORD_LENGTH,
  passwordLengthError,
} from '@/utils/passwordPolicy';
import { clearLocalSessionData, ORAL_TAKES_CLEAR_WAIT_MS } from '@/utils/sessionPrivacy';

describe('password-reset policy', () => {
  it('keeps the client and callable length policy aligned', () => {
    expect(CLIENT_MIN_PASSWORD_LENGTH).toBe(SERVER_MIN_PASSWORD_LENGTH);
    expect(CLIENT_MAX_PASSWORD_LENGTH).toBe(SERVER_MAX_PASSWORD_LENGTH);
    expect(validateNewPassword('a'.repeat(SERVER_MIN_PASSWORD_LENGTH - 1))).toBeTruthy();
    expect(passwordLengthError('a'.repeat(CLIENT_MIN_PASSWORD_LENGTH - 1))).toBeTruthy();
    expect(validateNewPassword('a'.repeat(SERVER_MIN_PASSWORD_LENGTH))).toBeNull();
    expect(passwordLengthError('a'.repeat(CLIENT_MIN_PASSWORD_LENGTH))).toBeNull();
    expect(validateNewPassword('a'.repeat(SERVER_MAX_PASSWORD_LENGTH + 1))).toBeTruthy();
  });

  it('accepts only the reset session that was issued and has not expired', () => {
    const resetAt = 1_000;
    const expiresAt = resetAt + RESET_LIFETIME_SECONDS;
    expect(resetSessionIsEligible(resetAt, expiresAt, resetAt, expiresAt)).toBe(true);
    expect(resetSessionIsEligible(resetAt, expiresAt, resetAt - 1, resetAt + 1)).toBe(false);
    expect(resetSessionIsEligible(resetAt, expiresAt, resetAt, expiresAt + 1)).toBe(false);
    expect(resetSessionIsEligible('1000', expiresAt, resetAt, resetAt)).toBe(false);
  });

  it('stores only a deterministic hash for temporary-password reuse detection', () => {
    const hash = hashTemporaryPassword('temporary-password');
    expect(hash).toMatch(/^[a-f0-9]{64}$/);
    expect(hash).not.toContain('temporary-password');
    expect(hashTemporaryPassword('temporary-password')).toBe(hash);
    expect(hashTemporaryPassword('different-password')).not.toBe(hash);
  });
});

describe('server-owned peer interaction catalogues', () => {
  it('accepts exactly the kudos choices shown by the student UI', () => {
    expect([...KUDOS_MESSAGE_IDS].sort()).toEqual(KUDOS_MESSAGES.map(message => message.id).sort());
    for (const message of KUDOS_MESSAGES) expect(isKudosMessageId(message.id)).toBe(true);
    expect(isKudosMessageId('custom-message')).toBe(false);
  });

  it('accepts exactly the non-exclusive low-cost decorations shown as giftable', () => {
    const clientGiftable = SHOP_CATALOG
      .filter(item => item.type === 'decoration'
        && getJourneyV2BasePrice(item) <= 50
        && !item.exclusiveTo)
      .map(item => [item.id, getJourneyV2BasePrice(item)] as const)
      .sort(([left], [right]) => left.localeCompare(right));
    const serverGiftable = Object.entries(GIFTABLE_ITEM_PRICES)
      .sort(([left], [right]) => left.localeCompare(right));

    expect(serverGiftable).toEqual(clientGiftable);
    for (const [itemId, price] of serverGiftable) expect(giftPrice(itemId)).toBe(price);
    expect(giftPrice('building-castle')).toBeNull();
    expect(giftPrice('__proto__')).toBeNull();
  });
});

describe('shared-device privacy', () => {
  afterEach(() => {
    window.localStorage.clear();
    window.sessionStorage.clear();
  });
  it('preserves only anonymous daily-game history on an unauthenticated boot', async () => {
    const publicKeys = [
      'nextstepuni.certle.v2', 'nextstepuni.certle.stats.v1',
      'nextstepuni.certle.draft:2026-09-12:bio-2025-hl-q3-c', 'landing.today.v1',
    ];
    const privateKeys = [
      'student-draft', 'nextstepuni.certle.account',
      'nextstepuni.certle.v2.backup', 'nextstepuni.certle.draft:student',
    ];
    for (const key of [...publicKeys, ...privateKeys]) window.localStorage.setItem(key, key);
    window.sessionStorage.setItem('student-session', 'private');

    await clearLocalSessionData({ preservePublicGames: true });

    for (const key of publicKeys) expect(window.localStorage.getItem(key)).toBe(key);
    for (const key of privateKeys) expect(window.localStorage.getItem(key)).toBeNull();
    expect(window.sessionStorage.length).toBe(0);
    // Explicit sign-out/reset/deletion must also erase the public game. Nothing
    // captured by the boot cleanup can resurrect it after a full clear.
    await clearLocalSessionData();
    expect(window.localStorage.length).toBe(0);
  });
  it('never holds up start-up when the browser database refuses or never answers', async () => {
    // Start-up waits for this before it shows the sign-in screen: a database that threw or never answered left the
    // app blank in Safari (7 December 2026).
    const real = Object.getOwnPropertyDescriptor(window, 'indexedDB');
    try {
      Object.defineProperty(window, 'indexedDB', { configurable: true, value: { deleteDatabase: () => { throw new DOMException('blocked', 'SecurityError'); } } });
      await expect(clearLocalSessionData()).resolves.toBeUndefined();
      vi.useFakeTimers();
      Object.defineProperty(window, 'indexedDB', { configurable: true, value: { deleteDatabase: () => ({}) } });
      const cleared = clearLocalSessionData();
      await vi.advanceTimersByTimeAsync(ORAL_TAKES_CLEAR_WAIT_MS);
      await expect(cleared).resolves.toBeUndefined();
    } finally {
      vi.useRealTimers();
      if (real) Object.defineProperty(window, 'indexedDB', real); else delete (window as { indexedDB?: unknown }).indexedDB;
    }
  });
  it('removes browser-persistent and tab-persistent account state on exit', async () => {
    window.localStorage.setItem('student-draft', 'private');
    window.sessionStorage.setItem('student-session', 'private');

    await clearLocalSessionData();

    expect(window.localStorage.length).toBe(0);
    expect(window.sessionStorage.length).toBe(0);
  });
});
