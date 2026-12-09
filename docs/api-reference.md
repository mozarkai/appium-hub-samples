# API reference

Every hub and file-store call the samples use, and the credential each one takes.

[← Back to README](../README.md)

| Call | Purpose |
|---|---|
| `POST https://appium-hub.mozark.ai/wd/hub/session?projectId=<your-project-id>` | Start a session (W3C). |
| `POST https://appium-hub.mozark.ai/devices` | All of your organization's devices. JSON body with `orgId`, `projectId`, `appId`. |
| `POST https://appium-hub.mozark.ai/devices/free` | Your organization's free devices. Same body; add filters such as `platform` or `brand`. |
| `GET https://appium-hub.mozark.ai/assets/<session-id>/outputs` | A finished session's files: logs, recordings, performance samples, network logs ([Files arrive after the session](session-options.md#files-arrive-after-the-session)). |
| `GET https://appium-hub.mozark.ai/assets/<session-id>/screenshots` | A finished session's screenshots. |
| `POST https://appium-hub.mozark.ai/wd/hub/session/<session-id>/mozark/webcam/screenshot` | A webcam picture of the device, in a session started with `enableWebcamScreenshotServer` ([Webcam options](session-options.md#webcam-options)). |
| https://appium-hub.mozark.ai/docs | The hub's own API reference (Swagger). |
| `POST https://api-testinfra.mozark.ai/files/` | Upload an app (`.apk` or `.ipa`). Multipart form with `projectId`, then `file` (the app). The response contains `fileId`. Use it as `appium:app = mzfile://<fileId>` ([Upload your app](apps-and-uploads.md)). |
| `GET https://api-testinfra.mozark.ai/files/<fileId>` | One file's record: name, size, and `meta.action` (`resign`, `resigning`, `resigned` or `resign failed - <reason>`) for an `.ipa`. |

Credentials: the hub calls (`/devices`, `/devices/free`) take the headers `X-Username` + `X-Api-Key` or `Authorization: Bearer <your-token>`. The session start carries the credential in the capabilities (`mozark:options.username` + `apiKey`, or `mozark:secret`). The `/assets` calls take the portal token as `Authorization: Bearer <your-token>`. The file store calls (`api-testinfra.mozark.ai/files`) take the portal token only, as `Authorization: Bearer <your-token>`; they refuse the API key headers with HTTP 401.

---

[← Back to README](../README.md)
