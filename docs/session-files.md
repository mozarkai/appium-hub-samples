# Session files

The files a session produces, when they arrive, where to find them, and the format of the performance samples. The capabilities that turn outputs on are in [Mozark additional capabilities](mozark-capabilities.md).

[← Back to README](../README.md)

## Where to find the files

A session's files are complete **after the session has ended**: after `quit()`, or after the idle limit ends it ([Session limits](session-limits.md#idle-limit)).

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

File names start with the ID of the device (or of the webcam) that produced the file, followed by a time. Times in file names are the local time of the Mozark machine the device is attached to. The one exception is the Appium server log, `<device ID>_<instance>_appium_output.log`, which has no time.

## Files saved in every session

Some files are saved and uploaded in every session, whichever capabilities you send:

- **Every screenshot you take through your Appium client** (`get_screenshot_as_png()` and the like): saved as `..._screenshot_<time>.png` and listed with the session's screenshots.
- **Every page source you read** (`page_source`): saved as `..._source_<time>.txt`.
- **Every log you read** (`get_log`): saved as `..._logs_<time>.logs`, or `..._se-logs_<time>.logs` when your client reads logs through `/se/log` (the Python client does).
- **The Appium server log of the session:** `..._appium_output.log`.

Each call adds a file, so a test that reads the page source or takes a screenshot in a loop adds one file per call.

## Performance capture

`captureAppProfile: true` samples the device for the whole session and uploads the **raw samples** after the session ends. The files hold what the device printed, ready for your own processing.

### Android

Five text files, one per measurement. A sample is taken about every 2 seconds plus the time the command takes, so the gap between samples varies: read the time line of each sample. Each sample is a blank line, a time line and then the device's output:

```
--->> dateTime: 2026-11-30 14:05:12
<the command's output>
```

The time is the local time of that machine, to the second. The samples cover the **whole device**, every process; find your app by its package name.

| File name ends with | Command on the device | What each sample holds |
|---|---|---|
| `_cpu.txt` | `top -b -n 1` | Device CPU split (user, system, idle, I/O wait), device memory and swap totals, and one row per process with its CPU % and resident memory |
| `_memory.txt` | `dumpsys meminfo` | Memory by process (PSS and RSS) and device RAM used and free |
| `_battery.txt` | `dumpsys battery` | Level, temperature, voltage, charge counter and whether the device is on power |
| `_network.txt` | `dumpsys netstats detail` | Bytes received and sent per app (by Android UID) |
| `_graphics_frames.txt` | `dumpsys gfxinfo` | Per process: total frames rendered, janky frames, frame-time percentiles (50th, 90th, 95th, 99th), missed VSync and slow UI thread counts |

You may also see `.csv` files with similar names (for example `_battery.csv`, `_network.csv`, `_graphics_frames.csv`, `_cpu_old.csv`). Which ones appear varies from session to session. The five `.txt` files above are the documented format.

Things to know when you read them:

- **Network and frame counters are running totals.** Subtract one sample from the next to get the traffic or frames in between.
- **Battery drain** is the change of the charge counter between samples. A device on power shows no drain.
- **Units are the device's own:** temperature in tenths of a degree Celsius, voltage in millivolts, charge counter in microampere-hours.
- **A file can end before the session does.** If one measurement fails once, that file stops there, and nothing reports it. The other files go on.
- **The frames file is a snapshot of 18 lines.** After each `Graphics info for pid` line the sample keeps 18 lines. Depending on the Android version this can include GPU percentile lines; the profile tables after them are left out.

### iOS

Performance capture on iOS is **in development** ([Roadmap](roadmap.md#in-development-performance-capture-on-ios)). This page documents the Android files.

### Tools that read these files

| File | Tool |
|---|---|
| Android samples | The format of each command is described in Android's [`dumpsys` reference](https://developer.android.com/tools/dumpsys) and [Inspect GPU rendering](https://developer.android.com/topic/performance/rendering/inspect-gpu-rendering). They are plain text: split on the `--->> dateTime:` lines and parse each block. |
| `.har` | The [HAR 1.2 format](https://webperfwg.org/specs/HAR/Overview.html); the Network panel of [Chrome DevTools](https://developer.chrome.com/docs/devtools/network/reference) imports it; in Python, [haralyzer](https://github.com/haralyzer/haralyzer). |

These are independent open-source projects.

### Appium performance commands

Appium has its own performance commands: on Android `mobile: getPerformanceData` and `mobile: getPerformanceDataTypes`, on iOS `mobile: startPerfRecord` and `mobile: stopPerfRecord`. The hub passes them to the device's Appium like any other command. Mozark has checked them on Android 13 and iOS 18.7; check them on your target devices. The [limits on a command](session-limits.md#limits-on-a-command) apply. For device measurements that Mozark supports, use [`captureAppProfile`](mozark-capabilities.md#phones-android-and-ios).

---

[← Back to README](../README.md)
