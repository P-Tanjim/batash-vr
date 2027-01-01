# Work by others in this app

- Surroundings: Poly Haven (polyhaven.com), CC0. Pictures used: rogland_clear_night, lakeside_sunrise, venice_sunset, cape_hill, kiara_1_dawn, snowy_forest_path_01, simons_town_rocks, kloppenheim_06_puresky, pretville_cinema.
- Icons: Ionicons, MIT.
- The sounds of nature in the game, shortened, made quieter and joined to go round without an end. The sounds of cutting a block are computed by the app itself.
  - Birds: a wood thrush in the morning, by kvgarlic, freesound.org sound 156826, CC0.
  - Water: a stream, by gluckose, freesound.org sound 333987, CC0.
  - Wind: by felix.blume, freesound.org sound 217506, CC0.
  - Crickets: by Lisa Redfern, soundbible.com 2083, public domain.
- Font: Inter, SIL Open Font License 1.1.
- Hand models (`hand_find.tflite`, `hand_read.tflite`, `hand_read_light.tflite`): the palm detector and the full and light landmark models of Google MediaPipe Hands, Apache 2.0. They run on Google LiteRT 2.4.2, Apache 2.0. What leads from the camera picture to the models and from one model to the next is this app's own code, after the arithmetic that MediaPipe publishes with them.
- The picture with which the app checks at the start whether the phone reads hands rightly: `pointing_up.jpg` from MediaPipe's test pictures, Apache 2.0. Changed: made smaller.
- Sharpening: RCAS from AMD FidelityFX Super Resolution 1.0, MIT.
- Other apps in windows: Shizuku API, Apache 2.0.
- Common Bangla words (`bangla.txt`): FrequencyWords by Hermit Dave, from OpenSubtitles, CC BY-SA 4.0. Changed: only words in Bangla letters that occur at least 4 times.
- The hand that holds the katana: made by adapting the right hand of the WebXR Input Profiles assets (`generic-hand`, Amazon.com, Inc. or its affiliates), MIT.
- English to Bangla: Mozilla's Firefox Translations model en-bn, MPL 2.0 (https://www.mozilla.org/MPL/2.0/), from https://github.com/mozilla/translations. Changed: unpacked. The code that runs it is this app's own.
- The link to a computer: own code on these libraries. Encryption: snow (the Noise protocol) and RustCrypto's parts below it, Apache 2.0 or MIT; curve25519-dalek and subtle, BSD 3-Clause. Mending lost packets: reed-solomon-simd, MIT and BSD 3-Clause. On the phone: jni, MIT or Apache 2.0. On the computer (BatashPC): windows, fast_image_resize, if-addrs, MIT or Apache 2.0; yuv, BSD 3-Clause or Apache 2.0; OpenH264 by Cisco, BSD 2-Clause.

## Libraries in the app
The app is built on these open source libraries. Each keeps its own licence.

- AndroidX (activity, appcompat, core, collection, fragment, lifecycle, savedstate, startup, tracing, annotation), Apache 2.0.
- Kotlin standard library and kotlinx.coroutines, Apache 2.0.
- Conscrypt (`org.conscrypt`), the TLS provider, Apache 2.0.
- Firebase Components and DataTransport, Apache 2.0. They carry the usage statistics of ML Kit, nothing else.
- EmojiCompat (`androidx.emoji2`), Apache 2.0.
- Sui (`rikka.sui`), Apache 2.0.

## Text reading
Google ML Kit (text-recognition 16.0.1), closed source, under the ML Kit terms of service
(https://developers.google.com/ml-kit/terms). It works on the phone; ML Kit sends Google usage statistics, not the
pictures or texts.
