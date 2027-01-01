# Language packs / ভাষার প্যাক

Batash VR keeps every translated string in one place: `WordListsKt`, one
function per language (`enWords()`, `trWords()`, `hiWords()`, ...). Each function
returns a `HashMap<String, String>` whose **keys are the Banglish constants
written in the code**. `WordsKt.tr()` looks the key up and runs
`String.format(text, *args)`; on a miss it shows the key itself, which is why an
incomplete pack silently falls back to Banglish rather than to English.

This folder holds the **complete Bengali pack**:

| File | What it is |
| --- | --- |
| `bn.json` | The catalogue: `{"Banglish key": "Bengali text"}`, 632 entries, in `enWords` order |
| `bn_words.kt` | `bnWords()` generated from `bn.json` — drop it next to `enWords` |
| `README.md` | This file |

```
python3 tools/check_i18n.py i18n/bn.json --kt i18n/bn_words.kt --expect 632
python3 tools/make_language_pack.py i18n/bn.json i18n/bn_words.kt --fun bnWords
```

## Wiring it into the app / অ্যাপে যুক্ত করা

1. Copy `bn_words.kt` into the source folder that holds `WordListsKt.kt`
   (change the `package` line to match), or paste the body of `bnWords()` into
   `WordListsKt.kt` beside `enWords()`.
2. In `core/Language.kt` the Bengali entry currently returns an empty map:

   ```kotlin
   BANGLISH("bn") {
       override fun words() = MapsKt.emptyMap()   // <- change this
   }
   ```

   Point it at the new function, keeping the same signature as the English one:

   ```kotlin
   BANGLISH("bn") {
       override fun words() = bnWords()
   }
   ```

3. Nothing else changes: the language picker, `WordsKt.tr()` and the
   `String.format` arguments all work exactly as they do for English.

Because `bn` is a separate `Language` value from `ENGLISH`, the app follows the
other packs' rule: **`Language.BANGLISH` is what shows Bengali**, the string
`"bn"` in the settings is the language tag, and `Kothin`/`Majhari` (the Banglish
words themselves) are the keys, not a display language.

## Why the whole 632 and not fewer

The other packs are short and the app hides that:

| Language | Strings | Coverage of the 632 keys |
| --- | --- | --- |
| Portuguese `pt` | 605 | ~45% of the messages actually used |
| Spanish `es` | 605 | ~58% |
| Indonesian `id` | 605 | ~66% |
| Arabic `ar` | 605 | ~70% |
| Turkish `tr` | 605 | ~71% |
| Hindi `hi` | 605 | ~84% |
| **Bengali `bn` (this pack)** | **632** | **100%** |

Rows that are missing from a pack are not "unused strings": they are the
settings, the tutorial, the device pages, the Shizuku steps, the hand test and
the error messages, so those languages switch back to Banglish halfway through a
sentence pair. Bengali does not.

## Rules the pack follows

* **Same key literals as `enWords`**, byte for byte, 632 of them.
* **`%s`, `%d`, `%02d`, `%.0f`, `%.1f`, `%.2f` are kept in the same order and
  the same number of times.** Fragments such as `", round trip %.0f ms"` or
  `"%s to %s"` are concatenated by the app, so their Bengali reads correctly
  only when joined — they were translated as continuations, not as sentences.
* **Brand and product names stay in Latin script** where a user must look for
  them on screen: Shizuku, BatashPC, YouTube, Bluetooth, IP, GPS, USB, bKash,
  Play Store, Settings, Developer options, Android version names, and the quoted
  Android setting names such as `"Permission monitoring"`.
* **Numbers inside instructions are written in Bengali digits** (`১.`, `২.`,
  `৭ বার`), while format arguments stay Latin (`%s`).
* No text is machine-translated silently: every row is checked by
  `tools/check_i18n.py` for specifier parity and key parity, then read through by
  hand as a whole sentence.

## Licence

The Bengali text is part of this project and follows `LICENSE.md`. Product names
inside it belong to their owners.
