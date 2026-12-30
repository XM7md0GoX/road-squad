# Testing on virtual Android phones

GitHub runs this for free on Android 11, 13, 14, 15 and 16. On a new branch called `phone-test`:

- `phone-test.yml` goes into `.github/workflows/`
- `run.sh`, `phone.py`, `perf.py`, `shrink.py` and `expect.txt` go into `test/`
- `test/old.apk` is the app people have now, `test/final.apk` the one to be sent out
- `test/new.apk` is the new app with an older game version inside, so it has something to update to
- `test/expect.txt` holds the newest game version on `main`

Push the branch. About ten minutes later the pictures and notes are in the branches `phone-results-30` to `phone-results-36`. The branches can be deleted afterwards.

## How smooth is the start of a run?

A branch called `phone-diag` runs `perf.py` instead: it starts the same run again and again with two apps, `test/a.apk` (before) and `test/b.apk` (after), and notes the longest stops. Both need a page that records its pictures: put a script at the top of the page that wraps `requestAnimationFrame` and pushes `[time, length of our code, time since the picture before]` to `self.__f`, sets `self.__t0` when `#go` is tapped, and marks that moment with `performance.mark('TAP')`. The results are in `phone-diag-results-34` and `phone-diag-results-36`, with a recording of one start that Chrome's performance tools can open.
