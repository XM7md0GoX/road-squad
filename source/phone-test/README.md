# Testing on virtual Android phones

GitHub runs this for free on Android 11, 13, 14, 15 and 16. On a new branch called `phone-test`:

- `phone-test.yml` goes into `.github/workflows/`
- `run.sh`, `phone.py`, `shrink.py` and `expect.txt` go into `test/`
- `test/old.apk` is the app people have now, `test/final.apk` the one to be sent out
- `test/new.apk` is the new app with an older game version inside, so it has something to update to
- `test/expect.txt` holds the newest game version on `main`

Push the branch. About ten minutes later the pictures and notes are in the branches `phone-results-30` to `phone-results-36`. The branches can be deleted afterwards.
