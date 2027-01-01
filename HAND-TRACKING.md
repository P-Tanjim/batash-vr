# Hand tracking and clicking: why it feels broken, and what to change

*Written against the 0.28.11 APKs in `download/` (versionCode 37). All numbers
below were read out of the shipped `classes.dex`, so they are what the app
actually does, not what the settings screen says.*

**আপনার অভিযোগ দুটোই এক জায়গা থেকে আসে:** হাত মাঝে মাঝে "ছেড়ে যায়", আর ক্লিক
করতে গিয়ে বারবার মিস হয়। নিচে দেখা যাচ্ছে কেন, আর কী বদলালে ঠিক হবে। এই
ডকুমেন্টটা ঠিক করার প্রস্তাব — অ্যাপের ভেতরে এখনই বদলানো যায়নি, কারণ এই
রিপোজিটরিতে অ্যাপের সোর্স কোড নেই (নিচে "কেন এখনই বদলানো যাচ্ছে না")।

## What the app does today

| Place | Value | Meaning |
| --- | --- | --- |
| `core/HandTake.<init>` | `320`, `240` | The camera analysis buffer is 320×240. A fingertip is ~4 px wide there. |
| `core/OneEuro.<init>` | `minCutoff = 10.0` | The smoother trusts new samples heavily: at 10 Hz cutoff, jitter passes straight through. |
| `core/OneEuro.update` | `beta = 0.5` / `1.0`, `dCutoff = 1.0` | Speed-adaptive term; with a 320×240 input it amplifies pixel noise. |
| `core/Geometry` (leash) | clamp `1.0` / `1.5` / `2.0` | The pointer is leashed to an anchor while the hand moves. |
| `core/HandFlow.stays` | `200_000_000`, `130_000_000`, `280_000_000` ns | 200 ms / 130 ms / 280 ms windows: how long a hand must be seen before it counts, and how long a gap is tolerated. |
| `core/HandFlow.steady` / `take` | `0.3`, `0.4`, `0.6`, `63`, `21` | Frame counts and confidence floors for accepting a hand. |
| `core/HandTracker.offer` | `26.0`, `0.6`, `0.05`, `10` | Distance/confidence gates before a detection replaces the current hand. |
| `core/Pinch` | `0.05`, `0.07`, `0.09`, `0.12`, `0.2`, `0.4`, `0.88`, hold `3` | Pinch thresholds and the 3-frame confirmation. |

The app already counts the failures it makes you feel — the debug line is
`Hand model %s. Camera %.0f pictures/s, looked %d times, lost %d, doubted %d,
clicks %d` (Banglish: `dekhse … hat harano … sonda … click …`). Open
**More → Hand test** and read those counters: `lost` is the drop-out count and
`doubted` is the "I saw it but did not believe it" count.

## Why the hand "lets go"

1. **A single missed frame is reported as a lost hand.** The 130 ms window in
   `HandFlow.stays` is the only buffer, and the pointer is leashed
   (`Geometry`, 1.0–2.0) to an anchor. When the hand flickers, the anchor is
   dropped, the cursor jumps back, and you have to re-acquire it. This is the
   "ছেড়ে ছেড়ে যায়" symptom — not the camera losing you, but the app giving up.
2. **The camera goes to sleep to save power** (`The camera sleeps to save
   power`, `Charge bachate camera ghumacche`). Waking needs head movement or a
   volume press, so after a pause the first second of tracking is gone.
3. **320×240 is too small for fingertip geometry.** A pinch is a distance
   between two landmarks measured in pixels; at 320×240 that distance is
   quantised to a handful of levels, which is exactly the "doubted" counter.

## Why clicking is hard

`core/Pinch` confirms a click after `3` frames inside a `0.05`–`0.07` band and
opens again above roughly `0.12`. Between hand jitter, a 320×240 buffer and a
3-frame hold at ~15–30 fps, a real pinch lasts ~100 ms and gets missed, and a
noisy frame pair inside the band produces a click you did not intend. The
"how easily a pinch clicks" setting only moves the threshold; it does not add
the two things that actually help: **hysteresis** and **a dwell alternative**.

## Proposed fixes (upstream patch)

Ordered by effect per line of code:

1. **Hold, don't drop.** On a failed detection, keep the last hand for
   `max(280 ms, 4 frames)`, decay confidence linearly, freeze the pointer (no
   snap to anchor, no recentre). Declare loss only after 5–6 consecutive misses.
   Re-acquire with a 40% lower threshold for 1.5 s before falling back to the
   normal gate (`HandFlow.stays`, `HandTracker.offer`).
2. **Smoother that removes jitter but not intent.** `minCutoff = 1.2`,
   `beta = 0.03`, `dCutoff = 1.0`, plus a 1–2 px dead zone and a per-frame speed
   clamp (`OneEuro`, `Geometry`). Today's `minCutoff = 10` is ~8× too trusting.
3. **Click hysteresis + refractory window.** Close below `0.07`, open above
   `0.12`, ignore any new click for 150 ms after a click fires; require the
   pinch to have *started* (crossed from above `0.12` to below `0.07`) instead
   of merely sitting in the band (`Pinch`).
4. **Dwell click as the default for new users.** Hovering a button for 600–800 ms
   with a visible ring is far easier than pinching, and it is what makes the
   headset usable without a hand gesture at all. Keep pinch as the fast path.
5. **Bigger touch targets.** Buttons should accept a ~1.5× radius hit test; the
   app already grows the selected item (`chhoto ta boro hoy`), so this is a
   hit-test change, not a layout change.
6. **640×480 analysis when the phone can afford it.** Ask the camera for
   640×480 and fall back to 320×240; benchmark with the hand test's own counters
   before/after (`looked`, `lost`, `doubted`, `clicks`).
7. **Never sleep the camera while the pointer is visible.** Keep the awake
   window while a hand was seen in the last 2 s.

Every one of these is measurable with the counters the app already prints, so a
change can be argued with numbers instead of impressions.

## What you can do right now, without a new build

In the app, in this order:

1. **Settings → Control → hand size**: choose the bigger hand model
   (`Hat er boro model`). It costs battery but tracks far away better.
2. **Settings → pinch ease** (`Pinch koto shohoje dhorbe`): move it one step
   towards "easier". If you get accidental clicks, go back one step.
3. **Settings → screen/hand resolution** (`Screen er dana norom koro`): turn it
   off if the phone is fast; it keeps the analysis sharper.
4. **Light.** MediaPipe needs contrast: a lamp in front of you, not behind.
5. **Hand distance.** Hold the hand 30–50 cm from the phone, fingers spread.
   Closer than 20 cm the hand leaves the frame, further than 70 cm it is too few
   pixels at 320×240.
6. **Volume-button click** (`Camera bondho. Volume button diye click koro`) or a
   Bluetooth mouse/controller as the reliable fallback — both bypass pinch
   detection entirely.
7. **More → Hand test** gives you the real numbers. If `lost` is high, it is the
   drop-out bug above, not your hand.

## Why this is not fixed in the APK you download here

* The app's source is not published in this repository (or in the upstream one);
  `download/` contains signed builds only.
* Editing strings or code inside an APK invalidates its v2 signature
  (`CN=Batash VR`, certificate `7df0785b…04d5`), and Android refuses to install an
  update over it — every user would have to uninstall and lose their settings.
  Re-signing would also break the update checker in `CHANGELOG.md`/`README.md`,
  which compares against the certificate and SHA-256 published here.

So the fixes above have to land in the source and come back as a new release.
Until then the app-side remedies in the previous section are what actually helps.
