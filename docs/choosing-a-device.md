# Choosing a device

Let the hub pick a free device, pin one, or restrict the pick to a set.

[← Back to README](../README.md)

API reference for every hub call: https://appium-hub.mozark.ai/docs. Public and private devices are explained in [Public and private devices](workspace-and-devices.md#public-and-private-devices).

## Default: let the hub pick

You do not need to list devices. Send the platform and your organization scope, and the hub starts the session on a free device from your organization's devices (public and private):

- `platformName`: `Android` or `iOS`.
- `mozark:options`: `orgId`, `projectId`, `appId`.
- Optional filters in `mozark:options.device`: `brand`, `modelName`, `modelNumber`, `osVersion`, `city`, `country`, `network`.
- The Appium capabilities `appium:platformVersion` and `appium:deviceName` also act as filters (OS version and model name).

```json
{
  "platformName": "Android",
  "mozark:options": {
    "orgId": "<your-org-id>",
    "projectId": "<your-project-id>",
    "appId": "<your-app-id>",
    "device": { "brand": "<brand>", "osVersion": "<os-version>" }
  }
}
```

Both samples do this. `MozarkClient.start_session("android", device_filters={"brand": "<brand>"})` sends the platform, the scope and the filters you give; both samples also read the filters from `MOZARK_DEVICE_BRAND`, `MOZARK_DEVICE_MODEL_NAME` and `MOZARK_DEVICE_OS_VERSION`. When the device is busy or could not start Appium, the samples wait about 15 seconds and ask again (up to 3 attempts); the hub picks another free device. Other answers are request problems and stop at once (see [Errors](errors-and-troubleshooting.md#errors-and-what-to-do)).

The portal shows the same devices (Appium Testing > Quick Start).

## Optional: list free devices and pin one

```
POST https://appium-hub.mozark.ai/devices/free
X-Username: <your-account-email>
X-Api-Key: <your-api-key>      (or: Authorization: Bearer <your-token>)

{ "orgId": "<your-org-id>", "projectId": "<your-project-id>", "appId": "<your-app-id>", "platform": "android" }
```

The answer is `{ "count": N, "devices": [...] }`. Each row has `uuid` (the **device ID**), `brand`, `modelName`, `modelNumber`, `osVersion`, `platform`, `deviceParameters` (`city`, `country`, `network`, `deviceStatus`) and `pool` (`public` or `private`). A row whose `deviceStatus` is not `free` is not available: skip it. `POST /devices` takes the same body and lists every device of your organization with its status.

The **device ID** is the row's `uuid`. It is the only ID you need: send it in `mozark:options.device.deviceIds`. One ID in the list means exactly that device:

```json
"device": { "deviceIds": ["<device-id>"] }
```

In Python:

```python
rows = client.free_devices("android", brand="<brand>")
driver = client.start_session(
    "android", pin_device_ids=[client.device_id(r) for r in rows]
)
```

`pin_device_ids` tries the devices in order, one per attempt. In the JavaScript sample set `MOZARK_PIN_FREE_DEVICE=1`.

## Optional: restrict the pick to a set

To let the hub choose, but only among devices you name, send their device IDs in `mozark:options.device.deviceIds`:

```json
"device": { "deviceIds": ["<device-id-1>", "<device-id-2>"] }
```

Python: `start_session("android", device_ids=[...])`. Both samples: `MOZARK_DEVICE_IDS=<device-id-1>,<device-id-2>`.

---

[← Back to README](../README.md)
