# Findings, 1 January 2027

An audit of version 0.28.11 as it is published in this repository: the two APKs, the Windows program, and the text files the app reads.

The source code of Batash VR is not in this repository, so this is an audit of the shipped binaries and of everything here that a phone or a user actually reads. Anything marked **needs source** cannot be fixed from these files and is written up so it can be fixed in the app itself.

Re-run the automated part of this at any time:

```sh
python3 tools/check_release.py
```

## What was checked

| What | How |
| --- | --- |
| Hashes | SHA-256 of all three files in `download/`, against `CHANGELOG.md` |
| APK identity | `AndroidManifest.xml` parsed straight out of each APK: package, `versionName`, `versionCode`, `minSdk`, `targetSdk`, permissions, exported components |
| Signing | APK Signature Block parsed by hand: schemes present, certificate DER, fingerprint of both APKs |
| Code | `classes.dex` string table and class/method references, plus targeted disassembly of the updater (`core/Updates`) and the shell provider (`shell/ShellDoor`) |
| Docs | Both READMEs against the binaries: version, sizes, every local link, and every sensitive permission |
| Upstream | Whether this fork is behind `P-Tanjim/batash-vr`, and whether the files differ |

## What is wrong

### 1. The updater does not check the file it downloads — **needs source** (medium)

`core/Updates` downloads `CHANGELOG.md` once a day, reads the newest `## x.y.z` line, and offers the APK from `download/`. It already parses the `SHA-256` lines out of the changelog — but only to show them as text; the value is never compared with the file it fetched. So the updater's trust is the TLS session and nothing else: whoever can serve that file can hand the phone any APK, and the user is asked to install it.

Fix, in `Updates.kt`: after the download finishes, hash the bytes and compare with the published value for that file name; on a mismatch, delete the file and say the update could not be verified. This is the one finding worth doing first, because it is the path by which everything else on this list could be delivered.

### 2. Plain `http://` is allowed everywhere — **needs source** (medium)

The manifest sets `android:usesCleartextTraffic="true"` and ships no network security config, so a page loaded in a window can be downgraded to plain HTTP and read or rewritten in transit.

It is also not needed: the link to BatashPC uses a raw socket, which the cleartext flag does not govern at all, and every site the app opens by itself (YouTube, Facebook, Telegram, WhatsApp, the changelog on `raw.githubusercontent.com`) is HTTPS.

Fix: `android:usesCleartextTraffic="false"` plus a `network_security_config.xml` with `<base-config cleartextTrafficPermitted="false">` and exceptions only for a local address if one ever needs it.

### 3. A privileged permission that is never used — **needs source** (low)

The manifest declares `android.permission.WRITE_SECURE_SETTINGS`, which no ordinary app can be granted. Searching the code, `classes.dex` contains no reference to `android.provider.Settings$System` or `Settings$Secure` anywhere, so the app cannot be using it. It was probably left behind when the recording-splitting tool went in 0.21.

It costs something to keep: it is the kind of permission that makes people distrust a file they have to sideload, and Play Protect shows it.

Fix: delete the `<uses-permission>` line and confirm the wireless-debugging set-up still works (it uses the shell grant, not this permission).

### 4. The app reads a document as its release API — **partly fixed here** (low, but it has bitten before)

`core/Updates` matches `^## (?:Version )?(\d+(?:\.\d+)+)\b` against the lines of `CHANGELOG.md` and takes the first hit. Three ordinary edits break the update notice silently, with no error anywhere:

- reword a heading (`## v0.28.11`, `## Release 0.28.11`, `## 0.28.11 — 31 December`);
- put a BatashPC section first (the regex cannot match `## BatashPC 0.5 …`);
- forget to add the heading before publishing the APK.

There is also no fallback: if the repository is renamed or the file moves, the check fails quietly and users are simply never told about updates again.

Fixed here: `tools/check_release.py` now fails the build if the newest heading stops matching the app's own regex, or if any APK's `versionName` disagrees with it. Recommended in the app: fetch a small `version.json` (or the GitHub Releases API) instead of parsing prose, and keep a "could not check" state that the user can see.

### 5. Location, photos and notifications were never disclosed — **fixed here**

`README.md` said the app asks for the camera and the microphone. The manifest also asks for `ACCESS_FINE_LOCATION` and `ACCESS_COARSE_LOCATION` (used by `CompassPanel`), `READ_MEDIA_IMAGES` / `READ_EXTERNAL_STORAGE`, and `POST_NOTIFICATIONS`. For an app people install from a file, an incomplete permission list is the kind of thing that costs trust. Both READMEs now list all five and say what each is for.

Related, **needs source** (low): `READ_MEDIA_IMAGES` looks unused — no `PickVisualMedia`, `ACTION_GET_CONTENT`, `OPEN_DOCUMENT` or `MediaStore` call appears in app code. The Android Photo Picker needs no permission at all and would let this line go.

### 6. The Bangla page was missing the hard parts — **fixed here**

