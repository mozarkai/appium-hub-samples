# Mozark Appium hub: samples and onboarding guide

Run your Appium tests on real Android and iOS devices hosted by Mozark. The hub *is* the Appium server: [https://appium-hub.mozark.ai/wd/hub](https://appium-hub.mozark.ai/wd/hub). You do not need to install or start Appium on your machine. The hub speaks the W3C WebDriver protocol, capabilities use the `appium:` and `mozark:` prefixes, and every session appears in the portal at https://testinfra.mozark.ai, with video, screenshots and device logs. This repository holds ready-to-run Python and JavaScript samples and a guide that takes you from a new portal login to a passing first test in about 15 minutes.

## Prerequisites

- **Python 3.10 or later** for the `python/` samples, or **Node.js 22.23.4+, 24.22.1+ or 26.12.1+** for the `javascript/` samples.
- **A Mozark portal login** with access to an organization, a project and an app.
- **Network access** to `appium-hub.mozark.ai` and `api-testinfra.mozark.ai` (the Mozark file store, used only for app uploads) from the machine that runs your tests.

## Quick start

1. **Sign in** at https://testinfra.mozark.ai and check the organization, app and project in the header ([Sign in](docs/credentials.md#sign-in)).
2. **Copy your IDs:** in the Admin Portal (https://config.mozark.ai) open **Organizations**, **Apps** or **Projects** and copy the ID with the copy button in its row ([Your IDs](docs/credentials.md#your-ids)).
3. **Get a credential:** a **User-level API key** from Admin Portal > **Integrations > API keys** > **Generate API key** ([API key (recommended)](docs/credentials.md#api-key-recommended)), or, for quick trials, the portal token from **Appium Testing > Quick Start** ([Portal token (trials)](docs/credentials.md#portal-token-trials)).
4. **Fill in `.env`:** copy `.env.example` to `.env` in the folder you will run (`python/` or `javascript/`). Fill in **one** credential block (API key or portal token) and the three IDs ([Your values](docs/credentials.md#your-values)).
5. **Run a first test.** Python:

   ```sh
   cd python
   python3 -m venv .venv && source .venv/bin/activate
   pip install -r requirements.txt
   cp .env.example .env          # then fill in .env
   python test_android_chrome.py
   ```

   JavaScript (WebdriverIO):

   ```sh
   cd javascript
   npm install
   cp .env.example .env          # then fill in .env
   node test_android_chrome.js
   ```

   The run ends with `PASS` and the session ID.
6. **See your results** in the portal under **Automation > Appium Testing > View Sessions**. Screenshots are uploaded while the session runs, the video and logs after it ends ([See your results](docs/getting-started.md#see-your-results)). To capture more (performance samples, live view, webcam, network logs), see [Session options](docs/session-options.md).

## Repo layout

```
.
├── README.md                  this page
├── docs/                      the guide, one topic per page (index below)
│   └── images/                screenshots used by the guide
├── python/
│   ├── mozark_client.py       helper used by the Python samples
│   ├── test_android_chrome.py Chrome on Android
│   ├── test_ios_safari.py     Safari on iOS
│   ├── test_native_app.py     your .apk or .ipa on Android or iOS
│   ├── examples/advanced_js_and_cookies.py
│   ├── examples/session_options_and_assets.py
│   ├── assets/big-script.js
│   ├── requirements.txt
│   └── .env.example
└── javascript/
    ├── test_android_chrome.js the Android Chrome test, written with WebdriverIO
    ├── package.json, package-lock.json
    └── .env.example
```

What each sample does: [Getting started](docs/getting-started.md#what-you-get). Every sample ends its session with `quit()` in a `finally` block, so the device is always released.

## Documentation

| Page | What it covers |
|---|---|
| [Getting started](docs/getting-started.md) | What you get, the samples, a first run, where results appear |
| [Credentials and IDs](docs/credentials.md) | API key, portal token, your IDs, `.env` values, keeping the credential safe |
| [Your workspace and devices](docs/workspace-and-devices.md) | Organization › App › Project; public and private devices |
| [Choosing a device](docs/choosing-a-device.md) | Let the hub pick, pin a free device, restrict the pick to a set |
| [Capabilities and your own Appium client](docs/capabilities.md) | Connecting your own client, the `?projectId` trap, organization scope, JSON capabilities |
| [Apps and uploads](docs/apps-and-uploads.md) | Upload in the portal, iOS re-signing, `fileId`, managing files, upload through the API |
| [Session options](docs/session-options.md) | Recording, logs, live view and live interact, webcam, TVs, performance capture, network logs; files after the session |
| [Session limits](docs/sessions-and-limits.md) | Idle limit, `appium:newCommandTimeout`, after a session |
| [Errors and troubleshooting](docs/errors-and-troubleshooting.md) | Session-start errors and what to do; common symptoms |
| [Common questions](docs/faq.md) | Listing devices, parallel runs, reusing a session |
| [Managing users](docs/managing-users.md) | Roles, invite, change a role, remove a user |
| [Managing API keys](docs/managing-api-keys.md) | Create, view, rotate, revoke, expiry |
| [API reference](docs/api-reference.md) | Every hub and file-store call and its credential |

Sample quick starts: [python/README.md](python/README.md), [javascript/README.md](javascript/README.md).

## Versions

This guide was checked on 9 December 2026 against the source code of these versions:

| Service | Version |
|---|---|
| Appium hub (`appium-hub.mozark.ai`) | 3.22.2 |
| Device controller | 4.0.0.beta58 |
| Live view pages (`interact.mozark.ai`) | 3.3.37 |
| Portal (`testinfra.mozark.ai`) | 1.2.4 |
| Platform backend | 2.12.0 |
| File store | 2.6.0 |

## Support

Contact Mozark support at **sahil@mozark.ai**. To help us answer quickly, include:

- the session ID (printed by the samples at the end of each run),
- the time of the run and your time zone,
- the device model,
- the full error message.

Never include your portal token or API key. To report a security issue, see [SECURITY.md](SECURITY.md).

## License

Released under the MIT License; see [LICENSE](LICENSE).
