# FAQ

Short answers to the questions new users ask most.

[← Back to README](../README.md)

**Do I have to list devices first?**
No. Send the platform and your organization scope and the hub picks a free device ([Default: let the hub pick](device-selection.md#default-let-the-hub-pick)).

**How do I pick a model without knowing its ID?**
Use the filters in `mozark:options.device` (`brand`, `modelName`, `osVersion`, ...). To use an exact device, call `POST /devices/free`, copy its device ID and send it in `mozark:options.device.deviceIds` ([Device selection](device-selection.md)).

**How do I run tests in parallel?**
Pin each worker to a different device: fetch the free devices before the run and give each worker one device ID in `mozark:options.device.deviceIds`. Run no more workers than the parallel sessions your plan allows: a start over the limit is refused with a 409 `Failed to start session`, and another device does not help ([When the plan limit refuses a start](errors-and-troubleshooting.md#when-the-plan-limit-refuses-a-start)).

**Can I watch the device while my test runs?**
Live view and live interact on phones are in development. Contact Mozark support to try them ([Roadmap](roadmap.md#in-development-live-view-and-live-interact)).

**Can I use one session for several test cases?**
Yes, as long as you have not called `quit()` and the session is not idle for longer than your idle limit ([Idle limit](session-limits-and-device-policies.md#idle-limit)).

**Can I measure performance?**
On Android, yes. Send `captureAppProfile: true` and read the sample files after the session ([Performance capture](session-options.md#performance-capture)). On iOS it is in development ([Roadmap](roadmap.md#in-development-performance-capture-on-ios)).

**Why are my session's files not there yet?**
They are uploaded after the session ends. Ask again a little later; the Android performance files can take up to about 15 minutes ([Files arrive after the session](session-options.md#files-arrive-after-the-session)).

**Will the next session see my app or data?**
Normally not. By default the device is reset after every session: installed apps are uninstalled, and browser data and files are cleared (on iOS, Safari and Files data on a best-effort basis; a device can be set up without cleanup) ([After a session](session-limits-and-device-policies.md#after-a-session)).

**How long can a session run?**
Up to 2 hours, and it ends earlier when it is idle for longer than your idle limit ([Session limits and device policies](session-limits-and-device-policies.md)).

**Where do I find a finished session?**
In the portal under **Automation > Appium Testing > View Sessions** ([Results](getting-started.md#results)). The samples print the session ID at the end of each run.

---

[← Back to README](../README.md)
