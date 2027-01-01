#!/usr/bin/env python3
"""Check that a Batash VR release is consistent.

The app updates itself: once a day it downloads CHANGELOG.md from the main
branch and reads the newest `## x.y.z` line, then offers the APK to the user.
That makes this repository's text files part of the app, so a wrong version
number, a stale hash or a reworded heading is a real bug that reaches every
phone. This script checks the things that have actually gone wrong before and
that no human should have to check by hand.

Checks
  1. SHA-256 of every file in download/ matches the hash in CHANGELOG.md.
  2. The newest `## x.y.z` heading is found by the same regex the app uses.
  3. versionName in each APK equals that newest heading.
  4. Both APKs carry the same package, versionCode and signing certificate.
  5. Each APK is signed (scheme v2 or newer) and holds exactly one ABI.
  6. README.md and README.bn.md mention the released version and file sizes.
  7. Every local link and image in the READMEs points at a file that exists.
  8. Every sensitive permission in the APK is disclosed in README.md.

Usage
  python3 tools/check_release.py            # human readable
  python3 tools/check_release.py --quiet    # only problems
Exit code is 1 if any check FAILs, else 0. Warnings never fail the run.
Standard library only, so it runs anywhere with Python 3.8+.
"""

from __future__ import annotations

import hashlib
import re
import struct
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOWNLOADS = ROOT / "download"
CHANGELOG = ROOT / "CHANGELOG.md"
READMES = [ROOT / "README.md", ROOT / "README.bn.md"]

# The exact regex the app uses (from Updates.kt) to read the changelog.
APP_VERSION_REGEX = re.compile(r"^## (?:Version )?(\d+(?:\.\d+)+)\b")

# A permission the user should be told about before installing, and the word
# the README has to use to disclose it.
SENSITIVE_PERMISSIONS = {
    "android.permission.CAMERA": ["camera"],
    "android.permission.RECORD_AUDIO": ["microphone"],
    "android.permission.ACCESS_FINE_LOCATION": ["location"],
    "android.permission.ACCESS_COARSE_LOCATION": ["location"],
    "android.permission.READ_MEDIA_IMAGES": ["photo", "picture", "gallery", "image"],
    "android.permission.READ_EXTERNAL_STORAGE": ["photo", "picture", "gallery", "file"],
    "android.permission.POST_NOTIFICATIONS": ["notification"],
}

PASS, WARN, FAIL = "PASS", "WARN", "FAIL"
results: list[tuple[str, str, str]] = []


def ok(check: str, msg: str) -> None:
    results.append((PASS, check, msg))


def warn(check: str, msg: str) -> None:
    results.append((WARN, check, msg))


def bad(check: str, msg: str) -> None:
    results.append((FAIL, check, msg))


# --------------------------------------------------------------------------
# Reading a binary AndroidManifest.xml without any Android SDK
# --------------------------------------------------------------------------

def _read_string_pool(data: bytes, off: int) -> list[str]:
    _, header_size, _ = struct.unpack_from("<HHI", data, off)
    count, _, flags, strings_start, _ = struct.unpack_from("<IIIII", data, off + 8)
    utf8 = bool(flags & 0x100)
    out = []
    for i in range(count):
        pos = off + strings_start + struct.unpack_from("<I", data, off + header_size + i * 4)[0]
        if utf8:
            n = data[pos]
            pos += 1
            if n & 0x80:
                n = ((n & 0x7F) << 8) | data[pos]
                pos += 1
            n2 = data[pos]
            pos += 1
            if n2 & 0x80:
                n2 = ((n2 & 0x7F) << 8) | data[pos]
                pos += 1
            out.append(data[pos : pos + n2].decode("utf-8", "replace"))
        else:
            n = struct.unpack_from("<H", data, pos)[0]
            pos += 2
            if n & 0x8000:
                low = struct.unpack_from("<H", data, pos)[0]
                pos += 2
                n = ((n & 0x7FFF) << 16) | low
            out.append(data[pos : pos + n * 2].decode("utf-16-le", "replace"))
    return out


