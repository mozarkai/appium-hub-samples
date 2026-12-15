# Errors and troubleshooting

What each session-start answer means, which ones to retry, and fixes for common symptoms.

[← Back to README](../README.md)

## Errors and what to do

The hub's answer to a session start has an HTTP status and a message. Appium clients show the message, so match on the message text. The samples ask again only for the answers marked **Retry**; every other answer means the request needs a change before the next start.

| Status | Message contains | Meaning | What to do |
|---|---|---|---|
| **400** | `Invalid ... scope: ...` | `orgId` is blank or not valid for your credential, `projectId` is missing or blank, `appId` is present but blank, or `orgId` is somewhere other than `mozark:options` (or the `/devices` request body). | Fix the request. |
| **400** | `Invalid request! deviceId or secret is missing or is invalid!` | The hub URL has extra text after `/wd/hub`, such as a query string. | Use `https://appium-hub.mozark.ai/wd/hub` as it is ([Hub URL](appium-client-and-capabilities.md#hub-url)). |
| **400** | `Invalid request! authentication failed!` | The token is not a valid portal token. | Copy a fresh token from Appium Testing > Quick Start, or use an API key. |
| **400** | `Invalid device filter: <field> must be a string.` | A device filter (`brand`, `modelName`, `platformName`, `appium:platformVersion`, ...) holds a number or an object. | Send the filter as text. |
| **400** | `Unsupported platform name. Accepted names (any case): ...` | The platform is not one the hub runs. | Use Android, iOS, webOS or Tizen ([Platforms](device-selection.md#platforms)). |
| **400** | `No free device matching the given filters can serve <option>` | A webcam capability was asked for, but no free device that matches your request has a webcam. | See [Webcam capabilities](mozark-capabilities.md#devices-with-a-webcam-phones-and-tvs). |
| **401** | On a session start: Python (Appium-Python-Client) shows `Authorization Required`; WebdriverIO shows `Unauthorised!` | **Portal token:** expired or malformed. **API key:** wrong, revoked or expired. | Token: copy a fresh one from Appium Testing > Quick Start > Authentication. API key: check it in the Admin Portal (Integrations > API keys); create a new one if it expired or was revoked. |
| **401** | `Unauthorised!` on a command, not on a start | The session ID in the URL was not issued by this hub (a typo, or an ID from another hub). It is not a credential problem. | Check the session ID. Start a new session if you no longer have it. |
| **401** | `Invalid request! secret is missing or unauthorised.` | No credential was sent. | Send the API key or the token ([Credentials and IDs](credentials.md)). |
| **401** | `Unauthorized: ...` | The credential was not accepted for device access. | Check the credential and the `orgId` and `projectId` it belongs to. |
| **403** | `The credential has no device access in the given orgId/projectId.` | Your credential may not use devices in that organization and project. | Check `orgId` and `projectId`, or ask your organization admin for access. |
| **409** | `Failed to start session` | **The plan limit refused the start** (`details.response.statusCode` is 429): all parallel slots are in use, or no sessions or session time are left for the billing period. The reason is in the answer's `details`, see [When the plan limit refuses a start](#when-the-plan-limit-refuses-a-start). | Another device does not help. Wait for a slot, or ask your administrator. |
| **409** | `Failed to start session` | **The host could not start the session** on the chosen device (for example a webcam that did not start). Treat a 409 as this case when `details.response.statusCode` is anything other than 429 (see [When the plan limit refuses a start](#when-the-plan-limit-refuses-a-start)). | **Retry.** The hub picks another device. |
| **423** | `... is not available (status: busy)`, `Device ... is currently being acquired by another request`, or `Failed to acquire a free device with the given device filters` | The device is busy, or no free device matches your filters right now. A device ID outside your organization's devices is skipped by the hub, so it gives the same answer: check the ID against `POST /devices/free`. | **Retry.** The hub picks another free device. Wait about 15 seconds between tries. The samples try up to 3 times. |
| **500** | `unknown error` | The chosen device could not start an Appium session. | **Retry.** The hub picks another device. The samples do this (up to 3 attempts). |
| **503** | `... temporarily unavailable ...`, or `No free device matching the given filters is on a routable controller` | The hub could not check your access, or the Mozark machine the matching devices are attached to cannot be reached right now. Nothing was started. | **Retry** after the number of seconds in the `Retry-After` header (5 or 10). |

### When the plan limit refuses a start

Your plan limits how much you can use, and the limit can refuse a session start. The answer is HTTP 409 with the message `Failed to start session`. Most Appium clients show only that message. The reason is in the JSON body of the answer, under `details.response.body`: `message` says which limit was reached, and `quota` (when present) holds `currentUnits`, `effectiveLimit` and the period. Read the raw HTTP answer to see it. The samples stop and print that message as it is.

The limit can be:

- **All parallel slots are in use.** Your organization already runs as many sessions at the same time as its plan allows.
- **No sessions, or no session time, left for this billing period.**

In both cases:

- **Keep the device choice.** The limit counts sessions and time, so another device gives the same answer.
- **Slots:** end a session of your own (`quit()`), or wait for one to end, then start again. Run no more workers at once than your limit ([FAQ](faq.md)).
- **Sessions or time:** contact your administrator or Mozark support.
- **To see your limit,** read it from the refused start as above, or ask Mozark support.

If `details.response.statusCode` is not 429 but another 4xx (for example 403), the start was refused for access, not for the limit: check your credential, `orgId` and `projectId`, and fix the request before the next start.

### After the session has started

These answers come from commands sent to a running session, including `quit()`.

| Status | Message contains | Meaning | What to do |
|---|---|---|---|
| **404** | `invalid session id`: `no such session` or `the session is not running` | The session has ended: after `quit()`, after the idle limit, or after the 2-hour limit ([Session limits](session-limits.md)). | Start a new session. |
| **404** | `Session <id> was invalidated: ... Start a new session.` | The Mozark machine the device is attached to was lost. | Start a new session. |
| **404** | `... the hub is ending this session — start a new session` | The hub is ending the session. | Start a new session. |
| **404** | `... the hub's own stop flow is tearing this session down` | The session is already being stopped. | Start a new session. |
| **409** | `Session <id> is already being stopped by another request` (on `DELETE /session`, that is `quit()`) | Another request, often the idle limit ending the session, is already stopping the session. | Send the `DELETE` again. |
| **500** | `... the command may have executed` | The command ran longer than 300 seconds, or the connection broke on the way. | Check the state of the device before you send the command again. |
| **503** | `Retry-After` header set | The command was not delivered to the device. | Send it again after the seconds in `Retry-After`. |

## Troubleshooting

| Symptom | Cause and fix |
|---|---|
| `Invalid request! deviceId or secret is missing or is invalid!` | The hub URL given to the client has extra text after `/wd/hub`. Use `https://appium-hub.mozark.ai/wd/hub` as it is ([Hub URL](appium-client-and-capabilities.md#hub-url)). |
| "No free device" | Every matching device in your organization is busy. Wait and retry, or loosen the filters. |
| A device is still busy right after a test | Right after `quit()` the device shows `MARK_FREE` or `unavailable` while it is released and reset, then `free`; this takes a short time ([After a session](device-policies.md#after-a-session)). Start the next run on another device, or wait a moment. |
| HTTP 500 `unknown error` on session start, on every device tried | Send the session times and the filters you used to Mozark support. |
| A "no device" error with a brand or model that exists | Filters must match exactly. Call `POST /devices/free` and copy the `brand` and `modelName` values from a row. |
| `The protocol mzfile: is not supported` | Your Appium client version does not support the `mzfile:` protocol. Use the versions pinned in `python/requirements.txt` or `javascript/package.json`. |
| `No Chromedriver found` | Set `appium:chromedriverAutodownload: true`, as the samples do. |
| An iOS Safari session fails to start on one iPhone ("none of them had pages", or "the device returned unexpected data while connecting") | That iPhone fails to start Safari right now. The samples ask the hub for another device automatically. To avoid it, run Safari tests on iOS 18 or later (filter with `mozark:options.device.osVersion`, or pin a device), and tell Mozark support which device it was. |
| `quit()` raises an error | The session may already have ended on the server (a 404 `no such session`). The device is still released. Log the error and carry on with your teardown. If it answers 409 `... is already being stopped by another request`, send it again. |
| The session ends without an error from your test | The idle limit was reached (no WebDriver command for 15 minutes by default, or for your `appium:newCommandTimeout`, maximum 30 minutes), or the session ran for 2 hours. See [Session limits](session-limits.md). |

---

[← Back to README](../README.md)
