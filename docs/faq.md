# Common questions

Short answers to the questions new users ask most.

[← Back to README](../README.md)

**Do I have to list devices first?**
No. Send the platform and your organization scope and the hub picks a free device ([Default: let the hub pick](choosing-a-device.md#default-let-the-hub-pick)).

**How do I pick a model without knowing its ID?**
Use the filters in `mozark:options.device` (`brand`, `modelName`, `osVersion`, ...). To use an exact device, call `POST /devices/free`, copy its device ID and send it in `mozark:options.device.deviceIds` ([Choosing a device](choosing-a-device.md)).

**How do I run tests in parallel?**
Pin each worker to a different device: fetch the free devices before the run and give each worker one device ID in `mozark:options.device.deviceIds`.

**Can I use one session for several test cases?**
Yes, as long as you have not called `quit()` and the session is not idle for longer than your idle limit ([Idle limit](sessions-and-limits.md#idle-limit)).

**Can I measure performance?**
Yes. Send `captureAppProfile: true` and read the sample files after the session ([Performance capture](session-options.md#performance-capture)).

**Can I watch the device while my test runs?**
Yes, with `streamDeviceVideo` (and `liveInteractions` to touch it) and the live view and live interact pages ([Live view](session-options.md#live-view)).

**Why are my session's files not there yet?**
They are uploaded after the session ends. Ask again a little later ([Files arrive after the session](session-options.md#files-arrive-after-the-session)).

**Where do I find a finished session?**
In the portal under **Automation > Appium Testing > View Sessions** ([See your results](getting-started.md#see-your-results)). The samples print the session ID at the end of each run.

---

[← Back to README](../README.md)
