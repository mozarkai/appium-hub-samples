# Session limits

How long a session lives, what one command may do, and how many sessions run at once.

[← Back to README](../README.md)

## Idle limit

A session that receives no WebDriver command for its idle limit is ended.

| | Value |
|---|---|
| Default | **15 minutes** (900 s) |
| Override | `appium:newCommandTimeout`, in seconds |
| Maximum | **30 minutes** (1800 s); a higher value is capped at 1800 |

- **Format:** a plain number of seconds (`600` or `"600"`). A value below 1, or one that is not a plain decimal number (such as `"1e3"` or `"abc"`), falls back to the 15-minute default.
- **The samples** set `appium:newCommandTimeout: 600` (10 minutes).
- **Timing:** the session ends within about a minute after the limit passes, whether or not the test is still running. A test that waits a long time (for example, while a large script runs) keeps the session alive by sending a WebDriver command more often than its limit.
- **On the device:** the platform sets the device-side Appium timeout itself, so the hub's idle limit above is the one that applies ([Platform-managed capabilities](appium-client-and-capabilities.md#platform-managed-capabilities)).

## Longest session

A session ends after **2 hours** at most, whatever it does. The time counts from the start of the setup, so an app install is part of it. Split long suites into several sessions.

## Limits on a command

- **One command at a time.** Commands for a device are queued and run one by one, so send the next only after the answer to the last one arrives. More than 16 running or waiting are refused.
- **300 seconds per command.** A command that runs longer fails with a 500 (see [Errors](errors-and-troubleshooting.md#after-the-session-has-started)). This matters for long `execute_script` calls and for installing a large app.
- **About 1 MB per request.** A request body larger than 1,000,000 bytes is refused. This matters for commands that carry a file in the request, such as `pushFile`, and for a very large script. Upload an app through the file store instead of sending it in the request ([App upload and file management](apps-and-file-management.md)).

## Parallel sessions

Each device runs one session at a time. How many sessions run in parallel depends on the device pool ([Public and private devices](workspace-and-devices.md#public-and-private-devices)):

| Pool | Parallel sessions |
|---|---|
| **Private** (dedicated to your organization) | One per private device, with no further limit. |
| **Public** (shared) | Up to the parallel slots of your plan. A start over that number answers 409 `Failed to start session` ([When the plan limit refuses a start](errors-and-troubleshooting.md#when-the-plan-limit-refuses-a-start)); it succeeds once one of your running sessions ends. |

**How many more sessions you can start now:** list the free devices (`POST /devices/free`) and count the rows where `deviceStatus` is `free`. Each free private device is one more session; free public devices count up to your plan's slots ([Device selection](device-selection.md#optional-list-free-devices-and-pin-one)).

---

[← Back to README](../README.md)
