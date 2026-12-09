# Errors and troubleshooting

What each session-start answer means, which ones to retry, and fixes for common symptoms.

[← Back to README](../README.md)

## Errors and what to do

The hub's answer to a session start has an HTTP status and a message. Appium clients show the message, so match on the message text. The samples ask again only for the answers marked **Retry**; every other answer is a request problem, and asking again with the same request cannot help.

| Status | Message contains | Meaning | What to do |
|---|---|---|---|
| **400** | `Invalid ... scope: ...` | `orgId` is blank or not valid, `projectId` is missing or blank, `appId` is blank, or `orgId` is somewhere other than `mozark:options` (or the `/devices` request body). | Fix the request. Do not retry. |
| **400** | `Invalid request! deviceId or secret is missing or is invalid!` | `?projectId=` is in the hub URL. | See [The `?projectId` trap](capabilities.md#the-projectid-trap). Do not retry. |
| **401** | Python (Appium-Python-Client) shows `Authorization Required`; WebdriverIO shows `Unauthorised!` | **Portal token:** expired or malformed. **API key:** wrong, revoked or expired. | Token: copy a fresh one from Appium Testing > Quick Start > Authentication. API key: check it in the Admin Portal (Integrations > API keys); create a new one if it expired or was revoked. |
| **423** | `... is not available (status: busy)`, or `Failed to acquire a free device with the given device filters` | The device is busy, or no free device matches your filters right now. A device ID that is not one of your organization's devices is never picked, so it gives the same answer: check the ID against `POST /devices/free`. | **Retry.** The hub picks another free device. Wait about 15 seconds between tries. The samples try up to 3 times. |
| **401** | `Invalid request! secret is missing or unauthorised.` | No credential was sent. | Send the API key or the token ([Credentials and IDs](credentials.md)). Do not retry. |
| **409** | `Failed to start session` | The Mozark host could not start the session on the chosen device (for example a webcam that did not start). | Start again; the hub picks another device. The samples do not retry this answer. |
| **500** | `unknown error` | The chosen device could not start an Appium session. | **Retry.** The hub picks another device. The samples do this (up to 3 attempts). |

## Troubleshooting

| Symptom | Cause and fix |
|---|---|
| `Invalid request! deviceId or secret is missing or is invalid!` | `?projectId=` is in the hub URL given to the client. See [The `?projectId` trap](capabilities.md#the-projectid-trap). |
| "No free device" | Every matching device in your organization is busy. Wait and retry, or loosen the filters. |
| A device is still busy right after a test | A device can stay busy for a short time after `quit()`. Start the next run on another device, or wait a moment. |
| HTTP 500 `unknown error` on session start, on every device tried | Send the session times and the filters you used to Mozark support. |
| A "no device" error with a brand or model that exists | Filters must match exactly. Call `POST /devices/free` and copy the `brand` and `modelName` values from a row. |
| `The protocol mzfile: is not supported` | Your Appium client is too old. Use the versions pinned in `python/requirements.txt` or `javascript/package.json`. |
| `No Chromedriver found` | Set `appium:chromedriverAutodownload: true`, as the samples do. |
| An iOS Safari session fails to start on one iPhone ("none of them had pages", or "the device returned unexpected data while connecting") | That iPhone cannot start Safari right now. The samples ask the hub for another device automatically. To avoid it, run Safari tests on iOS 18 or later (filter with `mozark:options.device.osVersion`, or pin a device), and tell Mozark support which device it was. |
| `quit()` raises an error | The session may already have ended on the server. The device is still released. Log the error and carry on with your teardown. |
| The session ends without an error from your test | The idle limit was reached: no WebDriver command for 15 minutes (default) or for your `appium:newCommandTimeout` (maximum 30 minutes). See [Session limits](sessions-and-limits.md). |

---

[← Back to README](../README.md)