def read_manifest(apk: Path) -> dict:
    """Return versionName, versionCode, package, permissions, components."""
    with zipfile.ZipFile(apk) as zf:
        data = zf.read("AndroidManifest.xml")

    _, header_size, _ = struct.unpack_from("<HHI", data, 0)
    strings = _read_string_pool(data, header_size)
    pool = lambda i: strings[i] if 0 <= i < len(strings) else ""  # noqa: E731

    info = {
        "package": None,
        "versionName": None,
        "versionCode": None,
        "minSdk": None,
        "targetSdk": None,
        "permissions": [],
        "exports": [],  # (kind, name, has_permission)
        "app": {},
    }
    depth, current = 0, None
    pos, end = header_size, len(data)
    while pos < end - 8:
        ctype, _, csize = struct.unpack_from("<HHI", data, pos)
        if csize <= 0:
            break
        if ctype == 0x0102:  # START_ELEMENT
            name_idx, attr_start, attr_size, attr_count = struct.unpack_from(
                "<IHHH", data, pos + 20
            )
            tag = pool(name_idx)
            attrs = {}
            base = pos + 16 + attr_start
            for i in range(attr_count):
                _, an, raw, _, _, dtype, value = struct.unpack_from(
                    "<IIIHBBI", data, base + i * attr_size
                )
                if raw != 0xFFFFFFFF:
                    attrs[pool(an)] = pool(raw)
                elif dtype == 0x03:
                    attrs[pool(an)] = pool(value)
                elif dtype == 0x12:
                    attrs[pool(an)] = bool(value)
                else:
                    attrs[pool(an)] = value
            current = (tag, attrs)
            if depth == 0 and tag == "manifest":
                info["package"] = attrs.get("package")
                info["versionName"] = attrs.get("versionName")
                vc = attrs.get("versionCode")
                info["versionCode"] = vc if isinstance(vc, int) else None
            elif tag == "uses-sdk":
                info["minSdk"] = attrs.get("minSdkVersion")
                info["targetSdk"] = attrs.get("targetSdkVersion")
            elif tag == "uses-permission":
                name = attrs.get("name")
                if isinstance(name, str):
                    info["permissions"].append(name)
            elif tag in ("activity", "service", "provider", "receiver"):
                if attrs.get("exported") in (True, "true"):
                    info["exports"].append((tag, attrs.get("name"), attrs.get("permission")))
            elif tag == "application":
                info["app"] = attrs
            depth += 1
            if tag == "uses-sdk":
                depth -= 1  # empty element, no end tag follows
        elif ctype == 0x0103:  # END_ELEMENT
            depth -= 1
        pos += csize
    return info


# --------------------------------------------------------------------------
# APK signing block (v2/v3) — no apksigner needed
# --------------------------------------------------------------------------

def signing_cert_sha256(apk: Path) -> list[tuple[str, str]]:
    """Return [(scheme, sha256 of the DER certificate), ...]."""
    data = apk.read_bytes()
    eocd = data.rfind(b"PK\x05\x06")
    if eocd < 0:
        return []
    cd_offset = struct.unpack_from("<I", data, eocd + 16)[0]
    if data[cd_offset - 16 : cd_offset] != b"APK Sig Block 42":
        return []
    block_size = struct.unpack_from("<Q", data, cd_offset - 24)[0]
    start = cd_offset - block_size - 8
    names = {0x7109871A: "v2", 0x1B93AD61: "v3", 0xF05368C0: "v3.1"}
    out, pos = [], start + 8
    while pos < cd_offset - 24:
        length = struct.unpack_from("<Q", data, pos)[0]
        scheme_id = struct.unpack_from("<I", data, pos + 8)[0]
        if scheme_id in names:
            value = data[pos + 12 : pos + 8 + length]
            signers_len = struct.unpack_from("<I", value, 0)[0]
            off, stop = 4, 4 + signers_len
            while off < stop:
                signer_len = struct.unpack_from("<I", value, off)[0]
                signer = value[off + 4 : off + 4 + signer_len]
                signed_len = struct.unpack_from("<I", signer, 0)[0]
                signed = signer[4 : 4 + signed_len]
                digests_len = struct.unpack_from("<I", signed, 0)[0]
                p = 4 + digests_len
                certs_len = struct.unpack_from("<I", signed, p)[0]
                p += 4
                certs = signed[p : p + certs_len]
                q = 0
                while q < len(certs):
                    cert_len = struct.unpack_from("<I", certs, q)[0]
                    cert = certs[q + 4 : q + 4 + cert_len]
                    out.append((names[scheme_id], hashlib.sha256(cert).hexdigest()))
                    q += 4 + cert_len
                off += 4 + signer_len
        pos += 8 + length
    return out


