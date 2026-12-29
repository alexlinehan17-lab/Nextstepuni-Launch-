/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * SEC recordings and videos that live cards (or the Topic Atlas) play and that
 * have no verified copy in Firebase Storage yet. Until one has a copy, its
 * cards play the SEC's own address, as before.
 *
 * This list only shrinks. A recording comes off it in the same change that
 * uploads it (scripts/markbank/audio-hosting/host_audio.py extends
 * audio-manifest.json and components/MarkBank/hostedAudio.json); a card whose
 * recording is neither hosted nor listed here fails
 * test/markBankHostedAudio.test.tsx. Entries may be added only by a
 * coordinator ruling recorded beside them; otherwise upload the recording,
 * never add to this list to make that test pass.
 */
export const HOSTED_AUDIO_MISSING: readonly string[] = [
  'video/2015/LC462CLPO31EV.mp4', // Recorded exception, coordinator ruling 19 Nov 2026: LCVP Link Modules video (#374), SEC archive blocked since 19 Nov 11:19 UTC; owner: audio-hosting lane.
  'video/2016/LC462CLP031EV.mp4', // Recorded exception, coordinator ruling 19 Nov 2026: LCVP Link Modules video (#374), SEC archive blocked since 19 Nov 11:19 UTC; owner: audio-hosting lane.
  'video/2017/LC462CLP031EV.mp4', // Recorded exception, coordinator ruling 19 Nov 2026: LCVP Link Modules video (#374), SEC archive blocked since 19 Nov 11:19 UTC; owner: audio-hosting lane.
  'video/2018/LC462CLP031EV.mp4', // Recorded exception, coordinator ruling 19 Nov 2026: LCVP Link Modules video (#374), SEC archive blocked since 19 Nov 11:19 UTC; owner: audio-hosting lane.
  'video/2019/LC462CLP031EV.mp4', // Recorded exception, coordinator ruling 19 Nov 2026: LCVP Link Modules video (#374), SEC archive blocked since 19 Nov 11:19 UTC; owner: audio-hosting lane.
  'video/2020/LC462CLP031EV.mp4', // Recorded exception, coordinator ruling 19 Nov 2026: LCVP Link Modules video (#374), SEC archive blocked since 19 Nov 11:19 UTC; owner: audio-hosting lane.
  'video/2021/LC462CLP031EV.mov', // Recorded exception, coordinator ruling 19 Nov 2026: LCVP Link Modules video (#374), SEC archive blocked since 19 Nov 11:19 UTC; owner: audio-hosting lane.
  'video/2022/LC462CLP031EV.mov', // Recorded exception, coordinator ruling 19 Nov 2026: LCVP Link Modules video (#374), SEC archive blocked since 19 Nov 11:19 UTC; owner: audio-hosting lane.
  'video/2023/LC462CLP031EV.mov', // Recorded exception, coordinator ruling 19 Nov 2026: LCVP Link Modules video (#374), SEC archive blocked since 19 Nov 11:19 UTC; owner: audio-hosting lane.
  'video/2023/LC462CLP031EV-deferred.mov', // Coordinator ruling 19 Nov 2026 (CARD-STANDARD 10g): SEC archive blocked; owner: audio-hosting lane. Exact deferred identity in saved 10 Nov inventory.
  'video/2024/LC462CLP031EV.mov', // Recorded exception, coordinator ruling 19 Nov 2026: LCVP Link Modules video (#374), SEC archive blocked since 19 Nov 11:19 UTC; owner: audio-hosting lane.
  'video/2025/LC462CLP031EV.mov', // Recorded exception, coordinator ruling 19 Nov 2026: LCVP Link Modules video (#374), SEC archive blocked since 19 Nov 11:19 UTC; owner: audio-hosting lane.
  // SEC archive blocked; audio-hosting lane owns upload (19 Nov 2026, CARD-STANDARD 10g).
  'video/2014/LC462CLP031EV.mp4',
  'video/2010/LC462CLP031EV.mov', // SEC archive blocked; owner: audio-hosting lane; CARD-STANDARD 10g, coordinator ruling 19 Nov 2026 (new LCVP sitting, 30 Nov).
  'video/2011/LC462CLP031EV.mp4', // SEC archive blocked; owner: audio-hosting lane; CARD-STANDARD 10g, coordinator ruling 19 Nov 2026 (new LCVP sitting, 30 Nov).
  'video/2012/LC462CLP031EV.mov', // SEC archive blocked; owner: audio-hosting lane; CARD-STANDARD 10g, coordinator ruling 19 Nov 2026 (new LCVP sitting, 30 Nov).
  'video/2013/LC462CLP031EV.mp4', // SEC archive blocked; owner: audio-hosting lane; CARD-STANDARD 10g, coordinator ruling 19 Nov 2026 (new LCVP sitting, 30 Nov).
];
