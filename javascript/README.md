# JavaScript (WebdriverIO) sample

Node.js 22.23.4+, 24.22.1+ or 26.12.1+. Full guide: [Getting started](../docs/getting-started.md).

```sh
npm ci                        # or: npm install
cp .env.example .env          # then fill in .env (see ../docs/credentials.md#values)
node test_android_chrome.js   # or: npm run test:android-chrome
```

Set `MOZARK_PIN_FREE_DEVICE=1` to list free devices and pin one ([Device selection](../docs/device-selection.md)). Set `MOZARK_SESSION_OPTIONS` (for example `captureAppProfile`) to turn on more [session outputs](../docs/mozark-capabilities.md). If a run fails, see [Errors and troubleshooting](../docs/errors-and-troubleshooting.md). [← Back to README](../README.md)
