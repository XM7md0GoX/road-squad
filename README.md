# Road squad

A 3D army runner for phones. One soldier runs down a road and never stops shooting: grow him into an army, pick powers, and beat the boss at the end.

**Get the Android app:** [Road-squad.apk](https://github.com/XM7md0GoX/road-squad/raw/main/Road-squad.apk) (Android 7 or newer). Open the file on the phone and allow the install. It installs over an older version and keeps your progress.

## The app updates itself

Each time it opens with internet, the app reads `version.json` here. If that names a newer version, it downloads `game.html`, checks that it arrived whole, and starts it from the title screen. Progress stays. If a new version doesn't start on a phone, the app goes back to the one before.

So whatever is in `game.html` on the `main` branch runs in everyone's app. Only push there what has been tested.

## Publishing an update

1. Change the game in `source/road-squad.html`. Never edit `game.html` by hand.
2. Write the two files the app reads, with the next version number and one line for the title screen:

   ```
   python3 source/app/make.py release source/road-squad.html 7 "New boss: Lava king" .
   ```

3. Test it: `python3 source/app/test_updates.py`.
4. Commit and push `source/road-squad.html`, `game.html` and `version.json` to `main`. Phones get it the next time they open the app, about five minutes after the push at the earliest.

## Building a new app

This is only needed when the part around the game changes (`source/app/app.py`, the icon, the permissions).

```
ROADSQUAD_KEY=/path/to/roadsquad-signing-key.p12 ROADSQUAD_PASS=... \
python3 source/app/make.py app source/road-squad.html <game version> <app number> <app name> Road-squad.apk
python3 source/app/readapk.py Road-squad.apk
```

The app number must go up by one each time. The signing key is private and is not in this repository. Without the same key, a new app can't install over the old one.

To make a game version wait for a new app, add that app's number at the end of the `release` command. Older apps then keep their version and offer the download.

The tools need Python 3 with `cryptography`, `fonttools` and `pillow`. `source/app/test_updates.py` tests the updating on a pretend phone and needs `playwright` with Chromium. `source/phone-test` runs the app on virtual Android phones with GitHub Actions.

## Lettering

Lilita One, Copyright (c) 2011 Juan Montoreano, with Reserved Font Name "Lilita", under the SIL Open Font License 1.1 (`source/app/OFL.txt`).
Lalezar, Copyright 2015 The Lalezar Project Authors (https://github.com/BornaIz/Lalezar), under the SIL Open Font License 1.1 (`source/app/OFL-Lalezar.txt`). The app carries only its Arabic letters.