`README.bn.md` had no **Known problems** section, no **Privacy** section and no **Work by others** section; it deferred to the English page for the first of them. For the audience this app is written for, the honest list of what does not work, and what the app asks for, are exactly the parts that should not need English. Both sections are now there, plus the missing attribution section.

### 7. Credits did not match the binaries — **fixed here**

`CREDITS.md` did not mention Conscrypt (`org.conscrypt`, 2.1 MB of native code, Apache 2.0), Sui (`rikka.sui`, Apache 2.0), or the AndroidX, Kotlin, kotlinx.coroutines, Firebase Components, DataTransport and EmojiCompat libraries that make up most of `classes.dex`. All are listed now.

### 8. Nothing checked a release before it was published — **fixed here**

There was no automation of any kind. Nine things that have to agree — the changelog heading, both `versionName`s, both `versionCode`s, the three hashes, the signing certificate, the file sizes in two languages, every link in two READMEs, and every permission — were held together by hand.

`tools/check_release.py` (standard library only, no Android SDK) checks all of them, plus the app's own changelog regex. `tools/release-check.workflow.yml` is the same check as a GitHub Actions job, ready to copy to `.github/workflows/release-check.yml` — it is not active yet because a workflow file needs a token with the `workflows` permission. `download/SHA256SUMS.txt` now publishes the hashes in the form `sha256sum` expects. `SECURITY.md` documents the signing fingerprint and the private reporting channel.

### 9. Repository weight — **not changed, needs a decision**

`download/` keeps 137 MB of binaries in Git history, and this is a fork, so every clone pays for all of it. GitHub Releases would be the normal home for these files; doing it now would change every download link in both READMEs and in the app's hardcoded updater URL, so it is written down here rather than done.

Related: the URL baked into the app is `P-Tanjim/batash-vr`, and this working copy is `forallwork0011-tech/batash-vr`. Releases published from a fork are invisible to the update check — the app will keep reading the original repository.

## What is right, and worth not breaking

These were worth checking precisely because they are invisible when they are correct:

- All three SHA-256 values match the changelog, and the changelog matches the files byte for byte.
- Both APKs carry the same package, `versionCode` 37 and `versionName` 0.28.11, and are signed by one certificate (`CN=Batash VR`, RSA-2048/SHA-384, valid to 2054) — so the 32-bit file really can be installed over the 64-bit one, and over it again.
- The APKs are not built with a debug key, and `classes.dex` holds no API keys, tokens or other secrets.
- `allowBackup="false"`, `debuggable` absent, every manifest component class present in the dex, and the single-ABI split is clean (`arm64-v8a` / `armeabi-v7a`, otherwise identical).
- `shell/ShellDoor` is `exported="true"`, which looks alarming, but its `call()` reads `Binder.getCallingUid()` and throws `SecurityException("only for the shell")` for any caller that is not the Android shell. It is guarded; leave it that way.
- `PairService` declares `foregroundServiceType="connectedDevice"` and the manifest holds `CHANGE_WIFI_MULTICAST_STATE`, one of the prerequisites Android 14 checks before allowing that service to start.
- The updater compares versions as integer parts, not as text or as a number, so `0.28.11` is correctly newer than `0.28.6`.
- This fork is level with `P-Tanjim/batash-vr`; not one tracked file differs.

## What else is in this branch

Two companion pieces ship with this audit, both written from the same data:

- **`i18n/`** — the complete Bengali word list. `bn.json` holds all 632 messages keyed by the
  exact literals of `enWords`, `bn_words.kt` is the generated `bnWords()` with 632 `put`s (same
  shape as `enWords`, one line to wire: `BANGLISH("bn") { override fun words() = bnWords() }`),
  and `tools/check_i18n.py` proves key parity and `%s`/`%d`/`%02d`/`%.0f`/`%.1f`/`%.2f` order and
  count for every row. The other packs cover 45–84% of these messages and fall back to Banglish
  mid-sentence; Bengali has no gaps. `i18n/README.md` has the wiring steps and the coverage table.
- **`HAND-TRACKING.md`** — why the hand seems to let go and why a click needs several tries, with
  the constants that cause it read out of `classes.dex` (320×240 analysis buffer, OneEuro
  `minCutoff = 10.0`, a 130 ms tolerance for a missing frame, a leash clamp that pulls the pointer
  back, a 0.05–0.12 pinch band with no hysteresis), plus seven changes and the settings a user can
  change today instead.

Neither can reach users through `download/`: changing anything inside a signed APK invalidates
its v2 signature and a re-sign breaks the update chain, so both need a build from the source.

## Suggested order

1. Updater verifies the SHA-256 of what it downloads (finding 1).
2. Cleartext turned off (finding 2).
3. `WRITE_SECURE_SETTINGS` removed, `READ_MEDIA_IMAGES` replaced by the Photo Picker (findings 3 and 5).
4. Release built with a v3 signature and a rotation key, so a lost key is survivable.
5. Binaries moved to GitHub Releases (finding 9).
6. Everything in the text files: already done, and now checked on every push.
