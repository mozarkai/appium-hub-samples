# API reference

Every hub and file-store call the samples use, and the credential each one takes.

[← Back to README](../README.md)

| Call | Purpose |
|---|---|
| `POST https://appium-hub.mozark.ai/wd/hub/session?projectId=<your-project-id>` | Start a session (W3C). |
| `POST https://appium-hub.mozark.ai/devices` | All of your organization's devices, whatever their status. JSON body with `orgId`, `projectId`, `appId`; add filters such as `platform`, `brand` or `deviceStatus` (`"busy"` lists the busy devices). See [Device status](device-selection.md#device-status). |
| `POST https://appium-hub.mozark.ai/devices/free` | Your organization's free devices. Same body and filters. It can also hold rows with `deviceStatus` `unavailable`; keep the `free` ones. |
| `GET https://appium-hub.mozark.ai/assets/<session-id>/outputs` | A finished session's files: logs, recordings, performance samples, network logs ([Files arrive after the session](session-options.md#files-arrive-after-the-session)). |
| `GET https://appium-hub.mozark.ai/assets/<session-id>/screenshots` | A finished session's screenshots. |
| `POST https://appium-hub.mozark.ai/wd/hub/session/<session-id>/mozark/webcam/screenshot` | TVs only: a webcam picture of the TV, in a session started with `enableWebcamScreenshotServer` ([A webcam picture on request](session-options.md#a-webcam-picture-on-request-tvs)). |
| `POST https://api-testinfra.mozark.ai/files/` | Upload an app (`.apk` or `.ipa`). Multipart form with `projectId`, then `file` (the app). The response contains `fileId`. Use it as `appium:app = mzfile://<fileId>` ([Upload your app](apps-and-file-management.md)). |
| `GET https://api-testinfra.mozark.ai/files/<fileId>` | One file's record: name, size, and `meta.action` (`resign`, `resigning`, `resigned` or `resign failed - <reason>`) for an `.ipa`. |

Credentials: the hub calls (`/devices`, `/devices/free`, `/assets`) take the headers `X-Username` + `X-Api-Key` or `Authorization: Bearer <your-token>`. The session start carries the credential in the capabilities (`mozark:options.username` + `apiKey`, or `mozark:secret`). The file store calls (`api-testinfra.mozark.ai/files`) take the portal token as `Authorization: Bearer <your-token>`, or the same API key headers (`X-Username` + `X-Api-Key`). The samples send the token when one is set.

**Errors of the list and file calls** (`/devices`, `/devices/free`, `/assets`) come as JSON `{ "success": false, "error": ..., "message": ... }`: 401 `Unauthorized: No token provided` or `Unauthorized: Invalid token`; 403 `Invalid tenant name in token!`; 400 for a bad filter or scope; 503 with `Retry-After` when the access check is briefly unavailable. The session start and in-session answers are in [Errors and troubleshooting](errors-and-troubleshooting.md).

---

[← Back to README](../README.md)
