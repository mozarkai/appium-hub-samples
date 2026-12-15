# Device policies

What Mozark guards on the devices during a session, and what it resets after `quit()`.

[← Back to README](../README.md)

## Guarded screens

Some parts of a phone are **guarded**: when one opens, during a session or between sessions, Mozark closes it again within about a second. This applies to commands from your test as well: the command succeeds and the screen returns to where it was.

| Platform | Closed as soon as it opens |
|---|---|
| Android | The Settings app; the Phone app, its dial pad and Contacts; the notification shade; the power menu; the app-uninstall pop-up; the wallpaper and theme pickers; the home screen's own settings |
| iOS | The Settings app; Phone; Contacts; Files; Control Center; the delete-app pop-up |

- **Camera:** turned off on every phone, so photos and video from the device camera are unavailable to tests.
- **Wi-Fi stays on (Android).** Wi-Fi turned off by a test is turned back on.
- **TVs:** no guarded screens.
- **A test that needs one of these screens:** ask Mozark support.

## After a session

Always call `quit()` in a `finally` block, so the device is released even when the test fails.

Your app and its data are removed before the next session, and `noReset` or `fullReset` leave this revert in place. For sensitive data, also remove it in your test. Ask Mozark support for a device set up without this revert. The revert takes a short time: right after `quit()` the device shows `MARK_FREE` or `unavailable` while it is released and reset, then `free`. Wait a moment, or start the next run on another device.

By default, after every session (and whenever a device reconnects) Mozark **puts the device back the way it was before your session**. Only the items below are reverted; it is a targeted revert, distinct from a factory reset.

### Android

- **Apps you installed are uninstalled.**
- **Files and folders you created in shared storage are removed.** `Android/data` and `Android/obb` keep their content.
- **Every browser on the device is cleared,** whether your test used it or not.
- **Open apps are closed** and the recent apps list is cleared.
- **Notifications are dismissed.** Persistent notifications stay.
- **Airplane mode, Wi-Fi and Bluetooth** are switched back on or off as they were.
- **These settings are restored:** brightness and auto-brightness, auto-rotate, screen timeout, font size, touch vibration, automatic date and time, automatic time zone, and Do Not Disturb. Other settings keep the value your session left.

Removing your apps and files is strict: a device where it fails is taken out of service until Mozark brings it back, so it reaches the next customer only after a clean revert. The other steps are best effort.

### iOS

All steps are best effort:

- **Apps you installed are uninstalled.**
- **Open pop-ups are declined and open apps are closed.**
- **Safari** history, website data and open tabs are cleared.
- **Files:** "On My iPhone" and "Recently Deleted" are emptied (only on a device set to English).
- **The device returns to the home screen.**

### Kept between sessions (all phones)

- The data of apps that were already on the device before your session (on Android, browsers excepted).
- Accounts, saved passwords, the clipboard, keyboard settings, app permissions, location settings, saved Wi-Fi networks and Bluetooth pairings.
- On Android, changes to system apps.

### TVs

TVs keep their state between sessions.

---

[← Back to README](../README.md)
