# Session options: recording, logs, live view, webcam and performance

What a session can record, stream and measure, how to turn each option on, and where the files are afterwards.

[← Back to README](../README.md)

## How to turn an option on

Every option is a boolean under `mozark:options.additionalCapabilities`. All are off by default and only `true` turns one on. A key the hub does not know is ignored.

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

In Python, `MozarkClient.start_session(..., session_options={"captureAppProfile": True})` adds options to the three the samples always send. `python/examples/session_options_and_assets.py` runs a session with performance capture and live view, then lists its files.

## Supported options

All of these work on Android and iOS phones.

| Option | What it does | Where you get it |
|---|---|---|
| `recordDeviceScreen` | Records the device screen for the whole session. | Video file, after the session |
| `captureDeviceScreenShots` | Takes a screenshot every 5 seconds. | Screenshots, after the session |
| `captureDeviceLogs` | Captures the device log (logcat on Android, the system log on iOS). | `.log` file, after the session |
| `streamDeviceLogs` | Streams the device log while the session runs. | Live, see [Live view](#live-view) |
| `streamDeviceVideo` | Streams the device screen while the session runs. | Live, see [Live view](#live-view) |
| `liveInteractions` | Lets a person tap, swipe and type on the device while the session runs. | Live, see [Live view](#live-view) |
| `captureAppProfile` | Samples device and app performance. | Raw sample files, after the session. See [Performance capture](#performance-capture) |
| `captureNetworkLogs` | Captures the device's HTTP traffic. | `.har` file, after the session. See [Network logs](#network-logs) |
| `recordWebcamVideo` | Records the webcam that points at the device. | Video file, after the session. See [Webcam options](#webcam-options) |
| `captureWebcamScreenShots` | Takes webcam pictures of the device at a fixed interval. | Screenshots, after the session. See [Webcam options](#webcam-options) |
| `enableWebcamScreenshotServer` | Lets your test ask for a webcam picture at any moment. | In the reply to your request. See [Webcam options](#webcam-options) |

The samples turn on `recordDeviceScreen`, `captureDeviceScreenShots` and `captureDeviceLogs`.

### Not supported

- `useBroadcast`: do not send it. It has no effect.
- `cleanSessionApps`: removed. The hub ignores it.

## Files arrive after the session

Nothing a session records is available while it runs. Recordings, screenshots, logs, performance samples and network logs are **uploaded after the session ends**, that is after `quit()` or after the idle limit ends it ([Session limits](sessions-and-limits.md)).

- **Allow some time.** A long recording takes longer to upload than a log file. A list made right after `quit()` can be empty or partial; ask again a little later.
- **In the portal:** **Appium Testing > Sessions**, then open the session.
- **Through the API:** list the files with the session ID. Save `driver.session_id` before `quit()`.

| Call | Returns |
|---|---|
| `GET https://appium-hub.mozark.ai/assets/<session-id>/outputs` | Logs, recordings, performance samples and network logs |
| `GET https://appium-hub.mozark.ai/assets/<session-id>/screenshots` | Screenshots |
| `GET https://appium-hub.mozark.ai/assets/<session-id>?type=output&fileName=<file-name>` | One file by its exact name |

Send the portal token as `Authorization: Bearer <your-token>`. The answer holds `data.files`, one entry per file with `fileName`, `url` (a download link) and `size`:

```python
import requests

session_id = driver.session_id   # save it before quit()
driver.quit()

answer = requests.get(
    f"https://appium-hub.mozark.ai/assets/{session_id}/outputs",
    headers={"Authorization": "Bearer <your-token>"},
    timeout=60,
)
for item in answer.json()["data"]["files"]:
    print(item["fileName"], item["size"])
```

In Python, `MozarkClient.list_assets(session_id)` makes this call and `MozarkClient.wait_for_assets(session_id)` repeats it until files are listed.

## Live view

`streamDeviceVideo`, `streamDeviceLogs` and `liveInteractions` have no file. You watch them in the browser while the session runs, on these pages of https://interact.mozark.ai:

| Page | Shows | Needs |
|---|---|---|
| `https://interact.mozark.ai/embed/live-video/<device-serial>?platform=<android-or-ios>` | The device screen, view only | `streamDeviceVideo` |
| `https://interact.mozark.ai/embed/live-device/<device-serial>?platform=<android-or-ios>&width=<screen-width>&height=<screen-height>` | The device screen, with taps, swipes and typing | `streamDeviceVideo` and `liveInteractions` |
| `https://interact.mozark.ai/embed/device-logs/<device-serial>?platform=<android-or-ios>` | The device log | `streamDeviceLogs` |

- **`<device-serial>`** is the `serial` of the device's row in the device list ([Choosing a device](choosing-a-device.md)).
- **`width` and `height`** are the device's screen size in pixels. Without them the page assumes 1080 x 2400.
- **Sign-in:** open the page in a browser where you are signed in to the portal. To show the page inside your own tool (an `<iframe>`), add `&idToken=<your-token>` to the address. A token in an address can end up in browser history and logs, so use a short-lived portal token and never an API key.
- The pages show nothing once the session has ended.

## Performance capture

`captureAppProfile: true` samples the device for the whole session and uploads the raw samples as text files after the session ends. The hub does not turn them into charts for an Appium session: you get the measurements as the device printed them and read or parse them yourself.

### Android

One file per measurement, sampled about every 2 seconds. Each sample starts with a time line (`--->> dateTime: YYYY-MM-DD HH:MM:SS`) followed by the device's output. The samples cover the **whole device**, every process; find your app by its package name.

| File name ends with | Source on the device | What each sample holds |
|---|---|---|
| `_cpu.txt` | `top` | Device CPU split (user, system, idle, I/O wait), device memory and swap totals, and one row per process with its CPU % and resident memory |
| `_memory.txt` | `dumpsys meminfo` | Memory by process (PSS and RSS) and device RAM used and free |
| `_battery.txt` | `dumpsys battery` | Level (%), temperature, voltage, charge counter and whether the device is on power |
| `_network.txt` | `dumpsys netstats` | Bytes received and sent, per app (by Android UID); the counters are cumulative |
| `_graphics_frames.txt` | `dumpsys gfxinfo` | Per process: total frames rendered, janky frames, frame-time percentiles (50th, 90th, 95th, 99th), missed VSync and slow UI thread counts |

Things to know when you read them:

- **Network and frame counters are running totals.** Subtract one sample from the next to get the traffic or frames in between.
- **Battery drain** is the change of the charge counter between samples. A device that is on power does not drain.
- **GPU numbers are not included.**

### iOS

| File name ends with | What it holds |
|---|---|
| `_pcap_capture.pcap` | A packet capture of the device's network traffic. Open it with Wireshark or any libpcap tool. |
| `_graphic_frames.txt` | Graphics samples from the device (frame rate and GPU counters), one per line. **Only on iOS versions below 17**; on iOS 17 and later this file is not produced. |

CPU, memory and battery samples are not captured on iOS.

## Network logs

`captureNetworkLogs: true` records the device's HTTP traffic as a `.har` file (HAR 1.2), uploaded after the session.

It works **only on devices that Mozark operations have set up for network capture**. On other devices it is not available. Ask Mozark support which of your devices are set up, or to set one up, before you rely on it.

## Webcam options

Some devices have a webcam pointed at their screen. `recordWebcamVideo`, `captureWebcamScreenShots` and `enableWebcamScreenshotServer` work **only on a device that has a webcam configured**:

- **You pin a device** (`appium:udid`) that has no webcam: the session start is refused with a 400 `invalid argument` that names the option.
- **The hub picks the device:** it only picks among devices that have a webcam, so you can get "no device" when none of them is free.
- Ask Mozark support which of your devices have a webcam.

With `enableWebcamScreenshotServer: true`, ask for a picture at any moment in the session:

```http
POST https://appium-hub.mozark.ai/wd/hub/session/<session-id>/mozark/webcam/screenshot
Content-Type: application/json

{ "scale": 0.5, "format": "JPEG", "quality": 80 }
```

The body is optional. The reply is `{"value": "<base64 image>"}`. If the webcam cannot start, the session start fails.

---

[← Back to README](../README.md)
