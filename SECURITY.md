# Security

Batash VR is installed from a file, not from the Play Store, so two things matter more than usual: that the file you install is the file that was tested, and that a problem can be reported to a person rather than to a public issue tracker.

## Reporting a problem

If you find something that could harm users — for example a way to make the app run another app's code, to read a file it should not, or to make the built-in updater install something else — please **do not open a public issue first**.

Use GitHub's private report form: [Security → Report a vulnerability](https://github.com/P-Tanjim/batash-vr/security/advisories/new). GitHub is the only supported channel; the Discord is fine for ordinary bugs but not for these.

Please include the version (top of the app's first page), the phone, and the steps. A short answer usually follows within a week. If a fix needs a new APK, it is published here with a new SHA-256 in the [changelog](CHANGELOG.md), and the old version stays listed so users can tell them apart.

Ordinary bugs, crashes and hand-tracking trouble belong in the [issues](https://github.com/P-Tanjim/batash-vr/issues) or the Discord — they are not security reports.

## Checking the file you downloaded

Every release is listed in [CHANGELOG.md](CHANGELOG.md) with the SHA-256 of each file. The same values are in [download/SHA256SUMS.txt](download/SHA256SUMS.txt).

```sh
sha256sum BatashVR.apk          # Windows: certutil -hashfile BatashVR.apk SHA256
```

The newest release at the time of writing, 0.28.11, is:

| File | SHA-256 |
| --- | --- |
| `BatashVR.apk` | `2299841bbec73c64994b6858b0c36d30f3621d33b4dc9429bd5d517c911dc4d4` |
| `BatashVR-32bit.apk` | `d13cd709b7ad488bcded10810b49b0e97ee8488da51f217018f147cbe2dec9ca` |
| `BatashPC.zip` | `5724171b1e8359650293afacfbff1935a11b56d17c1a3a7a054c8fe3f8a91246` |

`tools/check_release.py` re-checks those hashes, the version numbers and the signing key on every push; see [AUDIT.md](AUDIT.md).

## Signing key

Both APKs are signed with one key. Android will refuse to install an update signed with a different one, so this fingerprint is the best way to tell a real Batash VR from a rebuild:

```
Signer #1 certificate DN: CN=Batash VR
Signer #1 certificate SHA-256 digest: 7df0785badc580ce6bfd5efaf782b0ae02fc3fd7da821215687be449158004d5
```

The certificate is self-signed, RSA-2048 with SHA-384, valid from 23 December 2026 to 10 May 2054. Reports that an APK carries a **different** fingerprint are worth sending in.

## What the app can and cannot reach

- Hand and head tracking, and Onubad, run entirely on the phone.
- The app talks to the internet for four things only: web pages and YouTube, voice typing, Google's ML Kit usage statistics, and a once-a-day look at the changelog for new versions. That last one can be switched off.
- The permission that lets the app open your other apps (`WRITE_SECURE_SETTINGS`) cannot be granted from inside Android by any app. It only arrives through the one-time wireless debugging set-up on the app's first page, or from a computer. If it has never been set up, the app cannot use it.
- `app.batash.vr.shell.ShellDoor` is a `ContentProvider` reachable from other apps. The app checks the caller's uid before answering and throws `SecurityException` for anything that is not the Android shell, which is what the debugging set-up uses.

## Known weaknesses, accepted for now

These are real and are listed so nobody has to find them twice:

- `android:usesCleartextTraffic="true"` is set and no network security config narrows it, so a plain `http://` address can still be loaded in a window. It should be turned off with exceptions only where a local address needs it. The link to BatashPC does not depend on this: it is a raw socket, not HTTP.
- The two APKs carry only the v2 signature scheme. There is no v3 rotation key, so if the signing key is ever lost, installed users can never be updated again.
- The updater reads `CHANGELOG.md` and offers the APK from this repository, but does not check the published SHA-256 of the file it fetched. Making it check would turn a compromised repository into a much smaller problem.
- BatashPC is unsigned, so Windows SmartScreen warns about it.
