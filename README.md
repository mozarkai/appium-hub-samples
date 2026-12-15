# Mozark Appium hub: samples and onboarding guide

> **Appium hub version:** these docs describe Mozark Appium hub **3.22.2**.

Run your Appium tests on real Android, iOS, webOS and Tizen devices hosted by Mozark. The hub *is* the Appium server: [https://appium-hub.mozark.ai/wd/hub](https://appium-hub.mozark.ai/wd/hub). Appium runs on the hub; the tests connect to it with an Appium client. The hub speaks the W3C WebDriver protocol, capabilities use the `appium:` and `mozark:` prefixes, and every session appears in the portal at https://testinfra.mozark.ai. The samples turn on screen recording, screenshots and device logs for each session ([Mozark additional capabilities](docs/mozark-capabilities.md)). This repository holds ready-to-run Python and JavaScript samples and a guide that takes you from a new portal login to a passing first test in about 15 minutes.

## Prerequisites

- **Python 3.10 or later** for the `python/` samples, or **Node.js 22.23.4+, 24.22.1+ or 26.12.1+** for the `javascript/` samples.
- **A Mozark portal login** with access to an organization, a project and an app.
- **Network access** to `appium-hub.mozark.ai` and `api-testinfra.mozark.ai` (the Mozark file store, used only for app uploads) from the machine that runs your tests.

## Quick start

1. **Sign in** at https://testinfra.mozark.ai and check the organization, app and project in the header ([Sign in](docs/credentials.md#sign-in)).
2. **Copy your IDs:** in the Admin Portal (https://config.mozark.ai) open **Organizations**, **Apps** or **Projects** and copy the ID with the copy button in its row ([IDs](docs/credentials.md#ids)).
3. **Get a credential:** a **User-level API key** from Admin Portal > **Integrations > API keys** > **Generate API key** ([API key (recommended)](docs/credentials.md#api-key-recommended)), or, for quick trials, the portal token from **Appium Testing > Quick Start** ([Portal token (trials)](docs/credentials.md#portal-token-trials)).
4. **Fill in `.env`:** copy `.env.example` to `.env` in the folder you will run (`python/` or `javascript/`). Fill in **one** credential block (API key or portal token) and the three IDs ([Values](docs/credentials.md#values)).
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
6. **See your results** in the portal under **Automation > Appium Testing > View Sessions**. Screenshots are uploaded while the session runs, the video and logs after it ends ([Results](docs/getting-started.md#results)). To capture more (performance samples, webcam, network logs), see [Mozark additional capabilities](docs/mozark-capabilities.md).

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

What each sample does: [Getting started](docs/getting-started.md#overview). Every sample ends its session with `quit()` in a `finally` block, so the device is always released.

## Documentation

| Section | Page | Covers |
|---|---|---|
| **Get started** | [Getting started](docs/getting-started.md) | Overview, samples, first run, results |
| | [Credentials and IDs](docs/credentials.md) | API key, portal token, IDs, `.env` setup, keeping the credential safe |
| **Account and access** | [Workspace and devices](docs/workspace-and-devices.md) | Organization › App › Project; public and private devices |
| | [User management](docs/user-management.md) | Roles, invites, role changes, removal |
| | [API key management](docs/api-key-management.md) | Create, view, rotate, revoke, expiry |
| **Devices** | [Supported platforms](docs/supported-platforms.md) | Android, iOS, webOS and Tizen: capabilities per platform, TV rules |
| | [Device selection](docs/device-selection.md) | Automatic pick, pinning, device sets, device status |
| | [Device policies](docs/device-policies.md) | Guarded screens, device reset after a session |
| **Apps and file management** | [App upload and file management](docs/apps-and-file-management.md) | Portal upload, iOS re-signing, `fileId`, file management, API upload |
| **Sessions** | [Appium client and capabilities](docs/appium-client-and-capabilities.md) | Client setup, hub URL format, organization scope, platform-managed capabilities, example capabilities |
| | [Mozark additional capabilities](docs/mozark-capabilities.md) | `mozark:options`, `mozark:secret`, session outputs: recording, logs, webcam, performance and network capture |
| | [Session files](docs/session-files.md) | When files arrive, where to find them, performance sample format |
| | [Session limits](docs/session-limits.md) | Idle limit, longest session, command limits, parallel sessions |
| **Reference and support** | [API reference](docs/api-reference.md) | Hub and file-store endpoints and their credentials |
| | [Errors and troubleshooting](docs/errors-and-troubleshooting.md) | Session errors, full slots, common symptoms |
| | [FAQ](docs/faq.md) | Device listing, parallel runs, session reuse |
| | [Roadmap](docs/roadmap.md) | Features in development and planned |

Sample quick starts: [python/README.md](python/README.md), [javascript/README.md](javascript/README.md).

## Support

Contact Mozark support at **support@mozark.ai**. To get a quick answer, include:

- the session ID (printed by the samples at the end of each run),
- the time of the run and your time zone,
- the device model,
- the full error message.

Leave the portal token and API key out of support requests. To report a security issue, see [SECURITY.md](SECURITY.md).

## License

Released under the MIT License; see [LICENSE](LICENSE).
