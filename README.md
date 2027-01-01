<p align="center"><img src="media/banner.jpg" alt="Batash VR: hand-controlled VR on an ordinary Android phone" width="100%"></p>

<p align="center">
<a href="../../raw/main/download/BatashVR.apk"><b>Download the APK</b></a> ·
<a href="#install">Install</a> ·
<a href="README.bn.md">বাংলা</a> ·
<a href="https://discord.gg/nnP5bwHVqQ">Discord</a> ·
<a href="../../issues">Report a problem</a>
</p>

<p align="center"><a href="DONATE.md"><kbd>&nbsp;💛 Support Batash VR&nbsp;</kbd></a></p>

<h3 align="center">Latest version: 0.28.11 (31 December 2026)</h3>

<p align="center">The version is written at the top of the app's first page. You can also see it in your phone's <b>Settings → Apps → Batash VR</b>. From 0.28.11 on the app tells you itself when there is a newer one. If your number is lower, download the APK again and install it over the old one. <a href="CHANGELOG.md">What is new</a></p>

Batash VR turns an ordinary Android phone into a VR headset that you control with your bare hand. App windows float in your own room, and you point, pinch and drag them. There is no controller to buy.

A Meta Quest 3S costs about 50,000 taka in Bangladesh. This project is one person's attempt to get something like it out of a phone they already own.

<p align="center"><img src="media/kopa.gif" alt="Kopa: cutting flying blocks with a katana over a river" width="480"></p>
<p align="center"><sub>Kopa, the built-in block-cutting game. This clip was rendered on a computer from the game code of an earlier version.</sub></p>

## What it does

- **Follows your hand with the phone's back camera.** Touch thumb and index finger together to click, or tap a window with one finger.
- **Follows your head without a gyroscope.** The app watches how your room moves in the camera picture. It was built on a phone that has no gyroscope at all.
- **Floats windows in your room:** YouTube, a browser, notes, a calculator, photos, a clock and a teleprompter. Leave a window in one spot of the room, or let it come along with you.
- **Cinema:** watch videos on a big screen in a dark hall, including 360° and 3D videos.
- **Kopa:** cut flying blocks with a katana by a river in the early light. There is no music, only birds, water, wind and the sound of your cuts. A short lesson shows you how to play.
- **Onubad:** look at English text and read it in Bangla, on the phone itself.
- **Bangla typing:** write "ami valo asi" and get Bangla letters.
- **Places:** swap your room for a starry night, a lake, a snowy forest and more.
- **Mouse, keyboard and Bluetooth controller** can be used in place of your hand. You choose what each controller button does.
- **A second Android phone as a controller:** use it as a mouse pad, as game buttons, or as the sword in Kopa.
- **Your phone's own apps** in windows, after a one-time set-up. Pin the ones you use most.
- **Website apps:** Facebook, Messenger, Instagram, TikTok, WhatsApp, Telegram and more, each in its own window.
- **Menus in 8 languages:** English, Banglish, Arabic, Hindi, Indonesian, Portuguese, Spanish and Turkish. There is a tutorial inside the app.
- **Recording:** save what you see as an upright 9:16 video, ready to post.

| The menu | Places |
| --- | --- |
| <img src="media/menu.jpg" alt="The menu floating in a room"> | <img src="media/places.jpg" alt="Choosing a place, with the starry night around you"> |

<sub>Pictures come from an emulator and from earlier versions, so details may look different.</sub>

## What you need

- Android 9 or newer. Nearly all phones of recent years are 64-bit; for older 32-bit phones there is a file of its own
- A working back camera
- For the full VR view: any phone VR box that leaves the back camera uncovered. A short lens setup matches the picture to your eyes. You can also try the app with the phone in your hand.

> [!NOTE]
> Batash VR is young. It is made and tested on one phone, a Honor X7e (Helio G81 Ultra, 6 GB RAM, Android 16), held in the hand and in a Shinecon G10 headset. Version 0.28.6 ran at 33 to 35 fps there. Users have reported 0.25 running well on a Samsung Galaxy S20 FE and with problems on an Infinix GT 30 Pro. If you try it on another phone, please [tell us how it went](../../issues/new?template=phone-report.yml).

## Install

1. On your phone, download [BatashVR.apk](../../raw/main/download/BatashVR.apk) (69 MB), now version 0.28.11. If your phone says the app does not fit it, it may be an older 32-bit phone: take [BatashVR-32bit.apk](../../raw/main/download/BatashVR-32bit.apk) (61 MB). That file has not been tried on a phone yet.
2. Open the file. Android asks you to allow installs from your browser: allow it, then go back and tap **Install**.
3. Google Play Protect may warn that it does not know the app, because it does not come from the Play Store.
4. Open Batash VR and allow the camera.

To update, install the new APK over the old one. Your settings stay. The menus are in English, and you can switch the language in Settings. Banglish is Bangla in English letters.

