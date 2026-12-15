# Session limits and device policies

How long a session lives, what one command may do, how many sessions run at once, what is blocked on the devices, and what happens after `quit()`.

[← Back to README](../README.md)

## Idle limit

- A session that receives no WebDriver command for **15 minutes** is ended. This is the default.
- Set your own limit with `appium:newCommandTimeout`, in seconds. The maximum is **30 minutes** (`1800`); a higher value is capped at 1800.
- Send a plain number of seconds (`600` or `"600"`). A value below 1, or one that is not a plain decimal number (such as `"1e3"` or `"abc"`), gives the 15-minute default.
- The samples set `appium:newCommandTimeout: 600` (10 minutes).
- The session ends within about a minute after the limit passes, whether or not the test is still running. If your test waits for a long time (for example, while a large script runs), send a WebDriver command more often than your limit.

## Longest session

A session ends after **2 hours** at most, whatever it does. The time counts from the start of the setup, so an app install is part of it. Plan long suites as several sessions.

## Limits on a command

- **One command at a time.** Commands for a device are queued and run one by one, so send the next only after the answer to the last one arrives. More than 16 running or waiting are refused.
- **300 seconds per command.** A command that runs longer fails with a 500 (see [Errors](errors-and-troubleshooting.md#after-the-session-has-started)). This matters for long `execute_script` calls and for installing a large app.
- **About 1 MB per request.** A request body larger than 1,000,000 bytes is refused. This matters for commands that carry a file in the request, such as `pushFile`, and for a very large script. Upload an app through the file store instead of sending it in the request ([App upload and file management](apps-and-file-management.md)).

## Parallel sessions

Your plan allows a number of sessions at the same time. A session start over that number is refused with a 409 `Failed to start session`; see [When the plan limit refuses a start](errors-and-troubleshooting.md#when-the-plan-limit-refuses-a-start). Choosing another device does not help: wait for a running session to end.

## What you cannot set

Mozark sets some capabilities itself and replaces what you send: the device identity, the device-side idle timeout, the ports Appium uses and the iOS WebDriverAgent address. See [Capabilities Mozark sets](appium-client-and-capabilities.md#capabilities-mozark-sets).

## What is blocked on the devices (guarded)

Some parts of a phone are **guarded**: when one opens, during a session or between sessions, Mozark closes it again within about a second. This applies to your test's commands too. Your command gets no error; the screen just goes back.

| Platform | Closed as soon as it opens |
|---|---|
| Android | The Settings app; the Phone app, its dial pad and Contacts; the notification shade; the power menu; the app-uninstall pop-up; the wallpaper and theme pickers; the home screen's own settings |
| iOS | The Settings app; Phone; Contacts; Files; Control Centre; the delete-app pop-up |

- **The camera is turned off** on every phone. Your test cannot take photos or video with the device camera.
- **Wi-Fi stays on (Android).** If your test turns Wi-Fi off, it is turned back on.
- **TVs are not guarded.**
- **Need one of these in your test?** Do not try to work around the guard: ask Mozark support.

## After a session

Always call `quit()` in a `finally` block, so the device is released even when the test fails.

By default, after every session (and whenever a device reconnects) Mozark **puts the device back the way it was before your session**. It is not a factory reset: only the items below are reverted.

### Android

- **Apps you installed are uninstalled.**
- **Files and folders you created in shared storage are removed.** `Android/data` and `Android/obb` are not touched.
- **Every browser on the device is cleared,** whether your test used it or not.
- **Open apps are closed** and the recent apps list is cleared.
- **Notifications are dismissed.** Notifications that cannot be dismissed stay.
- **Airplane mode, Wi-Fi and Bluetooth** are switched back on or off as they were.
- **These settings are restored:** brightness and auto-brightness, auto-rotate, screen timeout, font size, touch vibration, automatic date and time, automatic time zone, and Do Not Disturb. Other settings are not.

Removing your apps and files is strict: a device where it fails is taken out of service until Mozark brings it back, so the next customer never gets it. The other steps are best effort.

### iOS

All steps are best effort:

- **Apps you installed are uninstalled.**
- **Open pop-ups are declined and open apps are closed.**
- **Safari** history, website data and open tabs are cleared.
- **Files:** "On My iPhone" and "Recently Deleted" are emptied (only on a device set to English).
- **The device returns to the home screen.**

### Not reset, on any phone

- The data of apps that were already on the device before your session (on Android, browsers excepted).
- Accounts, saved passwords, the clipboard, keyboard settings, app permissions, location settings, saved Wi-Fi networks and Bluetooth pairings.
- On Android, changes to system apps.

### TVs

TVs are not reset after a session.

So your app and its data normally do not reach the next session, and `noReset` or `fullReset` cannot keep them. Do not rely on the reset for privacy of sensitive data: remove it in your test. A device can be set up without this reset. The reset takes a short time: right after `quit()` the device can be unavailable before it is free again. Wait a moment, or start the next run on another device.

---

[← Back to README](../README.md)
