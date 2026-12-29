# Temporary development-tool dependency patch

`braces-3.0.4-nextstepuni.1.tgz` is a private local build, **not an upstream npm
release**. It preserves the MIT licence and upstream authorship. Its source is
micromatch/braces PR #72 at `28d440b5dd449dbf1fe6f3506cf94ecca4d02660`:
https://github.com/micromatch/braces/pull/72

The reviewed advisory GHSA-vfj7-8cjw-p6xm has no published patched version as of
3 October 2026. The upstream proposed fix limits nesting to 100 in the parser and
AST walkers and rejects cyclic parent chains. This prevents stack exhaustion in
the build tools used by Tailwind, glob matching and Firebase CLI without a major
Tailwind migration or disabling dependency audits. It is not bundled into the app.

The source revision's 904 upstream tests pass. The repository regression test
checks malicious patterns/direct ASTs, attempts to raise the cap, and ordinary
sets/ranges. Package metadata records provenance. Replace this override with the
official patched release when available.

To reproduce: download the pinned upstream revision; set package.json version to
`3.0.4-nextstepuni.1`, private to true and add the nextstepuniPatch provenance block;
run `npm pack --ignore-scripts`. No library implementation changes are made beyond
the pinned upstream pull request.

## tar 8 / node-gyp compatibility (2 December 2026)

The root override pins official `tar@8.1.6`. Upstream's 8.0.0 release fixes the
symlink containment advisories affecting tar 7, but removes its Node writable
extraction stream: https://github.com/isaacs/node-tar/releases/tag/v8.0.0
This pin includes the fixes in [8.1.4](https://github.com/advisories/GHSA-q6pp-gp3x-fc7h)
and [8.1.5](https://github.com/advisories/GHSA-qxp6-2fh7-hvwj).

`node-gyp-13.0.1-nextstepuni.1.tgz` is a private local compatibility build,
not an upstream release or a fork of the security-sensitive tar implementation.
Its MIT licence and all 109 upstream files remain. Only `lib/install.js` and
`package.json` differ from npm `node-gyp@13.0.1`. The two-line source change in
`node-gyp-tar8.patch` passes the existing checksummed download iterable through
tar 8's `input` option. Filtering, strip count, warnings, checksum verification
and failure cleanup are unchanged. The packaged dependency still names tar 8.0.5.
The root override sets the installed version for all three consumers.
The existing file-based extraction remains unchanged. Capacitor and Firebase
already use compatible file-based promise APIs.

Upstream archive SHA256: `455327cde805c299d5a16603419e106853db5b9257dfb85e44eb7f4ec4d99de5`.
Private archive SHA256: `4cba8eee1b7cc2ba7d01fcff2725d5724d97dd8615d99ce56deed635ebbc1fd7`.
To reproduce: `npm pack node-gyp@13.0.1 --ignore-scripts`; verify that source hash,
extract it, apply `node-gyp-tar8.patch`, and copy the recorded version/private/
nextstepuniPatch metadata plus dependency tar8.0.5 from the private package.
Run `npm pack --ignore-scripts`. No other source or dependency version changes.
Replace the local node-gyp package when an upstream release supports tar8 input.

`node --test scripts/tar-consumers.test.mjs` exercises the real node-gyp
download/checksum/filter/cleanup and local-file routes, actual Firebase archive
creation and Capacitor extraction, and independently authored unsafe symlink
fixtures. The audit remains enabled at its existing high-severity threshold.
