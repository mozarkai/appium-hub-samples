# Capabilities and your own Appium client

The rules for connecting any Appium client to the hub, and the exact JSON capabilities the samples send.

[← Back to README](../README.md)

## Connecting your own Appium client

To connect a client you already use, these are the rules the samples follow:

- **Hub URL:** [https://appium-hub.mozark.ai/wd/hub](https://appium-hub.mozark.ai/wd/hub).
- **Project ID:** send it as a query parameter on the new-session request only: `POST https://appium-hub.mozark.ai/wd/hub/session?projectId=<your-project-id>`.
- **Credential:** an API key as `username` + `apiKey` in `mozark:options`, or a portal token as the `mozark:secret` capability.
- **Organization scope:** `orgId`, `projectId` and `appId` inside `mozark:options`. See [Organization scope](#organization-scope).

## The `?projectId` trap

Do **not** add `?projectId=` to the hub URL you give your client. Selenium and Appium clients append `/session` to the end of the whole URL, so the hub receives `?projectId=<id>/session` and answers:

```
Invalid request! deviceId or secret is missing or is invalid!
```

Add the query parameter to the new-session request instead:

- **Python:** `mozark_client.py` wraps the connection (`_project_connection`) and adds `?projectId=` to `POST /session` only. Every later command is routed by its session ID and needs no query.
- **WebdriverIO:** pass `path: "/wd/hub"` and `queryParams: { projectId }`, as in `test_android_chrome.js`. The sample also sets `connectionRetryCount: 0`, because WebdriverIO otherwise repeats the new-session request by itself.

## Organization scope

When a request names your `orgId`, the hub limits it to your organization's devices: only they are listed and booked. Always send `orgId`. Each listed device has `pool: "public"` or `pool: "private"`.

- **Session start:** put `orgId`, `projectId` and `appId` in `mozark:options`. Also send `projectId` as the `?projectId=` query on the new-session request (never in the hub URL); the samples do both.
- **Device lists:** `POST https://appium-hub.mozark.ai/devices` and `POST https://appium-hub.mozark.ai/devices/free` take a JSON body:

  ```json
  { "orgId": "<your-org-id>", "projectId": "<your-project-id>", "appId": "<your-app-id>" }
  ```

- **`orgId` anywhere else** (in `firstMatch`, in the query string, or in nested options other than `mozark:options`) is rejected with a 400 that says where it was found.
- **A device ID outside your organization's devices** is never picked: the start answers 423 `Failed to acquire a free device with the given device filters`, the same as when the device is busy.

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

Every flag you can put under `additionalCapabilities` is listed in [Session options](session-options.md).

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

---

[← Back to README](../README.md)
