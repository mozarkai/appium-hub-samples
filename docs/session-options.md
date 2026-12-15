# Session options: recording, logs, webcam and performance

What a session can record and measure, how to turn each option on, and where the files are afterwards.

[← Back to README](../README.md)

## How to turn an option on

Every option is a boolean under `mozark:options.additionalCapabilities`. All are off by default; send `true` to turn one on and leave the others out. Option names are case-sensitive, and any value that counts as true in JSON (such as `true`) turns the option on. A key the hub does not know is ignored, so a misspelt name turns nothing on and gives no error.

Put `mozark:options` in your main capabilities (`alwaysMatch` for a W3C client, as the samples do). Options written inside `firstMatch` are ignored.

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

In Python, `MozarkClient.start_session(..., session_options={"captureAppProfile": True})` adds options to the three the samples always send. In the JavaScript sample, set `MOZARK_SESSION_OPTIONS=captureAppProfile` (a comma-separated list) in `.env`. `python/examples/session_options_and_assets.py` runs a session with performance capture, then lists its files.

## Supported options

### Android and iOS phones

| Option | What it does | Output |
|---|---|---|
| `recordDeviceScreen` | Records the device screen for the whole session. | One video, `..._device_video.mp4` |
| `captureDeviceScreenShots` | Takes a screenshot every 5 seconds. | Screenshots named `.jpg` (on Android, and on iOS below 17, the image inside is a PNG) |
| `captureDeviceLogs` | Captures the device log: `logcat` on Android, the system log on iOS. | One text file, `..._device_log.txt` |
| `captureAppProfile` | Samples device performance. Android; iOS is **in development**, see [Roadmap](roadmap.md#in-development-performance-capture-on-ios) | Raw sample files, see [Performance capture](#performance-capture) |
| `captureNetworkLogs` | Captures the device's HTTP traffic. Only on devices set up for it. | One `..._network_log.har`, see [Network logs](#network-logs) |
| `streamDeviceVideo` | Streams the device screen while the session runs. **In development**, see [Roadmap](roadmap.md#in-development-live-view-and-live-interact) | Live, in the browser |
| `streamDeviceLogs` | Streams the device log while the session runs. **In development**, see [Roadmap](roadmap.md#in-development-live-view-and-live-interact) | Live, in the browser |
| `liveInteractions` | Lets a person tap, swipe and type on the device while the session runs. **In development**, see [Roadmap](roadmap.md#in-development-live-view-and-live-interact) | Live, in the browser |

The samples turn on `recordDeviceScreen`, `captureDeviceScreenShots` and `captureDeviceLogs`.

### Any device with a webcam

| Option | What it does | Output |
|---|---|---|
| `recordWebcamVideo` | Records the webcam that points at the device. | One video, `..._webcam_video.mp4` |
| `captureWebcamScreenShots` | Takes webcam pictures of the device at a fixed interval (about every 5 seconds). | `..._webcam_ss.jpeg` pictures, listed with the screenshots |
| `enableWebcamScreenshotServer` | TVs only. Lets your test ask for a webcam picture at any moment. | The picture, in the reply to your request, see [A webcam picture on request](#a-webcam-picture-on-request-tvs) |

See [Webcam options](#webcam-options).

### Not supported

- `useBroadcast`: do not send it. It has no effect.
- `cleanSessionApps`: removed. The hub ignores it.

## Automatic uploads

Besides the options above, some files are saved and uploaded **whatever options you send**. You cannot turn these off:

- **Every screenshot you take through your Appium client** (`get_screenshot_as_png()` and the like): saved as `..._screenshot_<time>.png` and listed with the session's screenshots.
- **Every page source you read** (`page_source`): saved as `..._source_<time>.txt`.
- **Every log you read** (`get_log`): saved as `..._logs_<time>.logs`, or `..._se-logs_<time>.logs` when your client reads logs through `/se/log` (the Python client does).
- **The Appium server log of the session:** `..._appium_output.log`.

Keep this in mind when your test reads a page source or takes a screenshot in a loop: each call adds a file to the session.

## Platforms and TVs

The hub runs Appium sessions on **Android, iOS, webOS (LG) and Tizen (Samsung)** devices. No other platform is available. The TVs are asked for with the device platform:

| TV | `mozark:options.device.platform` | `platformName` | `appium:automationName` | App (required) |
|---|---|---|---|---|
| LG webOS | `webos` | `LGTV` | `webOS` | `appium:appId`: the ID of an app on the TV |
| Samsung Tizen | `tizen` | `TizenTV` | `TizenTV` | `appium:appPackage`: the ID of an app on the TV |

- **Always name the app.** A TV session must say which app to open, with the app capability in the table above.
- **Phone options do nothing on a TV.** Screen recording, screenshots, device logs, network logs, performance capture and the live view options are skipped for a TV session. The session still starts.
- **A TV is seen through its webcam.** Use the webcam options above, on a TV that has a webcam.
- **Tizen refuses Appium screenshots by default.** `get_screenshot_as_png()`, element screenshots and page-to-PDF calls answer with an error on a Tizen TV, because a screenshot can freeze the TV's connection and end the session. Use `captureWebcamScreenShots`, or `enableWebcamScreenshotServer` to ask for a picture at any moment ([A webcam picture on request](#a-webcam-picture-on-request-tvs)). webOS TVs do not refuse screenshots; page-to-PDF is not available on webOS (404 `unknown command`).

## Files arrive after the session

Count on a session's files only **after the session has ended**, that is after `quit()` or after the idle limit ends it ([Session limits and device policies](session-limits-and-device-policies.md)).

| File | Uploaded |
|---|---|
| Screenshots | One by one, while the session runs |
| Recording, device log, network log | When the session ends |
| Android performance samples | By a background pass, within about 15 minutes of the session's end |

- **Allow some time.** A long recording takes longer to upload than a log file, and the Android performance samples can take up to about 15 minutes after the session ends. A list made right after `quit()` can be empty or partial; ask again later.
- **In the portal:** **Automation > Appium Testing**, then **View Sessions**, then open the session.
- **Through the API:** list the files with the session ID. Save `driver.session_id` before `quit()`.

| Call | Returns |
|---|---|
| `GET https://appium-hub.mozark.ai/assets/<session-id>/outputs` | Logs, recordings, performance samples and network logs |
| `GET https://appium-hub.mozark.ai/assets/<session-id>/screenshots` | Screenshots |
| `GET https://appium-hub.mozark.ai/assets/<session-id>?type=output&fileName=<file-name>` | One file by its exact name |

Send the same credential as for the device list: the headers `X-Username` + `X-Api-Key`, or `Authorization: Bearer <your-token>`. The answer holds `data.list`, the file names of the session as a list of text. Add `?fileName=<name>` (and `type=output` or `type=screenshots`) to get one file: its answer holds `data.list.url`, a download link. `type` must be one of those two: any other value still returns a link, but the download fails:

```python
import requests

session_id = driver.session_id   # save it before quit()
driver.quit()

answer = requests.get(
    f"https://appium-hub.mozark.ai/assets/{session_id}/outputs",
    headers={"X-Username": "<your-account-email>", "X-Api-Key": "<your-api-key>"},
    timeout=60,
)
for name in answer.json()["data"]["list"]:
    print(name)
```

In Python, `MozarkClient.list_assets(session_id)` makes this call (one dict with `fileName` per file) and `MozarkClient.wait_for_assets(session_id)` repeats it until files are listed, for up to 20 minutes. Pass `until_file_ending="_cpu.txt"` to wait for the Android performance files, which arrive last.

File names start with the ID of the device (or of the webcam) that produced the file, followed by a time. Times in file names are the local time of the Mozark host the device is attached to. The one exception is the Appium server log, `<device ID>_<instance>_appium_output.log`, which has no time.

## Performance capture

`captureAppProfile: true` samples the device for the whole session and uploads the **raw samples** after the session ends. Mozark does not turn them into charts for an Appium session: you get what the device printed and process it yourself.

### Android

Five text files, one per measurement. A sample is taken about every 2 seconds plus the time the command takes, so the gap between samples is not fixed: read the time line of each sample, not a fixed rate. Each sample is a blank line, a time line and then the device's output:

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

You may also see `.csv` files with similar names (for example `_battery.csv`, `_network.csv`, `_graphics_frames.csv`, `_cpu_old.csv`). Which ones appear varies from session to session. Read the five `.txt` files above; the `.csv` files are not described here.

Things to know when you read them:

- **Network and frame counters are running totals.** Subtract one sample from the next to get the traffic or frames in between.
- **Battery drain** is the change of the charge counter between samples. A device that is on power does not drain.
- **Units are the device's own:** temperature in tenths of a degree Celsius, voltage in millivolts, charge counter in microampere-hours.
- **A file can end before the session does.** If one measurement fails once, that file stops there, and nothing reports it. The other files go on.
- **The frames file is a snapshot of 18 lines.** After each `Graphics info for pid` line the sample keeps 18 lines. Depending on the Android version this can include GPU percentile lines; the profile tables that follow are not included.
- **There is no per-app or interval setting.** The samples cover the whole device at the rate above, and you cannot choose either.

### iOS

Performance capture on iOS is **in development** ([Roadmap](roadmap.md#in-development-performance-capture-on-ios)). Files an iOS session uploads today are not described here.

### Tools that read these files

| File | Tool |
|---|---|
| Android samples | The format of each command is described in Android's [`dumpsys` reference](https://developer.android.com/tools/dumpsys) and [Inspect GPU rendering](https://developer.android.com/topic/performance/rendering/inspect-gpu-rendering). They are plain text: split on the `--->> dateTime:` lines and parse each block. |
| `.har` | The [HAR 1.2 format](https://webperfwg.org/specs/HAR/Overview.html); the Network panel of [Chrome DevTools](https://developer.chrome.com/docs/devtools/network/reference) imports it; in Python, [haralyzer](https://github.com/haralyzer/haralyzer). |

These are independent projects, not part of Mozark.

## Network logs

`captureNetworkLogs: true` records the device's HTTP traffic as one HAR 1.2 file, `..._network_log.har`, uploaded when the session ends.

It works **only on devices that Mozark operations have set up for network capture** (the device's traffic has to pass through a capture proxy). Do not send it for other devices. Ask Mozark support which of your devices are set up, or to set one up, before you rely on it.

## Webcam options

Some devices have a webcam pointed at their screen. The webcam options work **only on a device that has a webcam configured**:

- **The hub picks the device:** it only picks among devices that have a webcam. When no free device that matches your filters has a webcam, the start is refused with a 400 `No free device matching the given filters can serve <option>`, followed by how many devices were skipped and why.
- **You send one device ID** (`deviceIds` with one ID) for a device that has no webcam: the same 400 answer. If that device is busy, the answer is the 423 for a busy device, whether or not it has a webcam; try again later.
- If the webcam cannot start, the session start fails.
- Ask Mozark support which of your devices have a webcam.

### A webcam picture on request (TVs)

On a TV, start the session with `enableWebcamScreenshotServer: true` (under `additionalCapabilities`), then ask for a picture at any moment in the session:

```
POST https://appium-hub.mozark.ai/wd/hub/session/<session-id>/mozark/webcam/screenshot
{ "scale": 0.5, "format": "JPEG", "quality": 80 }
```

- **The body is optional.** It takes the same scaling fields as the session's screenshot scaling. With no body the picture is the webcam's JPEG as taken. The reply is `{"value": "<base64 image>"}`.
- **A session that did not ask for it** gets a 500 `unsupported operation` error. Invalid scaling fields give a 400 `invalid argument`.
- **A webcam that does not answer** gives an `unknown error` after 10 seconds.
- **Every picture is also saved** with the session's screenshots, as `..._webcam_ss.jpeg`. A request refused for its scaling fields still takes and saves a picture.
- **TVs only.** Phone sessions do not support it.

## Appium's own performance commands

Appium has its own performance commands: on Android `mobile: getPerformanceData` and `mobile: getPerformanceDataTypes`, on iOS `mobile: startPerfRecord` and `mobile: stopPerfRecord`. The hub passes them to the device's Appium like any other command. We have run them on one Android 13 device and one iOS 18.7 device; other OS versions are not checked, so test them on your own device before you rely on them. The [limits on a command](session-limits-and-device-policies.md#limits-on-a-command) apply. For measurements that are known to work, use `captureAppProfile` above.

---

[← Back to README](../README.md)
