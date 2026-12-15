# Session limits

How long a session lives, what one command may do, how many sessions run at once, and what happens after `quit()`.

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
- **About 1 MB per request.** A request body larger than 1,000,000 bytes is refused. This matters for commands that carry a file in the request, such as `pushFile`, and for a very large script. Upload an app through the file store instead of sending it in the request ([Apps and uploads](apps-and-uploads.md)).

## Parallel sessions

Your plan allows a number of sessions at the same time. A session start over that number is refused with a 409 `Failed to start session`; see [When the plan limit refuses a start](errors-and-troubleshooting.md#when-the-plan-limit-refuses-a-start). Choosing another device does not help: wait for a running session to end.

## What you cannot set

Mozark sets some capabilities itself and replaces what you send: the device identity, the device-side idle timeout, the ports Appium uses and the iOS WebDriverAgent address. See [Capabilities Mozark sets](capabilities.md#capabilities-mozark-sets).

## After a session

Always call `quit()` in a `finally` block, so the device is released even when the test fails.

By default, after every session Mozark **resets the device** before it is free again:

- **Apps** installed during your session are uninstalled. This step is strict: a device that cannot be cleaned is held back until it can.
- **Android:** files and folders created in external storage are removed, settings and radios are restored, and browsers, recent apps and notifications are cleared. Only external storage is reverted, not other app data folders.
- **iOS:** Safari and Files data are cleared on a best-effort basis, and the device returns to the home screen.
- **Not guaranteed on every device:** a device can be set up without this cleanup.

So your app and its data normally do not reach the next session, and `noReset` or `fullReset` cannot keep them. Do not rely on the reset for privacy of sensitive data: remove it in your test. The reset takes a short time: right after `quit()` the device can be unavailable before it is free again. Wait a moment, or start the next run on another device.

---

[← Back to README](../README.md)
