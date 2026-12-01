# Isolated design compatibility check

This branch combines serving release c4a532539390ac1c327bc0be01edaf77320c2c9e with approved design 804cc083542a2978019f4476412d1a0412d55e43 for verification only. NEVER merge this branch into main: #432 still requires Alex's separate approval.

The library is byte-for-byte the design version. Its derived first available topic already supersedes the older library's asynchronous selection repair. vaultDeepLink retains the design's in-place link reader and adds the serving repair's exact booklet identity. All other code is the ordinary merge result. The sample account is seeded only on localhost with the complete subject list so the own-subject picker can be exercised for all decks. No production account is read or written.