> [!TIP]
> You can check that the file arrived whole. `sha256sum BatashVR.apk` should print `2299841bbec73c64994b6858b0c36d30f3621d33b4dc9429bd5d517c911dc4d4` (on Windows, `certutil -hashfile BatashVR.apk SHA256`). The same numbers are in [download/SHA256SUMS.txt](download/SHA256SUMS.txt) and in the [changelog](CHANGELOG.md). If yours differs, do not install it: download it again.

## How to use it

| To do this | Do this |
| --- | --- |
| Aim | Look at the thing |
| Click | Touch thumb and index finger together |
| Scroll | Hold the pinch and move your hand up or down |
| Move a window | Hold the bar under it and turn |
| Bring a window closer or push it away | Hold the bar and pull or push your hand |

Good light helps the camera see your hand.

## Your computer's screen in VR

BatashPC is a small Windows program that shows your computer's screen as a window in VR, where you can click and type on it.

1. On your computer, download [BatashPC.zip](../../raw/main/download/BatashPC.zip) (version 0.5), unzip it and run `BatashPC.exe`. There is nothing to install. Its window is in Banglish.
2. Allow network access if Windows asks. Keep the phone and the computer on the same router.
3. In Batash VR on the phone, open the menu, then **More** and **Computer**, and pick your computer's name.
4. The first time, check that both show the same number and press **Ha, eki number** (yes, same number) on the computer.

Please know before you try it:

- It is early. It can get hot and laggy, and the computer's fans may run loud.
- If the window in VR stays empty, press **VR e khali? Chapo** in BatashPC on the computer, up to three times.
- There is no sound from the computer yet.
- The program is not signed, so Windows may warn about it or block it. Please do not switch off Windows security to run it.
- It has had very little testing: on few computers, and nobody has confirmed version 0.5 with a phone yet.

## Hand tracking and clicking

If the hand seems to let go, or clicking takes several tries, `HAND-TRACKING.md`
explains what the app does, which settings help today, and which changes the
source needs. `More > Hand test` in the app prints the counters (`looked`,
`lost`, `doubted`, `clicks`) that the report is based on.

## Bengali

The complete Bengali word list (632 of 632 messages, where the other languages
cover 45–84%) is in `i18n/`. `i18n/README.md` says how it is wired into the app,
`tools/check_i18n.py` checks it. A published APK cannot carry it yet: changing
strings inside a signed APK breaks the signature, so the pack ships with the next
build.

## Known problems

- The camera sees a very fast hand as a blur. The pointer can then fall behind, and the ghost hand can be wrong for a moment.
- In dim light the hand is often not found.
- Windows that should stay in place can still move a little. After a longer walk through the room they can stand 25 to 50 cm off for a while, above all on phones without a gyroscope.
- Typing with one finger on the VR keyboard and using a second phone as a mouse pad were improved, but have had little testing.
- The phone gets warm. Version 0.28.6 used about 18% of the battery an hour and reached 43 °C on the test phone.
- A Bluetooth controller and the wireless debugging set-up have been tried on few or no real devices.
- Some older phones cannot open their own apps inside VR at all. The app tells you when that is so.
- The computer program (BatashPC) can get hot and laggy, see [below](#your-computers-screen-in-vr).
- Walking around works only roughly, and not at all inside the places.

To open your other phone apps in VR, follow the set-up on the app's first page. It uses Android's wireless debugging and needs no extra app. Shizuku also works.

## Privacy

Hand and head tracking run on your phone, and so does Onubad. Four things use the internet: web pages and YouTube, voice typing, Google's text reader (ML Kit), which sends Google usage statistics but not your pictures or text, and a look at this page's list of versions once a day, which sends nothing about you or your phone. You can switch that last one off in Settings.

The app asks for these permissions:

- **Camera** — to see your hand and the room around you. Nothing is recorded or sent unless you press record.
- **Microphone** — for voice typing and for recording. Nothing is listened to until you press the button.
- **Location** — only for the compass and the direction reading. Where you are never leaves the phone, and everything else works if you say no.
- **Photos** — only when you open a picture of your own in a window.
- **Notifications** — only to keep the link to a second phone or to your computer alive while you are in VR.

With that daily look switched off, the app contacts nothing at all on its own.

## Help and news

Join the [Batash VR Discord](https://discord.gg/nnP5bwHVqQ) to ask for help, report a bug, suggest an idea or hear about new versions first. Testers whose phone has a gyroscope or a wide camera are very welcome. English and Bangla are both fine.

## Like it?

Give the repository a ⭐ so that more people find it, and follow the account to see what comes next. What changed in each version is in the [changelog](CHANGELOG.md).

If you want to help with money, see [how to support Batash VR](DONATE.md). The app stays free.

## Using or sharing it? Credit is required

Batash VR is made by **[P-Tanjim](https://github.com/P-Tanjim)**. It is free to use, but if you show, share or use it in anything public, such as a video, post or project, you must say who made it and link here:

```
Batash VR by P-Tanjim: https://github.com/P-Tanjim/batash-vr
```

Please do not present it as your own. The full terms are in [LICENSE.md](LICENSE.md).

## Work by others

The source code of Batash VR is not published. The app uses work by others, listed with their licences in [CREDITS.md](CREDITS.md).

Batash VR is not connected to Meta or Google.
