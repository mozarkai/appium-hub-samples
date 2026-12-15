# Getting started

This guide takes you from a new portal login to a passing first test in about 15 minutes.

[← Back to README](../README.md)

## Overview

- **Real devices.** Mozark hosts real Android, iOS, webOS and Tizen devices. You drive them with any Appium client.
- **A hosted Appium server.** The hub *is* the Appium server: [https://appium-hub.mozark.ai/wd/hub](https://appium-hub.mozark.ai/wd/hub). Appium runs on the hub; the tests connect to it with an Appium client.
- **Standard WebDriver.** The hub speaks the W3C WebDriver protocol. Capabilities use the `appium:` and `mozark:` prefixes.
- **Results in the portal.** Every session appears in the portal at https://testinfra.mozark.ai. The samples turn on screen recording, screenshots and device logs for each session ([Mozark additional capabilities](mozark-capabilities.md)).
- **Ready-to-run samples:**

| File | What it does |
|---|---|
| `python/mozark_client.py` | Helper used by the Python samples. Builds the capabilities (the hub picks the device; optional filters and pinning), lists free devices on request, uploads an app (`.apk` or `.ipa`, waiting for the iOS re-sign) and starts a session. It asks again only when the device is busy, could not start Appium, or the service is briefly unavailable, and stops at once when your plan limit refuses the start. |
| `python/test_android_chrome.py` | Chrome on Android. Opens a page and checks its title. |
| `python/test_ios_safari.py` | Safari on iOS. Opens a page, checks the title and saves a screenshot. |
| `python/test_native_app.py` | Uploads your `.apk` or `.ipa` and starts a session with it on Android or iOS (`appium:app = mzfile://<fileId>`). |
| `python/examples/advanced_js_and_cookies.py` | Chrome on Android: runs a small and a large script (`python/assets/big-script.js`) with `execute_script`, reads the cookies, clears them and checks they are gone. |
| `python/examples/session_options_and_assets.py` | Chrome on Android with performance capture turned on; after the session it waits for the uploads and lists the files. |
| `javascript/test_android_chrome.js` | The Android Chrome test, written with WebdriverIO. |

Every sample ends its session with `quit()` in a `finally` block, so the device is always released.

## Prerequisites

- **Python 3.10 or later** for the `python/` samples, or **Node.js 22.23.4+, 24.22.1+ or 26.12.1+** for the `javascript/` samples.
- **A Mozark portal login** with access to an organization, a project and an app.
- **Network access** to `appium-hub.mozark.ai` and `api-testinfra.mozark.ai` (the Mozark file store, used only for app uploads) from the machine that runs your tests.

## Run a first test

Before you run, get a credential and your IDs ([Credentials and IDs](credentials.md)) and fill in `.env` ([Values](credentials.md#values)).

### Python

```sh
cd python
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env          # then fill in .env
python test_android_chrome.py
```

The run ends with `PASS` and the session ID. Then try `python test_ios_safari.py`, or the scripts and cookies example: `python examples/advanced_js_and_cookies.py`.

### JavaScript (WebdriverIO)

```sh
cd javascript
npm install
cp .env.example .env          # then fill in .env
node test_android_chrome.js
```

## Results

- **In the portal:** **Automation > Appium Testing > View Sessions**. Screenshots are uploaded while the session runs; the video and the logs are uploaded after it ends, so allow some time before they appear.
- **Recording capabilities.** The samples turn on these capabilities under `mozark:options.additionalCapabilities`:

  ```json
  "additionalCapabilities": {
    "recordDeviceScreen": true,
    "captureDeviceScreenShots": true,
    "captureDeviceLogs": true
  }
  ```

- **More outputs.** Performance capture, webcam and network logs: [Mozark additional capabilities](mozark-capabilities.md). Listing a session's files through the API: [Session files](session-files.md).

---

[← Back to README](../README.md)
