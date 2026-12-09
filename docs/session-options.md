# Session options: recording, logs, live view, webcam and performance

What a session can record, stream and measure, how to turn each option on, and where the files are afterwards.

[← Back to README](../README.md)

## How to turn an option on

Every option is a boolean under `mozark:options.additionalCapabilities`. All are off by default; send `true` to turn one on and leave the others out. A key the hub does not know is ignored.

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

### Android and iOS phones

| Option | What it does | What you get |
|---|---|---|
| `recordDeviceScreen` | Records the device screen for the whole session. | One video, `..._device_video.mp4` |
| `captureDeviceScreenShots` | Takes a screenshot every 5 seconds. | Screenshots named `.jpg` (on Android, and on iOS below 17, the image inside is a PNG) |
| `captureDeviceLogs` | Captures the device log: `logcat` on Android, the system log on iOS. | One text file, `..._device_log.txt` |
| `streamDeviceLogs` | Streams the device log while the session runs. | Live, see [Live view](#live-view) |
| `streamDeviceVideo` | Streams the device screen while the session runs. | Live, see [Live view](#live-view) |
| `liveInteractions` | Lets a person tap, swipe and type on the device while the session runs. | Live, see [Live view](#live-view) |
| `captureAppProfile` | Samples device performance. | Raw sample files, see [Performance capture](#performance-capture) |
| `captureNetworkLogs` | Captures the device's HTTP traffic. Only on devices set up for it. | One `..._network_log.har`, see [Network logs](#network-logs) |

The samples turn on `recordDeviceScreen`, `captureDeviceScreenShots` and `captureDeviceLogs`.

### Any device with a webcam

| Option | What it does | What you get |
|---|---|---|
| `recordWebcamVideo` | Records the webcam that points at the device. | One video, `..._webcam_video.mp4` |
| `captureWebcamScreenShots` | Takes webcam pictures of the device at a fixed interval. | `.jpeg` pictures |
| `enableWebcamScreenshotServer` | Lets your test ask for a webcam picture at any moment. | The picture, in the reply to your request |
| `streamWebcamVideo` | Streams the webcam while the session runs. **TVs only**; on a phone it is ignored. | Live |

See [Webcam options](#webcam-options).

### Not supported

- `useBroadcast`: do not send it. It has no effect.
- `cleanSessionApps`: removed. The hub ignores it.

## TVs

The hub also runs Appium sessions on LG webOS and Samsung Tizen TVs. Ask for one with the device platform:

| TV | `mozark:options.device.platform` | `platformName` | `appium:automationName` |
|---|---|---|---|
| LG webOS | `webos` | `LGTV` | `webOS` |
| Samsung Tizen | `tizen` | `TizenTV` | `TizenTV` |

- **Phone options do nothing on a TV.** Screen recording, screenshots, device logs, network logs, performance capture, device video and live interactions are skipped for a TV session. The session still starts.
- **A TV is seen through its webcam.** Use the webcam options above, on a TV that has a webcam.

## Files arrive after the session

Count on a session's files only **after the session has ended**, that is after `quit()` or after the idle limit ends it ([Session limits](sessions-and-limits.md)).

| File | Uploaded |
|---|---|
| Screenshots | One by one, while the session runs |
| Recording, device log, network log, iOS performance files | When the session ends |
| Android performance samples | By a background pass that runs every 15 minutes, after the session has ended |

- **Allow some time.** A long recording takes longer to upload than a log file, and the Android performance samples can arrive 15 minutes or more after the rest. A list made right after `quit()` can be empty or partial; ask again later.
- **In the portal:** **Automation > Appium Testing**, then **View Sessions**, then open the session.
- **Through the API:** list the files with the session ID. Save `driver.session_id` before `quit()`.

| Call | Returns |
|---|---|
| `GET https://appium-hub.mozark.ai/assets/<session-id>/outputs` | Logs, recordings, performance samples and network logs |
| `GET https://appium-hub.mozark.ai/assets/<session-id>/screenshots` | Screenshots |
| `GET https://appium-hub.mozark.ai/assets/<session-id>?type=output&fileName=<file-name>` | One file by its exact name |

Send the same credential as for the device list: the headers `X-Username` + `X-Api-Key`, or `Authorization: Bearer <your-token>`. The answer holds `data.files`, one entry per file with `fileName`, `url` (a download link) and `size`:

```python
import requests

session_id = driver.session_id   # save it before quit()
driver.quit()

answer = requests.get(
    f"https://appium-hub.mozark.ai/assets/{session_id}/outputs",
    headers={"X-Username": "<your-account-email>", "X-Api-Key": "<your-api-key>"},
    timeout=60,
)
for item in answer.json()["data"]["files"]:
    print(item["fileName"], item["size"])
```

In Python, `MozarkClient.list_assets(session_id)` makes this call and `MozarkClient.wait_for_assets(session_id)` repeats it until files are listed.

File names start with the ID of the device (or of the webcam) that produced the file, followed by a time. Times in file names are the local time of the Mozark host the device is attached to.

## Live view

`streamDeviceVideo`, `streamDeviceLogs` and `liveInteractions` have no file. You watch them in the browser while the session runs. There are two views of the screen, **live view** (watch only) and **live interact** (watch and touch), and one of the log:

| View | Address | Turn on |
|---|---|---|
| Live view | `https://interact.mozark.ai/embed/live-video/<device-id>` | `streamDeviceVideo` |
| Live interact | `https://interact.mozark.ai/embed/live-device/<device-id>?platform=<android-or-ios>&width=<screen-width>&height=<screen-height>` | `streamDeviceVideo` and `liveInteractions` |
| Live device log | `https://interact.mozark.ai/embed/device-logs/<device-id>?platform=<android-or-ios>` | `streamDeviceLogs` |

- **`<device-id>`** is the device ID from the device list ([Choosing a device](choosing-a-device.md)).
- **`platform`** is `android` when you leave it out.
- **`width` and `height`** are the device's screen size in pixels. Without them live interact assumes 1080 x 2400.
- **The pages only show.** They start nothing: the session must be running with the option turned on. Until the stream is there the page says it is connecting.

### Embedding a view in your own tool

Each address can be the `src` of an `<iframe>`:

```html
<iframe
  src="https://interact.mozark.ai/embed/live-video/<device-id>"
  width="360" height="800"></iframe>
```

- **Sign-in:** the page needs a Mozark sign-in of its own. A viewer who is not signed in is sent to the Mozark login page (`auth.mozark.ai`). Being signed in to the portal at testinfra.mozark.ai is not enough: the two do not share a sign-in.
- **Signing viewers in from your own tool** (so they never see the login page) needs a token made for these pages. Contact Mozark support to set this up.

## Performance capture

`captureAppProfile: true` samples the device for the whole session and uploads the **raw samples** after the session ends. Mozark does not turn them into charts for an Appium session: you get what the device printed and process it yourself.

### Android

Five text files, one per measurement, sampled every 2 to 4 seconds. Each sample is a blank line, a time line and then the device's output:

```
--->> dateTime: 2026-11-30 14:05:12
<the command's output>
```

The time is the local time of the Mozark host the device is attached to, to the second. The samples cover the **whole device**, every process; find your app by its package name.

| File name ends with | Command on the device | What each sample holds |
|---|---|---|
| `_cpu.txt` | `top -b -n 1` | Device CPU split (user, system, idle, I/O wait), device memory and swap totals, and one row per process with its CPU % and resident memory |
| `_memory.txt` | `dumpsys meminfo` | Memory by process (PSS and RSS) and device RAM used and free |
| `_battery.txt` | `dumpsys battery` | Level, temperature, voltage, charge counter and whether the device is on power |
| `_network.txt` | `dumpsys netstats detail` | Bytes received and sent per app (by Android UID) |
| `_graphics_frames.txt` | `dumpsys gfxinfo` | Per process: total frames rendered, janky frames, frame-time percentiles (50th, 90th, 95th, 99th), missed VSync and slow UI thread counts |

Things to know when you read them:

- **Network and frame counters are running totals.** Subtract one sample from the next to get the traffic or frames in between.
- **Battery drain** is the change of the charge counter between samples. A device that is on power does not drain.
- **Units are the device's own:** temperature in tenths of a degree Celsius, voltage in millivolts, charge counter in microampere-hours.

### iOS

| File name ends with | What it holds |
|---|---|
| `_pcap_capture.pcap` | A packet capture of the device's network traffic, in the classic libpcap format. It holds the first 10,000 packets of the session. |
| `_graphic_frames.txt` | Graphics samples from the device, one per line. **Only on iOS versions below 17**; on iOS 17 and later this file is not produced. |

CPU, memory and battery are not sampled on iOS.

### Tools that read these files

| File | Tool |
|---|---|
| Android samples | The format of each command is described in Android's [`dumpsys` reference](https://developer.android.com/tools/dumpsys) and [Inspect GPU rendering](https://developer.android.com/topic/performance/rendering/inspect-gpu-rendering). They are plain text: split on the `--->> dateTime:` lines and parse each block. |
| `.pcap` | [Wireshark](https://www.wireshark.org/) and its command line [`tshark`](https://www.wireshark.org/docs/man-pages/tshark.html); in Python, [Scapy](https://scapy.net/) or [pyshark](https://github.com/KimiNewt/pyshark). |
| `.har` | The [HAR 1.2 format](https://webperfwg.org/specs/HAR/Overview.html); the Network panel of [Chrome DevTools](https://developer.chrome.com/docs/devtools/network/reference) imports it; in Python, [haralyzer](https://github.com/haralyzer/haralyzer). |

These are independent projects, not part of Mozark.

## Network logs

`captureNetworkLogs: true` records the device's HTTP traffic as one HAR 1.2 file, `..._network_log.har`, uploaded when the session ends.

It works **only on devices that Mozark operations have set up for network capture** (the device's traffic has to pass through a capture proxy). Do not send it for other devices. Ask Mozark support which of your devices are set up, or to set one up, before you rely on it.

## Webcam options

Some devices have a webcam pointed at their screen. The webcam options work **only on a device that has a webcam configured**:

- **You name one device** that has no webcam: the session start is refused with a 400 `invalid argument` that names the option.
- **The hub picks the device:** it only picks among devices that have a webcam. When devices match your filters but none with a webcam is free, the start is refused with a 400 `No free device matching the given filters can serve <option>`; they may only be busy, so try again later.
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