def apk_abis(apk: Path) -> set[str]:
    with zipfile.ZipFile(apk) as zf:
        return {
            name.split("/")[1]
            for name in zf.namelist()
            if name.startswith("lib/") and name.count("/") > 1
        }


# --------------------------------------------------------------------------
# The checks
# --------------------------------------------------------------------------

def check_changelog() -> tuple[str | None, dict[str, str]]:
    if not CHANGELOG.exists():
        bad("changelog", "CHANGELOG.md is missing")
        return None, {}
    text = CHANGELOG.read_text(encoding="utf-8")
    lines = text.splitlines()

    newest = None
    for line in lines:
        m = APP_VERSION_REGEX.match(line)
        if m:
            newest = m.group(1)
            break
    if newest is None:
        bad(
            "changelog",
            "no line matches the regex the app uses to find new versions "
            f"({APP_VERSION_REGEX.pattern}); the in-app update notice will stop working",
        )
        return None, {}

    # The app reads the *first* line that starts with '## '. If that line is a
    # section the regex cannot match (a BatashPC release, say) the app would
    # read a version further down and could announce an older release as new.
    first_heading = next((l for l in lines if l.startswith("## ")), None)
    if first_heading is None or not APP_VERSION_REGEX.match(first_heading):
        bad(
            "changelog",
            f"the first '## ' line is {first_heading!r}, which the app's regex does not match; "
            "the newest app release must come first",
        )
    else:
        ok("changelog", f"newest release heading is {newest} and the app can parse it")

    # Collect the hashes section by section, top down. The first section that
    # names a file is its newest release, and that is the hash that must match
    # the file we ship. Older sections are history and must not be compared.
    hashes: dict[str, str] = {}
    section: list[str] = []
    sections: list[list[str]] = []
    for line in lines:
        if line.startswith("## "):
            if section:
                sections.append(section)
            section = [line]
        elif section:
            section.append(line)
    if section:
        sections.append(section)

    for block in sections:
        current_file = None
        for line in block:
            name = re.search(r"([A-Za-z0-9._-]+\.(?:apk|zip))", line)
            digest = re.search(r"\b([0-9a-fA-F]{64})\b", line)
            if name:
                current_file = name.group(1)
            if current_file and digest:
                # setdefault: keep the newest (topmost) section's hash only
                hashes.setdefault(current_file, digest.group(1).lower())
    return newest, hashes


def check_downloads(hashes: dict[str, str]) -> dict[str, Path]:
    files = {p.name: p for p in sorted(DOWNLOADS.glob("*")) if p.is_file() and p.name != "SHA256SUMS.txt"}
    if not files:
        bad("downloads", "download/ holds no files")
        return {}
    ok("downloads", f"{len(files)} file(s): " + ", ".join(files))

    sums: dict[str, str] = {}
    for name, path in files.items():
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        sums[name] = digest
        published = hashes.get(name)
        if published is None:
            warn("downloads", f"{name}: no SHA-256 in CHANGELOG.md")
        elif published != digest:
            bad(
                "downloads",
                f"{name}: CHANGELOG.md says {published} but the file is {digest} — "
                "the published file is not the one that was tested",
            )
        else:
            ok("downloads", f"{name}: SHA-256 matches CHANGELOG.md")

    # A stand-alone checksum file lets people verify a download without
    # hunting through the changelog.
    sums_file = DOWNLOADS / "SHA256SUMS.txt"
    if not sums_file.exists():
        warn("downloads", "download/SHA256SUMS.txt is missing")
    else:
        listed = {}
        for line in sums_file.read_text(encoding="utf-8").splitlines():
            parts = line.split()
            if len(parts) == 2:
                listed[parts[1].lstrip("*")] = parts[0]
        for name, digest in sums.items():
            if listed.get(name) != digest:
                bad("downloads", f"SHA256SUMS.txt is out of date for {name}")
        if not any(r[0] == FAIL for r in results):
            ok("downloads", "SHA256SUMS.txt matches the files")
    return files


