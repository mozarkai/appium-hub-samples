# Python samples

Python 3.10 or later. Full guide: [Getting started](../docs/getting-started.md).

```sh
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env          # then fill in .env (see ../docs/credentials.md#your-values)
python test_android_chrome.py                # Chrome on Android
python test_ios_safari.py                    # Safari on iOS
python examples/advanced_js_and_cookies.py   # scripts and cookies, Chrome on Android
python examples/session_options_and_assets.py # performance capture, live view, file list: set MOZARK_TOKEN
python test_native_app.py                    # your .apk or .ipa: set MOZARK_APP_FILE and MOZARK_TOKEN
```

See [Apps and uploads](../docs/apps-and-uploads.md) for `test_native_app.py`, and [Errors and troubleshooting](../docs/errors-and-troubleshooting.md) if a run fails. [← Back to README](../README.md)
