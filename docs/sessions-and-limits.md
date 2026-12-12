# Session limits

How long a session lives, what one command may do, how many sessions run at once, and what happens after `quit()`.

[← Back to README](../README.md)

## Idle limit

- A session that receives no WebDriver command for **15 minutes** is ended. This is the default.
- Set your own limit with `appium:newCommandTimeout`, in seconds. The maximum is **30 minutes** (`1800`); a higher value is capped at 1800.
- Send a plain number of seconds (`600` or `"600"`). A value below 1, or one that is not a plain decimal number (such as `"1e3"` or `"abc"`), gives the 15-minute default.
- The samples set `appium:newCommandTimeout: 600` (10 minutes).
- The session ends shortly after the limit passes, whether or not the test is still running. If your test waits for a long time (for example, while a large script runs), send a WebDriver command more often than your limit.

## Longest session

A session ends after **2 hours** at most, whatever it does. The time counts from the start of the setup, so an app install is part of it. Plan long suites as several sessions.

## Limits on a command

- **One command at a time.** Send the next command only after the answer to the last one arrives. A client that sends many at once is refused.
- **300 seconds per command.** A command that runs longer fails with a 500 (see [Errors](errors-and-troubleshooting.md#after-the-session-has-started)). This matters for long `execute_script` calls and for installing a large app.
- **About 1 MB per request.** A request body larger than 1,000,000 bytes is refused. This matters for commands that carry a file in the request, such as `pushFile`, and for a very large script. Upload an app through the file store instead of sending it in the request ([Apps and uploads](apps-and-uploads.md)).

## Parallel sessions

Your plan allows a number of sessions at the same time. A session start over that number is refused with a 409 `Failed to start session`; see [When the slots are full](errors-and-troubleshooting.md#when-the-slots-are-full). Choosing another device does not help: wait for a running session to end.

## What you cannot set

Mozark sets some capabilities itself and replaces what you send: the device identity, the device-side idle timeout, the ports Appium uses and the iOS WebDriverAgent address. See [Capabilities Mozark sets](capabilities.md#capabilities-mozark-sets).

## After a session

Always call `quit()` in a `finally` block, so the device is released even when the test fails.

After every session Mozark **resets the device** before it is free again:

- Apps installed during your session are removed.
- Browser data is cleared, and so are the files and folders your session created.
- On iOS the same applies to Safari and Files data, and the device returns to the home screen.

So your app and its data never reach the next session, and `noReset` or `fullReset` cannot keep them. The reset takes a short time: right after `quit()` the device can be unavailable before it is free again. Wait a moment, or start the next run on another device.

---

[← Back to README](../README.md)
