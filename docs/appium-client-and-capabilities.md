# Appium client and capabilities

How to connect any Appium client to the hub, the capabilities the platform manages, and the exact JSON capabilities the samples send.

[← Back to README](../README.md)

## Connecting an Appium client

To connect a client you already use, these are the rules the samples follow:

- **Hub URL:** [https://appium-hub.mozark.ai/wd/hub](https://appium-hub.mozark.ai/wd/hub).
- **Project ID:** send it as a query parameter on the new-session request only: `POST https://appium-hub.mozark.ai/wd/hub/session?projectId=<your-project-id>`.
- **Credential:** an API key as `username` + `apiKey` in `mozark:options`, or a portal token as the `mozark:secret` capability.
- **Organization scope:** `orgId` and `projectId` (both required) and (optionally) `appId` inside `mozark:options`. See [Organization scope](#organization-scope).
- **Where `mozark:options` goes:** in your main capabilities (`alwaysMatch` for a W3C client). Options inside `firstMatch` are ignored.

## Hub URL format

Give your client the hub URL without a query string. Selenium and Appium clients append `/session` to the end of the whole URL, so a URL ending in `?projectId=<id>` reaches the hub as `?projectId=<id>/session`, which answers:

```
Invalid request! deviceId or secret is missing or is invalid!
```

Add the query parameter to the new-session request:

- **Python:** `mozark_client.py` wraps the connection (`_project_connection`) and adds `?projectId=` to `POST /session` only. Every later command is routed by its session ID and needs no query.
- **WebdriverIO:** pass `path: "/wd/hub"` and `queryParams: { projectId }`, as in `test_android_chrome.js`. The sample also sets `connectionRetryCount: 0`, because WebdriverIO otherwise repeats the new-session request by itself.

## Organization scope

Every session start and device list needs your `orgId`. The hub limits the request to your organization's devices: only they are listed and booked. Each listed device has `pool: "public"` or `pool: "private"`.

- **Session start:** put `orgId`, `projectId` and `appId` in `mozark:options`. `orgId` and `projectId` are required; `appId` is optional; a blank `appId` is refused. Also send `projectId` as the `?projectId=` query on the new-session request (on that request, outside the hub URL); the samples do both.
- **Device lists:** `POST https://appium-hub.mozark.ai/devices` and `POST https://appium-hub.mozark.ai/devices/free` take a JSON body:

  ```json
  { "orgId": "<your-org-id>", "projectId": "<your-project-id>", "appId": "<your-app-id>" }
  ```

- **`orgId` anywhere else** (in `firstMatch`, in the query string, or in nested options other than `mozark:options`) is rejected with a 400 that says where it was found.
- **A device ID outside your organization's devices** is skipped: the start answers 423 `Failed to acquire a free device with the given device filters`, the same as when the device is busy.

## Platform-managed capabilities

The platform sets some standard Appium capabilities for every session. A value you send for them is overridden, or capped at a maximum:

| Capability | What it represents | What the platform does |
|---|---|---|
| `appium:udid`, `appium:deviceName` | The device Appium drives | Set to the device the hub assigned. An `appium:deviceName` sent at session start also acts as a model-name filter when the hub picks the device, and is then set to the assigned device. Choose the device with `mozark:options.device` ([Device selection](device-selection.md)). |
| `appium:deviceHost`, `appium:deviceAddress`, TV `appium:udid` | The network address of a webOS or Tizen TV | Set to the assigned TV's address. |
| `appium:systemPort`, `appium:mjpegServerPort` (Android) | Ports Appium uses on the host to reach the device | Assigned per session. |
| `appium:webDriverAgentUrl` (iOS) | The address of WebDriverAgent, the iOS automation agent | Set to the WebDriverAgent that Mozark runs for the device. |
| `appium:newCommandTimeout` | How long a session may wait for the next command | Read by the hub as the session's idle limit: default 900 s, **maximum 1800 s**; a higher value is capped at 1800. The device-side Appium value is set by the platform. See [Idle limit](session-limits.md#idle-limit). |
| `webSocketUrl` | A WebDriver BiDi connection | Consumed by the platform and not passed to Appium. Sessions use classic WebDriver over HTTP; BiDi is not supported yet. |
| `platformName`, `appium:automationName` | The platform and Appium driver | Filled in from `mozark:options.device.platform` when missing ([Supported platforms](supported-platforms.md)). |

`appium:chromedriverAutodownload` defaults to `true`, and the value you send is used.

## Example capabilities

**Android Chrome** (the hub picks the device). With a portal token instead of an API key, drop `username` and `apiKey` and add `"mozark:secret": "<your-token>"` at the top level:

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

Every Mozark capability, including the outputs under `additionalCapabilities`, is described in [Mozark additional capabilities](mozark-capabilities.md).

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