def check_apks(files: dict[str, Path], newest: str | None) -> None:
    apks = {n: p for n, p in files.items() if n.lower().endswith(".apk")}
    if not apks:
        bad("apk", "no APK in download/")
        return

    seen: dict[str, dict] = {}
    for name, path in apks.items():
        try:
            info = read_manifest(path)
        except Exception as exc:  # noqa: BLE001 - report, never crash
            bad("apk", f"{name}: cannot read AndroidManifest.xml ({exc})")
            continue
        seen[name] = info

        if newest and info["versionName"] != newest:
            bad(
                "apk",
                f"{name}: versionName is {info['versionName']} but the newest changelog "
                f"entry is {newest}; users would be told to 'update' to a file that is not newer",
            )
        else:
            ok("apk", f"{name}: versionName {info['versionName']} matches the changelog")

        if not info["versionCode"]:
            bad("apk", f"{name}: versionCode is missing or zero")
        if info["minSdk"] is None:
            warn("apk", f"{name}: no minSdkVersion")

        sigs = signing_cert_sha256(path)
        if not sigs:
            bad("apk", f"{name}: not signed with APK signature scheme v2 or newer")
        else:
            schemes = sorted({s for s, _ in sigs})
            fingerprint = sigs[0][1]
            ok("apk", f"{name}: signed ({'+'.join(schemes)}), cert SHA-256 {fingerprint[:32]}…")
            if "v3" not in schemes and "v3.1" not in schemes:
                warn(
                    "apk",
                    f"{name}: no v3 signature, so the signing key cannot be rotated later; "
                    "if it is ever lost, installed users can never be updated again",
                )

        abis = apk_abis(path)
        if len(abis) != 1:
            warn("apk", f"{name}: holds {len(abis)} ABIs ({', '.join(sorted(abis)) or 'none'})")

    # Both files must be one installable series: same app, same version, same key.
    if len(seen) > 1:
        first = next(iter(seen))
        for name, info in seen.items():
            base = seen[first]
            for field in ("package", "versionCode", "versionName"):
                if info[field] != base[field]:
                    bad(
                        "apk",
                        f"{name} and {first} disagree on {field} "
                        f"({info[field]!r} vs {base[field]!r}); they cannot both be updates of one app",
                    )
        fps = {n: signing_cert_sha256(p)[0][1] for n, p in apks.items() if signing_cert_sha256(p)}
        if len(set(fps.values())) > 1:
            bad(
                "apk",
                "the APKs are signed with different keys; installing one over the other is "
                "refused by Android and every user would have to uninstall first",
            )
        elif fps:
            ok("apk", "all APKs share one signing certificate")


def resolve_repo_link(target: str) -> Path | None:
    """Map a README link to a path in this repository, or None if it is a
    GitHub page rather than a file.

    GitHub renders a README at <owner>/<repo>/blob/<branch>/README.md, so
    '../../raw/main/download/BatashVR.apk' means <repo>/download/BatashVR.apk.
    Links such as '../../issues' are pages on github.com, not files.
    """
    rest = target
    while rest.startswith("../"):
        rest = rest[3:]
    # ../ repeated twice from blob/<branch>/ lands back on the repo root
    rest = re.sub(r"^(?:raw|blob|tree)/[^/]+/", "", rest)
    if not rest or rest.startswith("issues") or rest.startswith("?") or "/" not in rest and Path(rest).suffix == "":
        return None
    return ROOT / rest


