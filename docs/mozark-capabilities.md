# Mozark additional capabilities

Capabilities that standard Appium does not define and the Mozark Appium hub adds: sign-in, organization scope, device choice, and session outputs such as recordings, logs, webcam pictures and performance data.

[← Back to README](../README.md)

## How the hub handles them

- **Two capabilities carry them:** `mozark:options` (an object) and `mozark:secret` (a portal token).
- **Consumed by the platform.** The hub reads every `mozark:*` capability and does not pass it to Appium on the device. The new-session answer leaves them out, so the capabilities your client reads back hold no credential.
- **Placement:** in your main capabilities (`alwaysMatch` for a W3C client), as the samples do. The hub reads `mozark:options` from there only; a copy inside `firstMatch` is ignored.

## `mozark:options`

| Key | Required | What it does |
|---|---|---|
| `username` | with an API key | Your account email. Sent together with `apiKey`. See [Credentials](credentials.md#api-key-recommended). |
| `apiKey` | with an API key | The API key that signs the session in. |
| `orgId` | yes | Your organization. The hub lists and books only this organization's devices. See [Organization scope](appium-client-and-capabilities.md#organization-scope). |
| `projectId` | yes | Your project. Also sent as the `?projectId=` query on the new-session request ([Hub URL format](appium-client-and-capabilities.md#hub-url-format)). |
| `appId` | optional | Your app in the portal. A blank value is refused. |
| `device` | optional | Which device to use: `platform`, filters (`brand`, `modelName`, `modelNumber`, `osVersion`, `city`, `country`, `network`) and `deviceIds`. See [Device selection](device-selection.md). |
| `additionalCapabilities` | optional | Session outputs to turn on. See [Session outputs](#session-outputs). |

## `mozark:secret`

A portal token, as a top-level capability, in place of `username` and `apiKey`. Suited to quick trials; use an API key for automation. See [Credentials](credentials.md#portal-token-trials).

```json
"mozark:secret": "<your-token>"
```

## Session outputs

Each output is a boolean under `mozark:options.additionalCapabilities`. All are off by default; send `true` for the ones you want. Names are case-sensitive. The hub ignores a key it does not know, so check the spelling of each name.

```json
"mozark:options": {
  "orgId": "<your-org-id>",
  "projectId": "<your-project-id>",
  "appId": "<your-app-id>",
  "device": { "platform": "android" },
  "additionalCapabilities": {
    "recordDeviceScreen": true,
    "captureDeviceScreenShots": true,
    "captureDeviceLogs": true,
    "captureAppProfile": true
  }
}
```

The samples turn on `recordDeviceScreen`, `captureDeviceScreenShots` and `captureDeviceLogs`. In Python, `MozarkClient.start_session(..., session_options={"captureAppProfile": True})` adds more. In the JavaScript sample, set `MOZARK_SESSION_OPTIONS=captureAppProfile` (a comma-separated list) in `.env`. `python/examples/session_options_and_assets.py` runs a session with performance capture and lists its files.

Every output file is listed in the portal (**Automation > Appium Testing > View Sessions**, then the session) and through the API ([Session files](session-files.md#where-to-find-the-files)).

### Phones (Android and iOS)

| Capability | What it does | Output |
|---|---|---|
| `recordDeviceScreen` | Records the device screen for the whole session. | One video, `..._device_video.mp4`, uploaded when the session ends |
| `captureDeviceScreenShots` | Takes a screenshot every 5 seconds. | Screenshots named `.jpg`, uploaded one by one while the session runs (on Android, and on iOS below 17, the image inside is a PNG) |
| `captureDeviceLogs` | Captures the device log: `logcat` on Android, the system log on iOS. | One text file, `..._device_log.txt`, uploaded when the session ends |
| `captureAppProfile` | Samples CPU, memory, battery, network and frame rendering of the device. Android; iOS is in development ([Roadmap](roadmap.md#in-development-performance-capture-on-ios)). | Five raw sample files, uploaded within about 15 minutes of the session's end. Format: [Performance capture](session-files.md#performance-capture) |
| `captureNetworkLogs` | Records the device's HTTP traffic. Works on devices that Mozark operations set up for network capture; ask Mozark support which devices are set up, or to set one up. | One HAR 1.2 file, `..._network_log.har`, uploaded when the session ends. Tools: [Tools that read these files](session-files.md#tools-that-read-these-files) |
| `streamDeviceVideo` | Streams the device screen while the session runs. In development ([Roadmap](roadmap.md#in-development-live-view-and-live-interact)). | Live, in the browser |
| `streamDeviceLogs` | Streams the device log while the session runs. In development ([Roadmap](roadmap.md#in-development-live-view-and-live-interact)). | Live, in the browser |
| `liveInteractions` | Lets a person tap, swipe and type on the device while the session runs. In development ([Roadmap](roadmap.md#in-development-live-view-and-live-interact)). | Live, in the browser |

On a TV session the phone outputs are skipped and the session starts as usual. A TV is recorded through its webcam.

### Devices with a webcam (phones and TVs)

Some devices have a webcam pointed at their screen. Ask Mozark support which of your devices have one.

| Capability | What it does | Output |
|---|---|---|
| `recordWebcamVideo` | Records the webcam that points at the device. | One video, `..._webcam_video.mp4`, uploaded when the session ends |
| `captureWebcamScreenShots` | Takes a webcam picture of the device about every 5 seconds. | `..._webcam_ss.jpeg` pictures, listed with the screenshots |
| `enableWebcamScreenshotServer` | TVs. Lets your test ask for a webcam picture at any moment. | The picture in the reply to your request, also saved as `..._webcam_ss.jpeg`. See [Webcam picture on request](#webcam-picture-on-request-tvs) |

How the hub picks a device for a webcam capability:

- **The hub picks:** it chooses among devices that have a webcam. When no free device that matches your filters has one, the start answers 400 `No free device matching the given filters can serve <option>`, with how many devices were skipped and why.
- **One pinned device ID** (`deviceIds` with one ID) without a webcam: the same 400. A busy pinned device answers the 423 for a busy device; try again later.
- **The webcam must start** for the session to start; a webcam that fails to start fails the session start.

### Webcam picture on request (TVs)

Start the session with `enableWebcamScreenshotServer: true`, then ask for a picture at any moment in the session:

```
POST https://appium-hub.mozark.ai/wd/hub/session/<session-id>/mozark/webcam/screenshot
{ "scale": 0.5, "format": "JPEG", "quality": 80 }
```

- **The body is optional.** It takes the same scaling fields as the session's screenshot scaling. With no body, the picture is the webcam's JPEG as taken. The reply is `{"value": "<base64 image>"}`.
- **Answers:** a session started without the capability gets a 500 `unsupported operation`; invalid scaling fields give a 400 `invalid argument` (the picture is still taken and saved); a webcam that does not answer gives an `unknown error` after 10 seconds.
- **Every picture is saved** with the session's screenshots, as `..._webcam_ss.jpeg`.

### Retired capabilities

The hub ignores these keys; remove them from your capabilities:

- `useBroadcast`
- `cleanSessionApps`

---

[← Back to README](../README.md)
