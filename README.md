# Getting started with the Mozark Appium hub

Run your Appium tests on real Android and iOS devices hosted by Mozark. This guide takes you from a new portal login to a passing first test in about 15 minutes.

## Contents

1. [What you get](#1-what-you-get)
2. [Prerequisites](#2-prerequisites)
3. [Get your credentials](#3-get-your-credentials)
    - [3.1 Sign in](#31-sign-in)
    - [3.2 Your IDs](#32-your-ids)
    - [3.3 API key (recommended)](#33-api-key-recommended)
    - [3.4 Portal token (trials)](#34-portal-token-trials)
4. [Your values](#4-your-values)
    - [4.1 Keep your credential safe](#41-keep-your-credential-safe)
5. [Run a first test](#5-run-a-first-test)
    - [5.1 Python](#51-python)
    - [5.2 JavaScript (WebdriverIO)](#52-javascript-webdriverio)
    - [5.3 Connecting your own Appium client](#53-connecting-your-own-appium-client)
    - [5.4 The `?projectId` trap](#54-the-projectid-trap)
    - [5.5 Upload your app](#55-upload-your-app)
    - [5.6 See your results](#56-see-your-results)
6. [Choosing a device](#6-choosing-a-device)
    - [6.1 Default: let the hub pick](#61-default-let-the-hub-pick)
    - [6.2 Optional: list free devices and pin one](#62-optional-list-free-devices-and-pin-one)
    - [6.3 Optional: restrict the pick to a set](#63-optional-restrict-the-pick-to-a-set)
    - [6.4 Organization scope](#64-organization-scope)
7. [Session limits](#7-session-limits)
    - [7.1 Idle limit](#71-idle-limit)
    - [7.2 After a session](#72-after-a-session)
8. [Errors and what to do](#8-errors-and-what-to-do)
9. [Troubleshooting](#9-troubleshooting)
10. [Common questions](#10-common-questions)
11. [Your workspace and devices](#11-your-workspace-and-devices)
    - [11.1 Organization › App › Project](#111-organization--app--project)
    - [11.2 Public and private devices](#112-public-and-private-devices)
12. [Managing users](#12-managing-users)
    - [12.1 Open the Users page](#121-open-the-users-page)
    - [12.2 Roles](#122-roles)
    - [12.3 Invite users](#123-invite-users)
    - [12.4 Change a user's role](#124-change-a-users-role)
    - [12.5 Remove a user](#125-remove-a-user)
13. [Managing API keys](#13-managing-api-keys)
    - [13.1 Open the API keys page](#131-open-the-api-keys-page)
    - [13.2 Create a key](#132-create-a-key)
    - [13.3 View your keys](#133-view-your-keys)
    - [13.4 Rotate a key](#134-rotate-a-key)
    - [13.5 Revoke a key](#135-revoke-a-key)
    - [13.6 When a key expires](#136-when-a-key-expires)
    - [13.7 Keep your key secret](#137-keep-your-key-secret)
14. [API reference](#14-api-reference)
15. [Support](#15-support)

---

## 1. What you get

- **Real devices.** Mozark hosts real Android and iOS devices. You drive them with any Appium client.
- **A hosted Appium server.** The hub *is* the Appium server: `https://appium-hub.mozark.ai/wd/hub`. You do not need to install or start Appium on your machine.
- **Standard WebDriver.** The hub speaks the W3C WebDriver protocol. Capabilities use the `appium:` and `mozark:` prefixes.
- **Results in the portal.** Every session appears in the portal at https://testinfra.mozark.ai, with video, screenshots and device logs.
- **Ready-to-run samples:**

| File | What it does |
|---|---|
| `python/mozark_client.py` | Helper used by the Python samples. Builds the capabilities (the hub picks the device; optional filters and pinning), lists free devices on request, uploads an app (`.apk` or `.ipa`, waiting for the iOS re-sign) and starts a session. It asks again only when the device is busy or could not start Appium. |
| `python/test_android_chrome.py` | Chrome on Android. Opens a page and checks its title. |
| `python/test_ios_safari.py` | Safari on iOS. Opens a page, checks the title and saves a screenshot. |
| `python/test_native_app.py` | Uploads your `.apk` or `.ipa` and starts a session with it on Android or iOS (`appium:app = mzfile://<fileId>`). |
| `python/examples/advanced_js_and_cookies.py` | Chrome on Android: runs a small and a large script (`python/assets/big-script.js`) with `execute_script`, reads the cookies, clears them and checks they are gone. |
| `javascript/test_android_chrome.js` | The Android Chrome test, written with WebdriverIO. |

Every sample ends its session with `quit()` in a `finally` block, so the device is always released.

## 2. Prerequisites

- **Python 3.10 or later** for the `python/` samples, or **Node.js 22.23.4+, 24.22.1+ or 26.12.1+** for the `javascript/` samples.
- **A Mozark portal login** with access to an organization, a project and an app.
- **Network access** to `appium-hub.mozark.ai` and `api-testinfra.mozark.ai` (the Mozark file store, used only for app uploads) from the machine that runs your tests.

## 3. Get your credentials

You need a **credential** (an API key, or a portal token for quick trials), your **organization ID** (`orgId`), your **project ID** (`projectId`) and your **app ID** (`appId`). Sections 3.1 to 3.4 show where each one is.

| Credential | Use it for | Lifetime |
|---|---|---|
| **API key** (recommended) | Anything configured or long-running: CI, scheduled runs, shared configs. Sent with your Mozark account email. | You choose the expiry date when you create it. |
| **Portal token** | Quick trials and basic tests while you learn the hub. Sent as `Authorization: Bearer <token>` or as the `mozark:secret` capability. | Temporary. Copy a fresh one when it expires. |

### 3.1 Sign in

1. Open https://testinfra.mozark.ai and sign in.
2. Check the header at the top right: it shows the organization, app and project you are working in (see the screenshot in 3.2). Every value below belongs to that selection. To switch, click your name at the top right and choose from the Organization, App and Project lists ([11](#11-your-workspace-and-devices)).

### 3.2 Your IDs

- **Organization ID, app ID and project ID:** in the Admin Portal (https://config.mozark.ai) open **Organizations**, **Apps** or **Projects** and copy the ID with the copy button in its row ([11.1](#111-organization--app--project)). If you cannot see these pages, ask your organization admin.

  <img src="docs/images/admin-projects-copy-id.png" alt="Admin Portal > Projects: the copy button left of the project name copies the project ID" width="800">

  *Admin Portal > Projects. The copy button left of the project name copies the project ID.*

- **Project ID, alternative:** go to **Appium Testing > Quick Start**. Step 1, **Hub Endpoint**, shows the project ID inside the hub URL.

<img src="docs/images/01-quick-start-hub-url-and-token.png" alt="The Quick Start page: the hub URL with your project ID, and the portal token" width="800">

*The Quick Start page shows the project ID inside the hub URL. Copy only the value after `projectId=`; your Appium client's URL is `https://appium-hub.mozark.ai/wd/hub`.*

> **Important:** copy only the ID. Do not paste the URL with `?projectId=` into your Appium client. See [5.4 The `?projectId` trap](#54-the-projectid-trap).

### 3.3 API key (recommended)

Use an API key for any configured or long-running setup: CI, scheduled runs, shared configs. You create it in the Admin Portal and choose its expiry date there. It is sent as the key plus the email of the user who created it.

1. In the Admin Portal go to **Integrations > API keys** and click **Generate API key**.
2. In the dialog, choose **Key Level: User**, enter an **API key name** and set the **Expiry date**. The dialog suggests a date one year ahead.
3. Copy the key when it is shown. Store it as a secret (your CI's secret store, or `.env`).
4. Create a new key before the old one expires. Revoke a key on the same page if it leaks.

The hub accepts **User-level** keys only, together with the email of the user who created the key. A key sent with any other email is refused with 401, and so is an Organization-level key. Full steps are in [13. Managing API keys](#13-managing-api-keys).

On **Appium Testing > Quick Start**, step 2, select **API Key** to see how the credential is sent.

<img src="docs/images/02-quick-start-api-key.png" alt="The API Key option on the Quick Start page" width="800">

*The Quick Start text "no session expiry" means the key does not end with your portal session. It still stops working on the expiry date you set; the key list shows it as **Valid until**.*

How the samples send it:

- **Session start:** `username` and `apiKey` inside `mozark:options` (the hub also accepts the headers `X-Username` and `X-Api-Key`; the capability form works in every Appium client). Do not send `mozark:secret` with it.
- **Device lists** (`/devices`, `/devices/free`): the headers `X-Username` and `X-Api-Key`.
- **App upload** (the Mozark file store, used only for app uploads): the portal token. The file store refuses the API key (HTTP 401), so `test_native_app.py` also needs `MOZARK_TOKEN` (a fresh one from Quick Start). See [5.5](#55-upload-your-app).

When both credentials are set, the samples use the API key.

### 3.4 Portal token (trials)

The portal token is temporary. Use it to try things and write basic tests.

1. Go to **Appium Testing > Quick Start**.
2. Step 2, **Authentication**, shows your token (see the screenshot in 3.2). Click the copy button.
3. Paste it into `.env` as `MOZARK_TOKEN` (see [Your values](#4-your-values)).

When a request returns **401**, the token has expired: copy a fresh one from the same page. For anything configured or automated, use an API key (3.3).

## 4. Your values

Copy `.env.example` to `.env` in the folder you will run (`python/` or `javascript/`). Fill in **one** credential block (API key or portal token) and the three IDs. The samples refuse a value that still starts with `<`, and name the variable.

| Name | Where to find it |
|---|---|
| `MOZARK_USERNAME` | API key option. The email of the user who created the key ([3.3](#33-api-key-recommended)) |
| `MOZARK_API_KEY` | API key option. Admin Portal > Integrations > API keys > Generate API key ([3.3](#33-api-key-recommended)) |
| `MOZARK_TOKEN` | Portal token option, for quick trials: Appium Testing > Quick Start > Authentication ([3.4](#34-portal-token-trials)). Also used for app uploads. |
| `MOZARK_ORG_ID` | Your organization ID (`orgId`): Admin Portal > Organizations > copy ([3.2](#32-your-ids)) |
| `MOZARK_PROJECT_ID` | Your project ID (`projectId`): Admin Portal > Projects > copy, or the hub URL on Appium Testing > Quick Start ([3.2](#32-your-ids)) |
| `MOZARK_APP_ID` | Your app ID (`appId`), required: Admin Portal > Apps > copy. This is the app (workspace) in the Mozark portal, not your Android package name or iOS bundle ID. |
| `MOZARK_HUB_URL` | Optional. Default `https://appium-hub.mozark.ai` |
| `MOZARK_FILES_URL` | Python only, optional. The Mozark file store, used only for app uploads. Default `https://api-testinfra.mozark.ai/files` |
| `MOZARK_APP_FILE` | Python only, `test_native_app.py`: the path to your `.apk` (Android) or `.ipa` (iOS) |
| `MOZARK_DEVICE_BRAND`, `MOZARK_DEVICE_MODEL_NAME`, `MOZARK_DEVICE_OS_VERSION`, `MOZARK_DEVICE_IDS` | Optional device choice ([6](#6-choosing-a-device)). Both samples read them. |
| `MOZARK_PIN_FREE_DEVICE` | JavaScript only, optional. 1 = list free devices and pin one ([6.2](#62-optional-list-free-devices-and-pin-one)) |

```sh
# fill in ONE of the two credential blocks
MOZARK_USERNAME=your-account-email
MOZARK_API_KEY=your-api-key
# or, for quick trials: MOZARK_TOKEN=your-token
MOZARK_ORG_ID=your-org-id
MOZARK_PROJECT_ID=your-project-id
MOZARK_APP_ID=your-app-id
```

### 4.1 Keep your credential safe

- Treat the API key and the portal token like passwords. Anyone who has one can use your organization's devices until it expires or is revoked.
- Keep it in `.env` only. `.env` is listed in `.gitignore`, so it stays out of source control.
- Never hardcode it in a script and never print it to a log. The samples read them from the environment and never print or log them.
- The credential is added to the capabilities last, at session start (`username` and `apiKey` in `mozark:options`, or `mozark:secret` for a token). If you log your capabilities, log them before that step.
- Appium clients can log the new-session request, which includes the credential, at DEBUG (Python) or info and debug (WebdriverIO). Keep those log levels off in CI and never publish those logs. You can instead send the API key as the headers `X-Username` and `X-Api-Key`, which the hub also reads on session start.
- Do not use the `?authToken=` URL form: the token would end up in server logs.
- If an API key leaks, revoke it in the Admin Portal and generate a new one. If a token leaks, tell Mozark support at once; it stops working when it expires.

## 5. Run a first test

### 5.1 Python

```sh
cd python
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env          # then fill in .env
python test_android_chrome.py
```

The run ends with `PASS` and the session ID. Then try `python test_ios_safari.py`, or the scripts and cookies example: `python examples/advanced_js_and_cookies.py`.

### 5.2 JavaScript (WebdriverIO)

```sh
cd javascript
npm install
cp .env.example .env          # then fill in .env
node test_android_chrome.js
```

### 5.3 Connecting your own Appium client

To connect a client you already use, these are the rules the samples follow:

- **Hub URL:** `https://appium-hub.mozark.ai/wd/hub`.
- **Project ID:** send it as a query parameter on the new-session request only: `POST https://appium-hub.mozark.ai/wd/hub/session?projectId=<your-project-id>`.
- **Credential:** an API key as `username` + `apiKey` in `mozark:options`, or a portal token as the `mozark:secret` capability.
- **Organization scope:** `orgId`, `projectId` and `appId` inside `mozark:options`. See [6.4 Organization scope](#64-organization-scope).

### 5.4 The `?projectId` trap

Do **not** add `?projectId=` to the hub URL you give your client. Selenium and Appium clients append `/session` to the end of the whole URL, so the hub receives `?projectId=<id>/session` and answers:

```
Invalid request! deviceId or secret is missing or is invalid!
```

Add the query parameter to the new-session request instead:

- **Python:** `mozark_client.py` wraps the connection (`_project_connection`) and adds `?projectId=` to `POST /session` only. Every later command is routed by its session ID and needs no query.
- **WebdriverIO:** pass `path: "/wd/hub"` and `queryParams: { projectId }`, as in `test_android_chrome.js`. The sample also sets `connectionRetryCount: 0`, because WebdriverIO otherwise repeats the new-session request by itself.

### 5.5 Upload your app

A native app test needs your app in your project's files first. Upload it once per build, in the portal or through the API. Either way you get a `fileId`, and a session installs the app with `appium:app = mzfile://<fileId>`.

- Every file belongs to the project selected in the header ([11.1](#111-organization--app--project)). Check it before you upload.
- A file name must be unique in the project. A second upload with the same name is refused, so give each build its own name (for example `myapp-1.4.2.apk`).
- An iOS `.ipa` is re-signed by Mozark after the upload, by itself. Use its `fileId` only once re-signing has finished ([5.5.2](#552-ios-re-signing-what-you-see)). An Android `.apk` needs no re-signing.

#### 5.5.1 Upload in the portal

1. Open https://testinfra.mozark.ai and check the organization, app and project in the header.
2. In the left menu, under **Test Infrastructure**, click **File Management**.

   <img src="docs/images/files-01-menu.png" alt="File Management in the left menu, under Test Infrastructure" width="360">

3. The page lists the project's files with the columns **Name**, **Path**, **Status**, **Size**, **Uploaded** and **Uploaded By**, and a row of actions for each file. Click **Upload File** (top right).

   <img src="docs/images/files-02-list.png" alt="The files list with its columns and the Upload File button" width="800">

4. Drop your `.apk` or `.ipa` on the dialog, or click **browse**. The dialog shows the file name and size. Click **Upload**.

   <img src="docs/images/files-03-upload-apk.png" alt="The Upload File dialog with an .apk selected" width="560">

   For an `.ipa`, the dialog adds a note: *IPA files are automatically re-signed after upload (1–3 min).*

   <img src="docs/images/files-04-upload-ipa.png" alt="The Upload File dialog with an .ipa selected, showing the re-sign note" width="560">

5. While the file is sent, the button reads **Uploading…** and **Cancel** is greyed out.

   <img src="docs/images/files-05a-uploading.png" alt="The dialog while the file uploads: Uploading…" width="560">

6. **For an `.apk`, that is all.** The dialog closes, a message says *"<file name>" uploaded successfully.*, and the file appears at the top of the list as **Uploaded**.

   <img src="docs/images/files-06a-toast.png" alt="The confirmation after an .apk upload" width="560">

7. **For an `.ipa`,** the dialog stays open and re-signs the app; see the next section.

Files uploaded in the portal go to the path `misc`.

#### 5.5.2 iOS re-signing: what you see

After an `.ipa` upload, the dialog changes to **Re-signing IPA…**: *<file name> has been uploaded. Re-signing typically takes 1–3 minutes.*

<img src="docs/images/files-05b-resigning-dialog.png" alt="The dialog while the .ipa is re-signed" width="560">

You can wait, or click **Close and monitor in file list**. When the re-sign is done, the dialog closes, a message says *"<file name>" re-signed and ready.*, and the row reads **Uploaded** (green):

<img src="docs/images/files-06-uploaded.png" alt="After re-signing: the message and the file listed as Uploaded" width="800">

While an `.ipa` is being re-signed, its **Status** reads **Resigning…** (orange) and its **Re-sign IPA** button is greyed out:

<img src="docs/images/files-05c-resigning-row.png" alt="An .ipa row while it is re-signed: Resigning…" width="800">

The status flow:

| Step | `.apk` | `.ipa` |
|---|---|---|
| Sending the file | Dialog button **Uploading…** | Dialog button **Uploading…** |
| Re-signing | (none) | Dialog **Re-signing IPA…**; row **Resigning…** (orange) |
| Ready | **Uploaded** (green) | **Uploaded** (green); details show `action: resigned` |

**How long it takes.** The portal says 1–3 minutes for re-signing. For a small app (a 109 KB `.apk`, a 141 KB `.ipa`), typical times are:

- `.apk`: **Uploading…** for about 2 s, then **Uploaded**.
- `.ipa` in the portal: **Uploading…** for about 3 s, then **Re-signing IPA…** for about 13 s; ready about 17 s after clicking **Upload**.
- `.ipa` re-signed again with **Re-sign IPA**: **Resigning…** for about 12 s.
- `.ipa` through the API: `meta.action` read `resigned` about 5 s after the upload.

A larger app takes longer. Plan for the portal's 1–3 minutes, and wait for **Uploaded** (or `action: resigned`) before you start a session with the file.

If re-signing fails, the status reads **Resign Failed** (red); see [When it fails](#556-when-it-fails).

#### 5.5.3 Find your fileId

Click a file's name to open its details panel:

- the **fileId** is the grey line under the file name;
- **File Info**: size, MIME type, path, app ID, project ID and organization;
- **Timestamps** (uploaded, updated) and **Uploader**;
- **Metadata**: `uploadedBy`, `projectId` and, for an `.ipa`, `action`. It reads `resigned` once the app is ready.

<img src="docs/images/files-07-details.png" alt="The details panel of a re-signed .ipa: fileId under the name, Metadata action resigned" width="560">

Copy the fileId into your capabilities as `appium:app = mzfile://<fileId>`.

#### 5.5.4 Manage your files

Each row has these buttons (the labels below are the buttons' tooltips):

<img src="docs/images/files-08-row-actions.png" alt="The row actions: Re-sign IPA (iOS only), Download, Delete" width="800">

| Button | Shown on | What it does |
|---|---|---|
| **Re-sign IPA** (orange circular arrow) | `.ipa` rows only | Re-signs the app again. The row reads **Resigning…** until it is done. |
| **Download** (blue arrow) | every row | Downloads the file. |
| **Delete** (red bin) | every row | Deletes the file. |

The details panel ([5.5.3](#553-find-your-fileid)) offers the same **Download** and **Delete**, an **Edit** link for the Metadata, and a **Danger Zone** with **Permanently Delete** (*Permanently deletes the file and all associated data. This cannot be undone.*).

**Columns.** The column button left of **Upload File** opens **Toggle Columns**: tick or untick Name, Path, Status, Size, Uploaded and Uploaded By, or click **Show all**, then **Done**.

<img src="docs/images/files-09-columns.png" alt="Toggle Columns" width="360">

**Pages.** Below the list: the page number, a page-size choice (10, 20, 50 or 100 per page) and **Previous** / **Next**. The newest file is listed first. The page has no search box or filter.

<img src="docs/images/files-10-pagination.png" alt="The page number and the page-size choice" width="250">

#### 5.5.5 Upload through the API

`mozark_client.py` does this for you:

```python
client = MozarkClient()
file_id = client.upload_app("myapp-1.4.2.ipa")  # .apk or .ipa; for an .ipa it waits until re-signed
driver = client.start_session("ios", app_file_id=file_id)
```

Or run the sample: set `MOZARK_APP_FILE` (an `.apk` or `.ipa`) and `MOZARK_TOKEN` in `python/.env`, then `python test_native_app.py`. It picks Android or iOS from the file.

The calls, if you write your own client:

1. `POST https://api-testinfra.mozark.ai/files/` with `Authorization: Bearer <your-token>` and a multipart form: `projectId` = your project ID, then `file` = the app. The answer is HTTP 201 and carries the `fileId`. With curl:

   ```sh
   curl -sS -H "Authorization: Bearer <your-token>" \
     -F projectId=<your-project-id> \
     -F file=@myapp-1.4.2.apk \
     https://api-testinfra.mozark.ai/files/
   ```

   The answer is HTTP 201 with a JSON body that contains `"fileId": "<fileId>"`.
2. For an `.ipa`: `GET https://api-testinfra.mozark.ai/files/<fileId>` with the same header, every 10 s, until `meta.action` is `resigned`. While it runs, `meta.action` is `resign` (queued) or `resigning`. `upload_app` gives up after 10 minutes.

The file store takes the portal token only. It refuses the API key headers (`X-Username` / `X-Api-Key`) with HTTP 401.

#### 5.5.6 When it fails

| What you see | Meaning | What to do |
|---|---|---|
| HTTP 400 `File with same name and path already exists.` | A file with this name is already in the project. | Rename the file (one name per build) and upload again. |
| HTTP 401 `Authorization header is missing` | No token was sent; the API key alone is not accepted here. | Set `MOZARK_TOKEN`. |
| HTTP 401 on a token | The token has expired. | Copy a fresh one from Quick Start. |
| `meta.action` = `resign failed - <reason>`; **Resign Failed** in File Management | The `.ipa` could not be re-signed. `upload_app` raises a `RuntimeError` with the reason. | Send the `fileId` and the reason to support ([15](#15-support)). |
| Still `resign` or `resigning` after 10 minutes | Re-signing has not finished. `upload_app` raises a `TimeoutError`. | Check the file in File Management; if it does not change, contact support with the `fileId`. |

### 5.6 See your results

- **In the portal:** **Appium Testing > Sessions**. Video, screenshots and logs appear after the session ends.
- **Recording options.** The samples turn on these flags under `mozark:options.additionalCapabilities`:

  ```json
  "additionalCapabilities": {
    "recordDeviceScreen": true,
    "captureDeviceScreenShots": true,
    "captureDeviceLogs": true
  }
  ```


## 6. Choosing a device

API reference for every hub call: https://appium-hub.mozark.ai/docs. Public and private devices are explained in [11.2](#112-public-and-private-devices).

### 6.1 Default: let the hub pick

You do not need to list devices. Send the platform and your organization scope, and the hub starts the session on a free device from your organization's devices (public and private):

- `platformName`: `Android` or `iOS`.
- `mozark:options`: `orgId`, `projectId`, `appId`.
- Optional filters in `mozark:options.device`: `brand`, `modelName`, `modelNumber`, `osVersion`, `city`, `country`, `network`.
- The Appium capabilities `appium:platformVersion` and `appium:deviceName` also act as filters (OS version and model name).

```json
{
  "platformName": "Android",
  "mozark:options": {
    "orgId": "<your-org-id>",
    "projectId": "<your-project-id>",
    "appId": "<your-app-id>",
    "device": { "brand": "<brand>", "osVersion": "<os-version>" }
  }
}
```

Both samples do this. `MozarkClient.start_session("android", device_filters={"brand": "<brand>"})` sends the platform, the scope and the filters you give; both samples also read the filters from `MOZARK_DEVICE_BRAND`, `MOZARK_DEVICE_MODEL_NAME` and `MOZARK_DEVICE_OS_VERSION`. When the device is busy or could not start Appium, the samples wait about 15 seconds and ask again (up to 3 attempts); the hub picks another free device. Other answers are request problems and stop at once (see [8. Errors](#8-errors-and-what-to-do)).

The portal shows the same devices (Appium Testing > Quick Start).

### 6.2 Optional: list free devices and pin one

```
POST https://appium-hub.mozark.ai/devices/free
X-Username: <your-account-email>
X-Api-Key: <your-api-key>      (or: Authorization: Bearer <your-token>)

{ "orgId": "<your-org-id>", "projectId": "<your-project-id>", "appId": "<your-app-id>", "platform": "android" }
```

The answer is `{ "count": N, "devices": [...] }`. Each row has `uuid`, `serial`, `brand`, `modelName`, `modelNumber`, `osVersion`, `platform`, `deviceParameters` (`city`, `country`, `network`, `deviceStatus`) and `pool` (`public` or `private`). A row whose `deviceStatus` is not `free` is not available: skip it. `POST /devices` takes the same body and lists every device of your organization with its status.

A device's ID is the `uuid` from the device list. Use it to pin a device (`appium:udid`) or to limit the pick (`mozark:options.device.deviceIds`). In Python:

```python
rows = client.free_devices("android", brand="<brand>")
driver = client.start_session(
    "android", pin_device_ids=[client.device_id(r) for r in rows]
)
```

`pin_device_ids` tries the devices in order, one per attempt. In the JavaScript sample set `MOZARK_PIN_FREE_DEVICE=1`.

### 6.3 Optional: restrict the pick to a set

To let the hub choose, but only among devices you name, send their device IDs in `mozark:options.device.deviceIds`:

```json
"device": { "deviceIds": ["<device-id-1>", "<device-id-2>"] }
```

Python: `start_session("android", device_ids=[...])`. Both samples: `MOZARK_DEVICE_IDS=<device-id-1>,<device-id-2>`.

### 6.4 Organization scope

The hub limits each request to your organization's devices. With an `orgId`, only your organization's devices are listed and booked. Each listed device has `pool: "public"` or `pool: "private"`.

- **Session start:** put `orgId`, `projectId` and `appId` in `mozark:options`. Also send `projectId` as the `?projectId=` query on the new-session request (never in the hub URL); the samples do both.
- **Device lists:** `POST https://appium-hub.mozark.ai/devices` and `POST https://appium-hub.mozark.ai/devices/free` take a JSON body:

  ```json
  { "orgId": "<your-org-id>", "projectId": "<your-project-id>", "appId": "<your-app-id>" }
  ```

- **`orgId` anywhere else** (in `firstMatch`, in the query string, or in nested options other than `mozark:options`) is rejected with a 400 that says where it was found.
- **Pinning a device outside your organization's devices:** `appium:udid` returns 403, "is not accessible in the given orgId/projectId".

Example capabilities for Chrome on Android (the hub picks the device). With a portal token instead of an API key, drop `username` and `apiKey` and add `"mozark:secret": "<your-token>"` at the top level:

```json
{
  "platformName": "Android",
  "browserName": "Chrome",
  "appium:automationName": "UiAutomator2",
  "appium:chromedriverAutodownload": true,
  "appium:newCommandTimeout": 600,
  "mozark:options": {
    "username": "<your-account-email>",
    "apiKey": "<your-api-key>",
    "orgId": "<your-org-id>",
    "projectId": "<your-project-id>",
    "appId": "<your-app-id>",
    "device": { "platform": "android" }
  }
}
```

The blocks below are what `MozarkClient.build_capabilities` sends (shown with the API key; with a portal token, swap `username` and `apiKey` for `"mozark:secret"` as above).

**iOS Safari** (`start_session("ios", browser="Safari")`):

```json
{
  "platformName": "iOS",
  "browserName": "Safari",
  "appium:automationName": "XCUITest",
  "appium:newCommandTimeout": 600,
  "mozark:options": {
    "username": "<your-account-email>",
    "apiKey": "<your-api-key>",
    "orgId": "<your-org-id>",
    "projectId": "<your-project-id>",
    "appId": "<your-app-id>",
    "device": { "platform": "ios" },
    "additionalCapabilities": {
      "recordDeviceScreen": true,
      "captureDeviceScreenShots": true,
      "captureDeviceLogs": true
    }
  }
}
```

**Native app, Android** (`start_session("android", app_file_id=<fileId>)`). For iOS (`start_session("ios", app_file_id=<fileId>)`) the only changes are `"platformName": "iOS"`, `"appium:automationName": "XCUITest"` and `"device": { "platform": "ios" }`:

```json
{
  "platformName": "Android",
  "appium:automationName": "UiAutomator2",
  "appium:app": "mzfile://<fileId>",
  "appium:newCommandTimeout": 600,
  "mozark:options": {
    "username": "<your-account-email>",
    "apiKey": "<your-api-key>",
    "orgId": "<your-org-id>",
    "projectId": "<your-project-id>",
    "appId": "<your-app-id>",
    "device": { "platform": "android" },
    "additionalCapabilities": {
      "recordDeviceScreen": true,
      "captureDeviceScreenShots": true,
      "captureDeviceLogs": true
    }
  }
}
```

## 7. Session limits

### 7.1 Idle limit

- A session that receives no WebDriver command for **15 minutes** is ended. This is the default.
- Set your own limit with `appium:newCommandTimeout`, in seconds. The maximum is **30 minutes** (`1800`); a higher value is capped at 1800.
- The samples set `appium:newCommandTimeout: 600` (10 minutes).
- The session ends shortly after the limit passes, whether or not the test is still running. If your test waits for a long time (for example, while a large script runs), send a WebDriver command more often than your limit.

### 7.2 After a session

Always call `quit()` in a `finally` block, so the device is released even when the test fails. Right after `quit()` a device can briefly be unavailable before it is free again. Wait a moment, or start the next run on another device.

## 8. Errors and what to do

The hub's answer to a session start has an HTTP status and a message. Appium clients show the message, so match on the message text. The samples ask again only for the answers marked **Retry**; every other answer is a request problem, and asking again with the same request cannot help.

| Status | Message contains | Meaning | What to do |
|---|---|---|---|
| **400** | `Invalid ... scope: ...` | `orgId` or `projectId` is missing, blank or not valid, or `orgId` is somewhere other than `mozark:options` (or the `/devices` request body). | Fix the request. Do not retry. |
| **400** | `Invalid request! deviceId or secret is missing or is invalid!` | The credential is missing, or `?projectId=` is in the hub URL. | See [5.4 The `?projectId` trap](#54-the-projectid-trap). Do not retry. |
| **401** | Python (Appium-Python-Client) shows `Authorization Required`; WebdriverIO shows `Unauthorised!` | **Portal token:** expired or malformed. **API key:** wrong, revoked or expired. | Token: copy a fresh one from Appium Testing > Quick Start > Authentication. API key: check it in the Admin Portal (Integrations > API keys); create a new one if it expired or was revoked. |
| **403** | `... is not accessible in the given orgId/projectId.` | The device pinned by `appium:udid` is not one of your organization's devices. | Pin a device from `POST /devices/free`, or let the hub pick. Do not retry. |
| **423** | `... is not available (status: busy)`, or `Failed to acquire a free device with the given device filters` | The device is busy, or no free device matches your filters right now. | **Retry.** The hub picks another free device. Wait about 15 seconds between tries. The samples try up to 3 times. |
| **500** | `unknown error` | The chosen device could not start an Appium session. | **Retry.** The hub picks another device. The samples do this (up to 3 attempts). |

## 9. Troubleshooting

| Symptom | Cause and fix |
|---|---|
| `Invalid request! deviceId or secret is missing or is invalid!` | `?projectId=` is in the hub URL given to the client. See [5.4 The `?projectId` trap](#54-the-projectid-trap). |
| "No free device" | Every matching device in your organization is busy. Wait and retry, or loosen the filters. |
| A device is still busy right after a test | A device can stay busy for a short time after `quit()`. Start the next run on another device, or wait a moment. |
| HTTP 500 `unknown error` on session start, on every device tried | Send the session times and the filters you used to Mozark support. |
| A "no device" error with a brand or model that exists | Filters must match exactly. Call `POST /devices/free` and copy the `brand` and `modelName` values from a row. |
| `The protocol mzfile: is not supported` | Your Appium client is too old. Use the versions pinned in `python/requirements.txt` or `javascript/package.json`. |
| `No Chromedriver found` | Set `appium:chromedriverAutodownload: true`, as the samples do. |
| An iOS Safari session fails to start on one iPhone ("none of them had pages", or "the device returned unexpected data while connecting") | That iPhone cannot start Safari right now. The samples ask the hub for another device automatically. To avoid it, run Safari tests on iOS 18 or later (filter with `mozark:options.device.osVersion`, or pin a device), and tell Mozark support which device it was. |
| `quit()` raises an error | The session may already have ended on the server. The device is still released. Log the error and carry on with your teardown. |
| The session ends without an error from your test | The idle limit was reached: no WebDriver command for 15 minutes (default) or for your `appium:newCommandTimeout` (maximum 30 minutes). See [7. Session limits](#7-session-limits). |

## 10. Common questions

**Do I have to list devices first?**
No. Send the platform and your organization scope and the hub picks a free device ([6.1](#61-default-let-the-hub-pick)).

**How do I pick a model without knowing its ID?**
Use the filters in `mozark:options.device` (`brand`, `modelName`, `osVersion`, ...). To pin an exact device, call `POST /devices/free`, copy the row's `uuid` and send it as `appium:udid`.

**How do I run tests in parallel?**
Pin each worker to a different device: fetch the free devices before the run and give each worker one device ID (`uuid`) as `appium:udid`.

**Can I use one session for several test cases?**
Yes, as long as you have not called `quit()` and the session is not idle for longer than your idle limit ([7.1](#71-idle-limit)).

**Where do I find a finished session?**
In the portal under **Appium Testing > Sessions** ([5.6](#56-see-your-results)). The samples print the session ID at the end of each run.

## 11. Your workspace and devices

### 11.1 Organization › App › Project

- **Organization**: your company's space. Users and their roles belong to it (Admin Portal > **Users**).
- **App**: belongs to one organization. Admin Portal > **Apps** shows each app's organization and number of projects.
- **Project**: belongs to one app. Admin Portal > **Projects** shows each project's app and organization. Your Appium sessions run in a project: the hub URL on Appium Testing > Quick Start ends with `?projectId=`.
- **Pick where you work:** the header at the top right shows `Organization › App › Project`. To change it, click your name at the top right and choose from the **Organization**, **App** and **Project** lists.

<img src="docs/images/workspace-header-selector.png" alt="The header shows Organization › App › Project; the profile menu changes it" width="800">

**IDs the hub needs** (all three go in `mozark:options`). If you cannot see the Organizations, Apps or Projects pages, ask your organization admin.

| ID | Why | Where to copy it |
|---|---|---|
| `orgId` | Limits the request to the devices your credential may use in your organization. | Admin Portal > Organizations > **Copy org id** |
| `projectId` | Required with `orgId` at session start; device access is checked for that project, and the session belongs to it. | Admin Portal > Projects > **Copy project id**, or the Quick Start hub URL |
| `appId` | Names the app you are testing. Required. | Admin Portal > Apps > **Copy app id** |

### 11.2 Public and private devices

When a request names your `orgId`, the hub returns only devices you may use, each marked `pool: "public"` or `pool: "private"`.

- **Public:** devices in Mozark's global pool. The portal describes it as "Globally accessible — available to all users".
- **Private:** devices assigned to your organization, or to one of its projects.
- **Auto-select** picks a free device from both pools.
- **Private only:** there is no pool filter. Call `POST /devices/free`, keep the rows with `pool: "private"`, and send their device IDs (`uuid`) in `mozark:options.device.deviceIds` (see [Choosing a device](#6-choosing-a-device)).
- In the portal, Appium Testing > Quick Start > **Select Device** has **Public Devices** and **Private Devices** tabs; the private tab shows "No private devices available." when there are none.

## 12. Managing users

Users and API keys are managed in the **Admin Portal**: https://config.mozark.ai. The steps below are for an Org.Admin account.

### 12.1 Open the Users page

1. Sign in to https://config.mozark.ai.
2. In the left menu under **Administration**, click **Users**.

The table lists everyone in your organization, with their **Name**, **Email**, **Role** and **Invitation** status. Use the search box to find a user by name or email. **Filters** narrows the list by **Role Assignment** (Assigned, Not assigned) and **Project Scope** (Has project, Org-level only).

<img src="docs/images/users-list-actions.png" alt="The Users page with the actions menu open" width="800">

### 12.2 Roles

The portal offers six roles:

| Role | Level |
|---|---|
| `Org.Admin` | Organization |
| `Org.User` | Organization |
| `Org.Viewer` | Organization |
| `project.admin` | Project |
| `project.user` | Project |
| `project.viewer` | Project |

If you cannot see these pages or create API keys, ask your organization admin.

If you are not sure which role a colleague needs, ask Mozark support before you invite them.

### 12.3 Invite users

1. On the **Users** page, click **Invite user**.
2. In **Emails**, enter one or more email addresses. To invite several people at once, separate the addresses with commas.
3. Under **Role**, choose the role they will get. **Org.Viewer** is selected by default.
4. Click **Invite users**. Click **Cancel** to close the dialog without inviting anyone.

Everyone in one invitation gets the same role. To give people different roles, send one invitation per role.

<img src="docs/images/users-invite-dialog.png" alt="The Invite user dialog" width="513">

### 12.4 Change a user's role

1. On the **Users** page, find the user and click the **⋮** button in the **Actions** column.
2. Click **Manage role**.
3. Choose the new role and click **Save**.

You cannot change your own role: your own row has no actions button.

<img src="docs/images/users-manage-role.png" alt="The Manage role dialog" width="513">

### 12.5 Remove a user

1. On the **Users** page, click the **⋮** button in the user's row.
2. Click **Delete user**.

## 13. Managing API keys

An **API key** is the credential for CI, scheduled runs and anything long-running (see [Get your credentials](#3-get-your-credentials)). For quick trials you can use the temporary **portal token** from Appium Testing > Quick Start instead.

### 13.1 Open the API keys page

1. Sign in to https://config.mozark.ai.
2. In the left menu, click **Integrations**. The **API keys** tab opens.

The table lists your keys with their **Name**, **Level**, **Created** date, **Valid until** date and **Status**. A sixth column, **Key ID**, can be turned on from the columns button next to **Filters**. Search by key ID, name or status, or use **Filters** to show keys by **Status** (Active, Disabled) or by when they were created (Last 7 days, Last 30 days).

<img src="docs/images/api-keys-list.png" alt="The API Keys page" width="800">

### 13.2 Create a key

1. Click **Generate API key**.
2. Fill in the three required fields:
   - **Key Level**: choose **User**. The dialog then shows the email of the account the key belongs to: that email is the username you send with the key. The hub does not accept Organization-level keys.
   - **API key name**: a name that tells you where the key is used, for example `CI pipeline key`.
   - **Expiry date**: the last day the key is valid. It defaults to one year from today; click the date to choose another. Past dates cannot be chosen.
3. Click **Generate API key**.
4. Copy the key when the portal shows it and store it straight away in your CI's secret store or in `.env` (see [Your values](#4-your-values)).

<img src="docs/images/api-keys-generate-dialog-user.png" alt="The Generate API key dialog, User level" width="449">

### 13.3 View your keys

The **API keys** tab shows each key's name, level, dates and status. It does not show the key value itself, so keep your own copy in a secret store.

### 13.4 Rotate a key

The portal has no rotate button. To replace a key:

1. Generate a new key (see [Create a key](#132-create-a-key)).
2. Put the new key into your CI secret store or `.env`, and check that a run passes with it.
3. Revoke the old key (see below).

Do this before the old key's **Valid until** date, so your runs never stop.

### 13.5 Revoke a key

1. On the **API keys** tab, find the key.
2. Click **Revoke** in its row.

Revoke a key at once if it may have leaked, and generate a new one.

### 13.6 When a key expires

Each key is valid until the date in its **Valid until** column. After that, generate a new key. A request with a key that is wrong, revoked or expired returns **401** (see [Errors and what to do](#8-errors-and-what-to-do)).

### 13.7 Keep your key secret

- Treat an API key like a password. Anyone who has it can use your organization's devices until it expires or is revoked.
- Store it only in a secret store or in `.env`, never in source code, a shared document or a chat message.
- Never print it to a log, and never send it to Mozark support.
- Give each pipeline or tool its own key, with a name that says where it is used, so you can revoke one without stopping the others.

## 14. API reference

| Call | Purpose |
|---|---|
| `POST https://appium-hub.mozark.ai/wd/hub/session?projectId=<your-project-id>` | Start a session (W3C). |
| `POST https://appium-hub.mozark.ai/devices` | All of your organization's devices. JSON body with `orgId`, `projectId`, `appId`. |
| `POST https://appium-hub.mozark.ai/devices/free` | Your organization's free devices. Same body; add filters such as `platform` or `brand`. |
| https://appium-hub.mozark.ai/docs | The hub's own API reference (Swagger). |
| `POST https://api-testinfra.mozark.ai/files/` | Upload an app (`.apk` or `.ipa`). Multipart form with `projectId`, then `file` (the app). The response contains `fileId`. Use it as `appium:app = mzfile://<fileId>` ([5.5](#55-upload-your-app)). |
| `GET https://api-testinfra.mozark.ai/files/<fileId>` | One file's record: name, size, and `meta.action` (`resign`, `resigning`, `resigned` or `resign failed - <reason>`) for an `.ipa`. |

Credentials: the hub calls (`/devices`, `/devices/free`) take the headers `X-Username` + `X-Api-Key` or `Authorization: Bearer <your-token>`. The session start carries the credential in the capabilities (`mozark:options.username` + `apiKey`, or `mozark:secret`). The file store calls (`api-testinfra.mozark.ai/files`) take the portal token only, as `Authorization: Bearer <your-token>`; they refuse the API key headers with HTTP 401.

## 15. Support

Contact Mozark support at **sahil@mozark.ai**. To help us answer quickly, include:

- the session ID (printed by the samples at the end of each run),
- the time of the run and your time zone,
- the device model,
- the full error message.

Never include your portal token or API key.
