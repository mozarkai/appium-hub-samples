# Credentials and IDs

What you send to the hub: a credential (a User-level API key, or a portal token for trials) and your organization, project and app IDs, and how to keep them in `.env`.

[← Back to README](../README.md)

## Get the credentials

You need a **credential** (an API key, or a portal token for quick trials), your **organization ID** (`orgId`), your **project ID** (`projectId`) and your **app ID** (`appId`). The sections below show where each one is.

| Credential | Use it for | Lifetime |
|---|---|---|
| **API key** (recommended) | Anything configured or long-running: CI, scheduled runs, shared configs. Sent with your Mozark account email. | You choose the expiry date when you create it. |
| **Portal token** | Quick trials and basic tests while you learn the hub. Sent as `Authorization: Bearer <token>` or as the `mozark:secret` capability. | Temporary. Copy a fresh one when it expires. |

### Sign in

1. Open https://testinfra.mozark.ai and sign in.
2. Check the header at the top right: it shows the organization, app and project you are working in (see the screenshot in [IDs](#ids)). Every value below applies to that selection. To switch, click your name at the top right and choose from the Organization, App and Project lists ([Workspace and devices](workspace-and-devices.md)).

### IDs

- **Organization ID, app ID and project ID:** in the Admin Portal (https://config.mozark.ai) open **Organizations**, **Apps** or **Projects** and copy the ID with the copy button in its row ([Organization › App › Project](workspace-and-devices.md#organization--app--project)). If these pages are not visible, ask your organization admin.

  <img src="images/admin-projects-copy-id.png" alt="Admin Portal > Projects: the copy button left of the project name copies the project ID" width="800">

  *Admin Portal > Projects. The copy button left of the project name copies the project ID.*

- **Project ID, alternative:** go to **Appium Testing > Quick Start**. Step 1, **Hub Endpoint**, shows the project ID inside the hub URL.

<img src="images/01-quick-start-hub-url-and-token.png" alt="The Quick Start page: the hub URL with your project ID, and the portal token" width="800">

*The Quick Start page shows the project ID inside the hub URL. Copy only the value after `projectId=`; your Appium client's URL is [https://appium-hub.mozark.ai/wd/hub](https://appium-hub.mozark.ai/wd/hub).*

> **Important:** copy only the ID and paste the ID alone into your Appium client, without the URL that carries `?projectId=`. See [Hub URL format](appium-client-and-capabilities.md#hub-url-format).

### API key (recommended)

Use an API key for any configured or long-running setup: CI, scheduled runs, shared configs. You create it in the Admin Portal and choose its expiry date there. It is sent as the key plus the email of the user who created it.

1. In the Admin Portal go to **Integrations > API keys** and click **Generate API key**.
2. In the dialog, choose **Key Level: User**, enter an **API key name** and set the **Expiry date**. The dialog suggests a date one year ahead.
3. Copy the key when it is shown. Store it as a secret (your CI's secret store, or `.env`).
4. Create a new key before the old one expires. Revoke a key on the same page if it leaks.

The hub accepts **User-level** keys only, together with the email of the user who created the key. A key sent with any other email is refused with 401, and so is an Organization-level key. Full steps are in [API key management](api-key-management.md).

On **Appium Testing > Quick Start**, step 2, select **API Key** to see how the credential is sent.

<img src="images/02-quick-start-api-key.png" alt="The API Key option on the Quick Start page" width="800">

*The Quick Start text "no session expiry" means the key does not end with your portal session. It still stops working on the expiry date you set; the key list shows it as **Valid until**.*

How the samples send it:

- **Session start:** `username` and `apiKey` inside `mozark:options` (the hub also accepts the headers `X-Username` and `X-Api-Key`; the capability form works in every Appium client). Send this pair or `mozark:secret` (a portal token), one of the two.
- **Device lists** (`/devices`, `/devices/free`): the headers `X-Username` and `X-Api-Key`.
- **App upload** (the Mozark file store, used only for app uploads): the portal token, or the same API key headers. `test_native_app.py` sends the token when `MOZARK_TOKEN` is set, and the API key otherwise. See [App upload and file management](apps-and-file-management.md).

When both credentials are set, session start and device lists use the API key, and app upload uses the token.

### Portal token (trials)

The portal token is temporary. Use it to try things and write basic tests.

1. Go to **Appium Testing > Quick Start**.
2. Step 2, **Authentication**, shows your token (see the screenshot in [IDs](#ids)). Click the copy button.
3. Paste it into `.env` as `MOZARK_TOKEN` (see [Values](#values)).

When a request returns **401**, the token has expired: copy a fresh one from the same page. For anything configured or automated, use an API key ([API key (recommended)](#api-key-recommended)).

## Values

Copy `.env.example` to `.env` in the folder you will run (`python/` or `javascript/`). Fill in **one** credential block (API key or portal token) and the three IDs. The samples refuse a value that still starts with `<`, and name the variable.

| Name | Where to find it |
|---|---|
| `MOZARK_USERNAME` | API key option. The email of the user who created the key ([API key (recommended)](#api-key-recommended)) |
| `MOZARK_API_KEY` | API key option. Admin Portal > Integrations > API keys > Generate API key ([API key (recommended)](#api-key-recommended)) |
| `MOZARK_TOKEN` | Portal token option, for quick trials: Appium Testing > Quick Start > Authentication ([Portal token (trials)](#portal-token-trials)). Used for app uploads when set. |
| `MOZARK_ORG_ID` | Your organization ID (`orgId`): Admin Portal > Organizations > copy ([IDs](#ids)) |
| `MOZARK_PROJECT_ID` | Your project ID (`projectId`): Admin Portal > Projects > copy, or the hub URL on Appium Testing > Quick Start ([IDs](#ids)) |
| `MOZARK_APP_ID` | Your app ID (`appId`): Admin Portal > Apps > copy. Optional for the hub (a blank value is refused). This is the portal app, distinct from your Android package name or iOS bundle ID. The samples read it from here. |
| `MOZARK_HUB_URL` | Optional. Default [https://appium-hub.mozark.ai](https://appium-hub.mozark.ai). The samples add `/wd/hub` themselves. |
| `MOZARK_FILES_URL` | Python only, optional. The Mozark file store, used only for app uploads. Default [https://api-testinfra.mozark.ai/files](https://api-testinfra.mozark.ai/files) |
| `MOZARK_APP_FILE` | Python only, `test_native_app.py`: the path to your `.apk` (Android) or `.ipa` (iOS) |
| `MOZARK_DEVICE_BRAND`, `MOZARK_DEVICE_MODEL_NAME`, `MOZARK_DEVICE_OS_VERSION`, `MOZARK_DEVICE_IDS` | Optional device choice ([Device selection](device-selection.md)). Both samples read them. |
| `MOZARK_PIN_FREE_DEVICE` | JavaScript only, optional. 1 = list free devices and pin one ([Optional: list free devices and pin one](device-selection.md#optional-list-free-devices-and-pin-one)) |

```sh
# fill in ONE of the two credential blocks
MOZARK_USERNAME=your-account-email
MOZARK_API_KEY=your-api-key
# or, for quick trials: MOZARK_TOKEN=your-token
MOZARK_ORG_ID=your-org-id
MOZARK_PROJECT_ID=your-project-id
MOZARK_APP_ID=your-app-id
```

### Keep the credential safe

- Treat the API key and the portal token like passwords. Anyone who has one can use your organization's devices until it expires or is revoked.
- Keep it in `.env` only. `.env` is listed in `.gitignore`, so it stays out of source control.
- Keep it out of scripts and logs: the samples read it from the environment and do not print or log it.
- The credential is added to the capabilities last, at session start (`username` and `apiKey` in `mozark:options`, or `mozark:secret` for a token). If you log your capabilities, log them before that step.
- Appium clients can log the new-session request, which includes the credential, at DEBUG (Python) or info and debug (WebdriverIO). Keep those log levels off in CI and keep those logs private. You can instead send the API key as the headers `X-Username` and `X-Api-Key`, which the hub also reads on session start.
- Send the token as a header or capability; the `?authToken=` URL form places the token in server logs.
- If an API key leaks, revoke it in the Admin Portal and generate a new one. If a token leaks, tell Mozark support at once; it stops working when it expires.

---

[← Back to README](../README.md)
