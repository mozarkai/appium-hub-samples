# Session limits

How long an idle session lives and what happens after `quit()`.

[← Back to README](../README.md)

## Idle limit

- A session that receives no WebDriver command for **15 minutes** is ended. This is the default.
- Set your own limit with `appium:newCommandTimeout`, in seconds. The maximum is **30 minutes** (`1800`); a higher value is capped at 1800.
- The samples set `appium:newCommandTimeout: 600` (10 minutes).
- The session ends shortly after the limit passes, whether or not the test is still running. If your test waits for a long time (for example, while a large script runs), send a WebDriver command more often than your limit.

## After a session

Always call `quit()` in a `finally` block, so the device is released even when the test fails. Right after `quit()` a device can briefly be unavailable before it is free again. Wait a moment, or start the next run on another device.

---

[← Back to README](../README.md)
