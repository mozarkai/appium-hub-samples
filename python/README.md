# Python samples

Python 3.10 or later. Full guide: [Getting started](../docs/getting-started.md).

```sh
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env          # then fill in .env (see ../docs/credentials.md#values)
python test_android_chrome.py                # Chrome on Android
python test_ios_safari.py                    # Safari on iOS
python examples/advanced_js_and_cookies.py   # scripts and cookies, Chrome on Android
python examples/session_options_and_assets.py # performance capture, file list
python test_native_app.py                    # your .apk or .ipa: set MOZARK_APP_FILE
```

See [App upload and file management](../docs/apps-and-file-management.md) for `test_native_app.py`, and [Errors and troubleshooting](../docs/errors-and-troubleshooting.md) if a run fails. [← Back to README](../README.md)
