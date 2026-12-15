# Supported platforms

The device platforms the hub runs Appium sessions on, and the capabilities each one takes.

[← Back to README](../README.md)

## Platforms

| Platform | `mozark:options.device.platform` | `platformName` | `appium:automationName` |
|---|---|---|---|
| Android | `android` | `Android` | `UiAutomator2` |
| iOS | `ios` | `iOS` | `XCUITest` |
| LG webOS | `webos` | `LGTV` | `webOS` |
| Samsung Tizen | `tizen` | `TizenTV` | `TizenTV` |

- **How the hub reads the platform:** `platformName` first, then `appium:platformName`, then `device.platform` (upper or lower case). A name outside the table is refused with a 400 that lists the accepted names.
- **`platformName` and `appium:automationName` are optional:** the hub fills them in for the platform in `device.platform`. The samples send them anyway.
- **Choosing a device** within a platform: [Device selection](device-selection.md).

## Phones (Android and iOS)

- **Browsers:** Chrome on Android, Safari on iOS (`browserName`).
- **Native apps:** upload the app and send `appium:app` as `mzfile://<fileId>` ([App upload and file management](apps-and-file-management.md)).
- **Outputs:** every phone output in [Mozark additional capabilities](mozark-capabilities.md#phones-android-and-ios).

## TVs (webOS and Tizen)

| TV | App capability (required) |
|---|---|
| LG webOS | `appium:appId`: the ID of an app on the TV |
| Samsung Tizen | `appium:appPackage`: the ID of an app on the TV |

- **Name the app.** A TV session opens the app given in the app capability above.
- **Outputs come from the webcam.** Use the [webcam capabilities](mozark-capabilities.md#devices-with-a-webcam-phones-and-tvs) on a TV that has a webcam. Phone outputs (screen recording, screenshots, device logs, network logs, performance capture, live view) are skipped on a TV, and the session starts as usual.
- **Screenshots on Tizen come from the webcam.** Appium screenshots, element screenshots and page-to-PDF answer with an error on a Tizen TV, because a screenshot can freeze the TV's connection and end the session. Use `captureWebcamScreenShots`, or `enableWebcamScreenshotServer` for a picture at any moment ([Webcam picture on request](mozark-capabilities.md#webcam-picture-on-request-tvs)).
- **webOS** takes Appium screenshots. Page-to-PDF answers 404 `unknown command` on webOS.

---

[← Back to README](../README.md)
