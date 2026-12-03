# Common questions

Short answers to the questions new users ask most.

[← Back to README](../README.md)

**Do I have to list devices first?**
No. Send the platform and your organization scope and the hub picks a free device ([Default: let the hub pick](choosing-a-device.md#default-let-the-hub-pick)).

**How do I pick a model without knowing its ID?**
Use the filters in `mozark:options.device` (`brand`, `modelName`, `osVersion`, ...). To pin an exact device, call `POST /devices/free`, copy the row's `uuid` and send it as `appium:udid`.

**How do I run tests in parallel?**
Pin each worker to a different device: fetch the free devices before the run and give each worker one device ID (`uuid`) as `appium:udid`.

**Can I use one session for several test cases?**
Yes, as long as you have not called `quit()` and the session is not idle for longer than your idle limit ([Idle limit](sessions-and-limits.md#idle-limit)).

**Where do I find a finished session?**
In the portal under **Appium Testing > Sessions** ([See your results](getting-started.md#see-your-results)). The samples print the session ID at the end of each run.

---

[← Back to README](../README.md)
