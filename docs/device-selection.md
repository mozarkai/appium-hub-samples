# Device selection

Let the hub pick a free device, pin one, or restrict the pick to a set.

[← Back to README](../README.md)

Every hub call is listed in the [API reference](api-reference.md). Public and private devices are explained in [Public and private devices](workspace-and-devices.md#public-and-private-devices).

## Default: let the hub pick

You do not need to list devices. Send the platform and your organization scope, and the hub starts the session on a free device from your organization's devices (public and private):

- `platformName`: `Android` or `iOS` for phones ([Platforms](#platforms) for the rest).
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

Both samples do this. `MozarkClient.start_session("android", device_filters={"brand": "<brand>"})` sends the platform, the scope and the filters you give; both samples also read the filters from `MOZARK_DEVICE_BRAND`, `MOZARK_DEVICE_MODEL_NAME` and `MOZARK_DEVICE_OS_VERSION`. When the device is busy, could not start Appium, or the service is briefly unavailable, the samples wait a few seconds and ask again (up to 3 attempts); the hub picks another free device. A full slot quota stops at once with a clear message, and other answers are request problems that stop at once too (see [Errors](errors-and-troubleshooting.md#errors-and-what-to-do)).

The portal shows the same devices (Appium Testing > Quick Start).

## Optional: list free devices and pin one

```
POST https://appium-hub.mozark.ai/devices/free
X-Username: <your-account-email>
X-Api-Key: <your-api-key>      (or: Authorization: Bearer <your-token>)

{ "orgId": "<your-org-id>", "projectId": "<your-project-id>", "appId": "<your-app-id>", "platform": "android" }
```

The answer is `{ "count": N, "devices": [...] }`. Each row has `uuid` (the **device ID**), `brand`, `modelName`, `modelNumber`, `osVersion`, `platform`, `deviceParameters` (`city`, `country`, `network`, `deviceStatus`) and `pool` (`public` or `private`). A row whose `deviceStatus` is not `free` is not available: skip it. The filters (`platform`, `brand`, `modelName`, `modelNumber`, `osVersion`, `city`, `country`, `network`, `deviceIds`) work on both list calls.

### Device status

`deviceParameters.deviceStatus` is one of:

| Status | Meaning |
|---|---|
| `free` | The device can take a session now. |
| `busy` | A session is running on it. |
| `unavailable` | The device cannot take a session: it is offline, Mozark cannot reach the host it is attached to, or it is being reset after a session ([After a session](session-limits-and-device-policies.md#after-a-session)). |
| `MARK_FREE` | A session has just ended and the device is being released. Treat it as not free yet; it turns `free` shortly after. |

- **`POST /devices`** lists every device of your organization, whatever its status. Add `"deviceStatus": "busy"` (or `"free"`, `"unavailable"`) to the body to list only those. A public device can be busy because of another organization, so the number of busy rows is not the number of sessions you run.
- **`POST /devices/free`** asks for `free`, but it can still hold rows with `"deviceStatus": "unavailable"`: a device that looks free but whose host Mozark cannot reach right now. A session cannot start on it, and the hub never picks it itself. Keep only the rows where `deviceStatus` is `free`; the Python sample does.
- Your parallel-session limit is a separate matter: see [When the plan limit refuses a start](errors-and-troubleshooting.md#when-the-plan-limit-refuses-a-start).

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

When the hub picks, it tries recently active free devices first and chooses at random within each group, so two runs do not always get the same device.

## Platforms

The hub runs sessions on four platforms. Ask for one with `mozark:options.device.platform` (upper or lower case):

| Platform | `device.platform` | `platformName` |
|---|---|---|
| Android | `android` | `Android` |
| iOS | `ios` | `iOS` |
| LG webOS | `webos` | `LGTV` |
| Samsung Tizen | `tizen` | `TizenTV` |

`platformName` is read first, then `appium:platformName`, then `device.platform`. Any other name is refused with a 400 that lists the accepted names. Mac, Windows and Linux machines are not available through the hub. TVs have their own rules, and a TV session must name its app: see [TVs](session-options.md#platforms-and-tvs).

Other filters are matched exactly, so copy `brand` and `modelName` from a row of the device list.

---

[← Back to README](../README.md)