def check_readmes(newest: str | None, files: dict[str, Path]) -> None:
    for readme in READMES:
        if not readme.exists():
            bad("readme", f"{readme.name} is missing")
            continue
        text = readme.read_text(encoding="utf-8")
        before = sum(1 for r in results if r[0] == FAIL)

        if newest and newest not in text:
            bad("readme", f"{readme.name} never mentions the released version {newest}")

        for name, path in files.items():
            if name in text:
                stated = re.search(re.escape(name) + r"[^)\n]{0,40}?\((\d+)\s*MB", text)
                if stated:
                    claimed = int(stated.group(1))
                    actual = path.stat().st_size / 1_000_000
                    if abs(claimed - actual) > 1.0:
                        bad(
                            "readme",
                            f"{readme.name} says {name} is {claimed} MB but it is {actual:.1f} MB",
                        )

        for target in re.findall(r'(?:href|src)="([^"#]+)"', text) + re.findall(
            r"\]\(([^)#]+)\)", text
        ):
            if target.startswith(("http://", "https://", "mailto:", "#")):
                continue
            resolved = resolve_repo_link(target)
            if resolved is not None and not resolved.exists():
                bad("readme", f"{readme.name} links to {target}, which does not exist")
        if sum(1 for r in results if r[0] == FAIL) == before:
            ok("readme", f"{readme.name}: version, sizes and links look right")


def check_privacy(files: dict[str, Path]) -> None:
    """A permission the user is not told about is a real trust problem."""
    readme = ROOT / "README.md"
    if not readme.exists():
        return
    text = readme.read_text(encoding="utf-8").lower()
    # Only look at the section that talks about it, so a stray word elsewhere
    # cannot silence the check.
    section = text
    m = re.search(r"##\s*privacy(.*?)(\n##\s|\Z)", text, re.S)
    if m:
        section = m.group(1)

    declared: set[str] = set()
    for path in files.values():
        if path.suffix.lower() == ".apk":
            try:
                declared.update(read_manifest(path)["permissions"])
            except Exception:  # noqa: BLE001
                continue
    undocumented = []
    for perm, words in SENSITIVE_PERMISSIONS.items():
        if perm in declared and not any(w in section for w in words):
            undocumented.append(perm.rsplit(".", 1)[-1])
    if undocumented:
        bad(
            "privacy",
            "the app asks for permissions the privacy section does not mention: "
            + ", ".join(sorted(set(undocumented))),
        )
    else:
        ok("privacy", "every sensitive permission the APK declares is disclosed in README.md")


def check_security_facts(files: dict[str, Path]) -> None:
    """SECURITY.md quotes the current hashes and signing key so a download can
    be checked without opening anything else. Those quotes go stale quietly,
    which is exactly the kind of wrong number that makes a good check useless."""
    path = ROOT / "SECURITY.md"
    if not path.exists():
        warn("security", "SECURITY.md is missing")
        return
    text = path.read_text(encoding="utf-8").lower()
    current = {
        hashlib.sha256(p.read_bytes()).hexdigest(): n
        for n, p in files.items()
        if p.suffix.lower() in (".apk", ".zip")
    }
    quoted = set(re.findall(r"\b[0-9a-f]{64}\b", text))
    if not quoted & set(current):
        bad("security", "SECURITY.md quotes no hash of a file in download/")
    stale = [q for q in quoted if q not in current and not q.startswith("7df0785")]  # signing cert
    if stale:
        warn("security", f"SECURITY.md quotes {len(stale)} hash(es) of files that are no longer shipped")
    elif quoted & set(current):
        ok("security", "SECURITY.md quotes the hashes of the files on offer")


def main() -> int:
    quiet = "--quiet" in sys.argv
    newest, hashes = check_changelog()
    files = check_downloads(hashes) if CHANGELOG.exists() else {}
    check_apks(files, newest)
    check_readmes(newest, files)
    check_privacy(files)
    check_security_facts(files)

    failures = [r for r in results if r[0] == FAIL]
    warnings = [r for r in results if r[0] == WARN]
    if not quiet:
        for state, check, msg in results:
            print(f"{state:4s}  {check:9s}  {msg}")
        print()
    else:
        for state, check, msg in failures + warnings:
            print(f"{state:4s}  {check:9s}  {msg}")
    print(
        f"{len(results) - len(failures) - len(warnings)} passed, "
        f"{len(warnings)} warning(s), {len(failures)} failure(s)"
    )
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
