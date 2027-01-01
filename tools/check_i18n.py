#!/usr/bin/env python3
"""Check a translation pack before it goes into the app.

    python3 tools/check_i18n.py i18n/bn.json
    python3 tools/check_i18n.py i18n/bn.json --kt i18n/bn_words.kt
    python3 tools/check_i18n.py i18n/bn.json --source WordListsKt.kt

What it proves
  1. every string is non-empty and every key is unique;
  2. every %s / %d / %.0f / %.2f / %02d in a key also appears in the
     translation, in the same order and the same number of times
     (WordsKt.tr() runs String.format, so a lost specifier throws at runtime
     and the user sees the Banglish literal instead of the translation);
  3. the generated Kotlin function holds exactly the strings of the catalogue;
  4. with --source, the pack covers exactly the keys of enWords and nothing else,
     so no message silently falls back to English/Banglish.

Exit code 0 = clean, 1 = problems found (printed), 2 = could not read input.
Only the standard library is used.
"""

import argparse
import collections
import json
import re
import sys

SPECIFIER = re.compile(r'%(?:(?P<index>\d+)\$)?[-+ #0]*\d*(?:\.\d+)?(?P<kind>[a-zA-Z%])')
LATIN_WORD = re.compile(r'[A-Za-z][A-Za-z0-9_.\-]*')
TRIM = '-_.'


def specifiers(text):
    """Ordered list of format specifiers, ignoring the %% escape."""
    return [(m.group('index'), m.group('kind'))
            for m in SPECIFIER.finditer(text)
            if m.group('kind') != '%']


def parse_kotlin(path, fun=None):
    """Pull (key, value) pairs out of a HashMap-building Kotlin function."""
    with open(path, encoding='utf-8') as f:
        text = f.read()
    if fun:
        start = text.find('fun %s(' % fun)
        if start < 0:
            raise SystemExit('%s: no function named %s' % (path, fun))
        text = text[start:]
    pairs = []
    pat = re.compile(r'map\s*\[\s*("(?:[^"\\]|\\.)*")\s*\]\s*=\s*("(?:[^"\\]|\\.)*")')
    for m in pat.finditer(text):
        pairs.append((unquote(m.group(1)), unquote(m.group(2))))
    return pairs


ESCAPES = {'n': '\n', 'r': '\r', 't': '\t', '"': '"', '\\': '\\', '$': '$',
           "'": "'", '0': '\0', 'b': '\b'}


def unquote(literal):
    body = literal[1:-1]
    out = []
    i = 0
    while i < len(body):
        ch = body[i]
        if ch == '\\' and i + 1 < len(body):
            nxt = body[i + 1]
            if nxt == 'u' and i + 5 < len(body):
                out.append(chr(int(body[i + 2:i + 6], 16)))
                i += 6
                continue
            out.append(ESCAPES.get(nxt, nxt))
            i += 2
            continue
        out.append(ch)
        i += 1
    return ''.join(out)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('catalogue', help='language pack JSON, e.g. i18n/bn.json')
    ap.add_argument('--kt', help='generated Kotlin file to cross-check')
    ap.add_argument('--source', help='WordListsKt.kt (or a dump of it) to compare keys with')
    ap.add_argument('--expect', type=int, default=None,
                    help='expected number of strings (632 for a full pack)')
    args = ap.parse_args(argv)

    try:
        with open(args.catalogue, encoding='utf-8') as f:
            catalogue = json.load(f, object_pairs_hook=collections.OrderedDict)
    except (OSError, ValueError) as err:
        print('%s: %s' % (args.catalogue, err))
        return 2

    problems = []
    warnings = []

    if not catalogue:
        problems.append('the catalogue is empty')

    keys = list(catalogue)
    duplicates = [k for k, n in collections.Counter(keys).items() if n > 1]
    for key in duplicates:
        problems.append('duplicate key: %r' % key)

    for key, value in catalogue.items():
        if not isinstance(value, str):
            problems.append('not a string: %r' % (key,))
            continue
        if not value.strip():
            problems.append('empty translation: %r' % key)
            continue
        if value.strip() == key.strip():
            problems.append('not translated (identical to the key): %r' % key)
        want, got = specifiers(key), specifiers(value)
        if want != got:
            problems.append('format specifiers differ: %r -> %r (key has %s, translation has %s)'
                            % (key, value, want, got))

    if args.expect is not None and len(catalogue) != args.expect:
        problems.append('expected %d strings, found %d' % (args.expect, len(catalogue)))

    if args.kt:
        try:
            pairs = parse_kotlin(args.kt)
        except OSError as err:
            print('%s: %s' % (args.kt, err))
            return 2
        if not pairs:
            problems.append('%s: found no map[...] = ... pairs' % args.kt)
        kt_map = collections.OrderedDict(pairs)
        if len(pairs) != len(kt_map):
            problems.append('%s: duplicate keys in the Kotlin file' % args.kt)
        if list(kt_map) != keys:
            only_kt = [k for k in kt_map if k not in catalogue]
            only_json = [k for k in keys if k not in kt_map]
            problems.append('%s: key order/set differs from the catalogue '
                            '(%d only in Kotlin, %d only in JSON) — regenerate it'
                            % (args.kt, len(only_kt), len(only_json)))
            for key in only_json[:3]:
                problems.append('  missing from Kotlin: %r' % key)
        for key, value in kt_map.items():
            if key in catalogue and catalogue[key] != value:
                problems.append('%s: %r does not match the catalogue' % (args.kt, key))

    if args.source:
        try:
            en_pairs = parse_kotlin(args.source, fun=None)
        except OSError as err:
            print('%s: %s' % (args.source, err))
            return 2
        en_keys = list(collections.OrderedDict(en_pairs))
        if not en_keys:
            problems.append('%s: found no enWords entries' % args.source)
        else:
            missing = [k for k in en_keys if k not in catalogue]
            extra = [k for k in keys if k not in set(en_keys)]
            if missing:
                problems.append('%d messages have no translation, they will show in English:'
                                % len(missing))
                for key in missing[:5]:
                    problems.append('  %r' % key)
            if extra:
                problems.append('%d keys are not in enWords and will never be shown:'
                                % len(extra))
                for key in extra[:5]:
                    problems.append('  %r' % key)
            covered = len(en_keys) - len(missing)
            print('coverage: %d of %d messages (%.0f%%)'
                  % (covered, len(en_keys), 100.0 * covered / len(en_keys)))

    # Latin words that are in the translation but not in the key usually mean a
    # half-translated string ("Ami kheli" instead of "আমি খেলি").
    for key, value in catalogue.items():
        if not isinstance(value, str):
            continue
        def norm(word):
            return word.strip(TRIM).lower()

        allowed = {norm(w) for w in LATIN_WORD.findall(key)}
        stray = [w for w in LATIN_WORD.findall(value) if norm(w) not in allowed]
        if stray:
            warnings.append('English/roman text left in the translation of %r: %s'
                            % (key[:40], ', '.join(stray[:4])))

    print('%s: %d strings, %d problems, %d warnings'
          % (args.catalogue, len(catalogue), len(problems), len(warnings)))
    for line in problems:
        print('PROBLEM  ' + line)
    for line in warnings:
        print('warning  ' + line)
    return 1 if problems else 0


if __name__ == '__main__':
    sys.exit(main())
