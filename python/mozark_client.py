"""Helpers for the Mozark Appium hub: capabilities, session start, app upload, session files.

Every endpoint and capability used here is described in ../docs/ (start at ../README.md).
The credential (API key, or token) is read from the environment and is never printed or logged.
"""

import json
import logging
import os
import re
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import requests
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger("mozark")


def _project_connection(hub_url: str, project_id: str):
    """An Appium connection that adds `?projectId=` to the new-session request.

    The hub reads `projectId` from the query string of `POST /wd/hub/session`.
    Every other command is routed by its session id, so it needs no query.

    It also keeps the hub's refusal of that request (`last_refusal`: the HTTP status and
    the raw answer text). Appium clients raise only the message, but a few refusals are
    told apart by what the answer body holds, such as a plan limit that refuses the start (409).

    This relies on `AppiumConnection._request` of Appium-Python-Client, which is why
    the version is pinned in requirements.txt. Upgrade both together and re-run a sample.
    """
    from urllib.parse import quote

    from appium.webdriver.appium_connection import AppiumConnection

    class _ProjectConnection(AppiumConnection):
        last_refusal: Optional[Tuple[int, str]] = None

        def _request(self, method, url, body=None):
            is_new_session = method == "POST" and url.rstrip("/").endswith("/session")
            if is_new_session:
                url = f"{url}?projectId={quote(project_id)}"
                self.last_refusal = None
            result = super()._request(method, url, body=body)
            if is_new_session and isinstance(result, dict):
                status = result.get("status")
                if isinstance(status, int) and status >= 400:
                    self.last_refusal = (status, str(result.get("value")))
            return result

    return _ProjectConnection(hub_url, keep_alive=True)


class MozarkConfigError(RuntimeError):
    """A required environment variable is missing or still a placeholder."""


class NoFreeDeviceError(RuntimeError):
    """The hub lists no free device of the organization that matches the request."""


class SessionRequestRejectedError(RuntimeError):
    """The hub rejected the session request. Fix the request: asking again cannot help."""


class PlanLimitReachedError(RuntimeError):
    """The plan's limit refused the session start: all parallel slots in use, or no sessions
    or session time left for the billing period.

    Another device does not help and asking again at once does not either. The message is the
    refusal's own text.
    """


@dataclass(frozen=True)
class MozarkSettings:
    """Values read once from the environment."""

    token: Optional[str]
    username: Optional[str]
    api_key: Optional[str]
    org_id: str
    project_id: str
    app_id: str
    hub_url: str
    files_base_url: str
    device_filters: Dict[str, str]
    device_ids: List[str]

    @property
    def wd_hub_url(self) -> str:
        """W3C endpoint, without a query string. The hub is the Appium server.

        `projectId` goes on the new-session request only (see `_project_connection`):
        Selenium/Appium clients append `/session` after the whole URL, so a query here
        would arrive as `?projectId=<id>/session` and the hub rejects the request.
        """
        return f"{self.hub_url}/wd/hub"

    @property
    def files_url(self) -> str:
        """Mozark file store (the portal's File Management), used for app uploads. Ends with one slash."""
        return f"{self.files_base_url}/"

    @property
    def uses_api_key(self) -> bool:
        """True when MOZARK_USERNAME and MOZARK_API_KEY are both set; they win over the token."""
        return bool(self.username and self.api_key)

    @property
    def upload_uses_api_key(self) -> bool:
        """True when uploads send the API key pair: no token is set."""
        return not self.token and self.uses_api_key

    @property
    def auth_headers(self) -> Dict[str, str]:
        """Credential headers for the hub's /devices and /assets routes: the API key pair, else the token."""
        if self.uses_api_key:
            return {"X-Username": str(self.username), "X-Api-Key": str(self.api_key)}
        return {"Authorization": f"Bearer {self.token}"}

    @property
    def upload_headers(self) -> Dict[str, str]:
        """Credential headers for the file store: the Bearer token when one is set, else the API key pair.

        The file store accepts either. A token wins when both are set.
        """
        if self.token:
            return {"Authorization": f"Bearer {self.token}"}
        if self.uses_api_key:
            return {"X-Username": str(self.username), "X-Api-Key": str(self.api_key)}
        raise MozarkConfigError(
            "App upload needs a credential. Set MOZARK_USERNAME + MOZARK_API_KEY, or MOZARK_TOKEN "
            "(Appium Testing > Quick Start > Authentication)."
        )

    def __repr__(self) -> str:
        # Never show the token or the API key.
        return (
            f"MozarkSettings(org_id={self.org_id!r}, project_id={self.project_id!r}, "
            f"app_id={self.app_id!r}, hub_url={self.hub_url!r}, "
            f"credential={'api-key' if self.uses_api_key else 'token'}=<hidden>)"
        )


class MozarkClient:
    """Talks to the hub and the file store."""

    _REQUEST_TIMEOUT_SECONDS = 60
    _UPLOAD_TIMEOUT_SECONDS = 600
    # An uploaded .ipa is re-signed by Mozark before a device can install it.
    # We wait up to 10 min, polling every 10 s.
    _RESIGN_TIMEOUT_SECONDS = 600
    _RESIGN_POLL_SECONDS = 10
    _RESIGN_DONE = "resigned"
    _RESIGN_PENDING = ("resign", "resigning")
    _RESIGN_FAILED_PREFIX = "resign failed"
    _APP_CONTENT_TYPES = {
        ".apk": "application/vnd.android.package-archive",
        ".ipa": "application/octet-stream",
    }
    # Idle limit: a session with no WebDriver command for this long is ended.
    # The default is 15 min and the maximum 30 min. Set it explicitly.
    _NEW_COMMAND_TIMEOUT_SECONDS = 600
    _BACKOFF_SECONDS = 15
    # Session files are uploaded after the session ends. The Android performance samples
    # come last, within about 15 min, so we ask for up to 20 min, every 30 s.
    _ASSETS_TIMEOUT_SECONDS = 1200
    _ASSETS_POLL_SECONDS = 30
    _ASSET_KINDS = frozenset({"outputs", "screenshots"})
    _AUTH_UNAVAILABLE_BACKOFF_SECONDS = 5
    # The file store can answer an error as HTTP 200 with a small JSON body
    # {"status_code": <int>, "status_message": <text>}. Larger bodies are never read as one.
    _FILE_STORE_ERROR_BODY_MAX_BYTES = 4096

    # What a failed session start says, read from the hub's answer text. Clients show the
    # message only, not the hub's error code, so each answer is matched on its message.
    # Words are matched, never bare status digits: a stack trace can contain "503" by chance.
    _UNAUTHORIZED_PATTERN = re.compile(r"Authorization Required|Unauthori[sz]ed")
    _REQUEST_PROBLEM_MARKERS = (
        "Invalid request!",
        "is not accessible in the given orgId/projectId",
    )
    _SCOPE_PATTERN = re.compile(r"Invalid \S+ scope")
    _BUSY_MARKERS = ("is not available (status", "Failed to acquire a free device")
    _OFFLINE_MARKERS = ("not routable",)
    _AUTH_UNAVAILABLE_MARKER = "temporarily unavailable"
    # HTTP statuses of the hub's session-start answers (docs/errors-and-troubleshooting.md).
    # 409 is "Failed to start session": a plan limit (429 inside, do not retry), an access
    # refusal (another 4xx inside, do not retry) or a host that could not start the session
    # (retry). 423 is a busy device or no free match, and 503 says
    # nothing was started and to ask again after Retry-After. 400, 403 and 404 are request
    # problems.
    _HTTP_UNAUTHORIZED = 401
    _HTTP_REQUEST_PROBLEMS = (400, 403, 404)
    _HTTP_START_FAILED = 409
    _HTTP_BUSY = 423
    _HTTP_SERVER_ERROR = 500
    _HTTP_UNAVAILABLE = 503
    # The refusal rides inside the 409 body: details.response is the start gate's own answer.
    # statusCode 429 is a plan limit (body.message says which, body.quota may hold the numbers);
    # another 4xx, such as 403, is an access refusal.
    _QUOTA_REFUSED_STATUS = 429
    _CLIENT_ERROR_STATUSES = range(400, 500)
    # Environment variables whose value is never echoed in an error.
    _SECRET_ENV_NAMES = frozenset({"MOZARK_API_KEY", "MOZARK_TOKEN", "MOZARK_USERNAME"})

    def __init__(self, settings: Optional[MozarkSettings] = None) -> None:
        self.settings = settings or self.load_settings()

    @staticmethod
    def load_settings() -> MozarkSettings:
        """Read the settings from the environment (or a local .env file)."""
        names = ["MOZARK_ORG_ID", "MOZARK_PROJECT_ID", "MOZARK_APP_ID"]
        missing = [n for n in names if not os.environ.get(n)]
        has_api_key = bool(os.environ.get("MOZARK_USERNAME") and os.environ.get("MOZARK_API_KEY"))
        if not has_api_key and not os.environ.get("MOZARK_TOKEN"):
            missing = ["MOZARK_USERNAME + MOZARK_API_KEY (or MOZARK_TOKEN)", *missing]
        if missing:
            raise MozarkConfigError(
                f"Missing environment variables: {', '.join(missing)}. "
                "Copy .env.example to .env and fill it in."
            )
        for name, value in os.environ.items():
            if name.startswith("MOZARK_") and value.strip().startswith("<"):
                # Never echo a credential's value, not even a placeholder.
                shown = "" if name in MozarkClient._SECRET_ENV_NAMES else f" ({value.strip()[:40]})"
                raise MozarkConfigError(
                    f"{name} still holds a placeholder{shown}. "
                    "Replace it with your value, or delete the line, in .env."
                )
        filters = {
            key: os.environ[name]
            for key, name in (
                ("brand", "MOZARK_DEVICE_BRAND"),
                ("modelName", "MOZARK_DEVICE_MODEL_NAME"),
                ("osVersion", "MOZARK_DEVICE_OS_VERSION"),
            )
            if os.environ.get(name)
        }
        device_ids = [v.strip() for v in os.environ.get("MOZARK_DEVICE_IDS", "").split(",") if v.strip()]
        return MozarkSettings(
            token=os.environ.get("MOZARK_TOKEN") or None,
            username=os.environ.get("MOZARK_USERNAME") or None,
            api_key=os.environ.get("MOZARK_API_KEY") or None,
            org_id=os.environ["MOZARK_ORG_ID"],
            project_id=os.environ["MOZARK_PROJECT_ID"],
            app_id=os.environ["MOZARK_APP_ID"],
            hub_url=os.environ.get("MOZARK_HUB_URL", "https://appium-hub.mozark.ai").rstrip("/"),
            files_base_url=os.environ.get("MOZARK_FILES_URL", "https://api-testinfra.mozark.ai/files").rstrip("/"),
            device_filters=filters,
            device_ids=device_ids,
        )

    # ---- devices -------------------------------------------------------

    def scope_body(self) -> Dict[str, str]:
        """Organization scope for the hub's POST /devices and /devices/free (JSON body)."""
        return {
            "orgId": self.settings.org_id,
            "projectId": self.settings.project_id,
            "appId": self.settings.app_id,
        }

    def free_devices(
        self, platform: Optional[str] = None, **filters: Any
    ) -> List[Dict[str, Any]]:
        """OPTIONAL. The organization's free devices, from the hub's POST /devices/free.

        Not needed to start a session: by default the hub picks a free device itself.
        Use this to see what is free or to pin one (`start_session(pin_device_ids=...)`).
        `filters` are hub device filters: brand, modelName, modelNumber, osVersion,
        city, country, network. Each row has `uuid` (the device ID), `brand`, `modelName`,
        `osVersion`, `platform`, `deviceParameters` and `pool` ("public" or "private").
        Rows whose `deviceParameters.deviceStatus` is not "free" are left out.
        Raises NoFreeDeviceError when nothing is left.
        """
        body: Dict[str, Any] = {**self.scope_body(), **filters}
        if platform:
            body["platform"] = platform
        response = requests.post(
            f"{self.settings.hub_url}/devices/free",
            json=body,
            headers=self.settings.auth_headers,
            timeout=self._REQUEST_TIMEOUT_SECONDS,
        )
        self._raise_for_status(response, "list free devices", api_key=self.settings.uses_api_key)
        rows = [
            row
            for row in (response.json().get("devices") or [])
            if (row.get("deviceParameters") or {}).get("deviceStatus") == "free"
        ]
        if not rows:
            raise NoFreeDeviceError(
                f"No free device matches {body.get('platform', 'any platform')} {filters}. "
                "A device can stay busy for a short time after a session ends; retry in a moment."
            )
        return rows

    @staticmethod
    def device_id(row: Dict[str, Any]) -> str:
        """The device ID: the row's `uuid`. Send it in `mozark:options.device.deviceIds`."""
        return str(row["uuid"])

    # ---- capabilities --------------------------------------------------

    def build_capabilities(
        self,
        platform: str,
        *,
        device_filters: Optional[Dict[str, Any]] = None,
        device_ids: Optional[List[str]] = None,
        pin_device_id: Optional[str] = None,
        browser: Optional[str] = None,
        app_file_id: Optional[str] = None,
        artifacts: bool = True,
        session_options: Optional[Dict[str, bool]] = None,
    ) -> Dict[str, Any]:
        """W3C capabilities (without the credential) that let the hub pick the device.

        `platformName` and the organization scope are always sent. Optional narrowing:
        - `device_filters`: `mozark:options.device` filters such as
          {"brand": "Samsung", "modelName": "Galaxy S21", "osVersion": "13"}.
          Without it, the MOZARK_DEVICE_* values from the environment are used.
        - `device_ids`: pick only among devices with these IDs.
        - `pin_device_id`: use exactly this device (`deviceIds` with this one ID).
        - `session_options`: more `mozark:options.additionalCapabilities` flags, such as
          {"captureAppProfile": True} (docs/mozark-capabilities.md). They are added to the
          three recording flags `artifacts` turns on; a False value turns one of those off.
        """
        is_ios = platform == "ios"
        filters = self.settings.device_filters if device_filters is None else device_filters
        ids = self.settings.device_ids if device_ids is None else device_ids
        device: Dict[str, Any] = {"platform": platform, **filters}
        if pin_device_id:
            device["deviceIds"] = [pin_device_id]
        elif ids:
            device["deviceIds"] = list(ids)
        caps: Dict[str, Any] = {
            "platformName": "iOS" if is_ios else "Android",
            "appium:automationName": "XCUITest" if is_ios else "UiAutomator2",
            # Idle limit in seconds (default 15 min, maximum 30 min).
            "appium:newCommandTimeout": self._NEW_COMMAND_TIMEOUT_SECONDS,
            "mozark:options": {
                # The organization scope goes here and nowhere else: an orgId in
                # firstMatch, the query string or nested options is rejected with a 400.
                "orgId": self.settings.org_id,
                "projectId": self.settings.project_id,
                "appId": self.settings.app_id,
                "device": device,
            },
        }
        additional: Dict[str, bool] = {}
        if artifacts:
            additional.update(
                recordDeviceScreen=True,
                captureDeviceScreenShots=True,
                captureDeviceLogs=True,
            )
        additional.update(session_options or {})
        if additional:
            caps["mozark:options"]["additionalCapabilities"] = additional
        if browser:
            caps["browserName"] = browser
        if browser == "Chrome":
            caps["appium:chromedriverAutodownload"] = True
        if app_file_id:
            caps["appium:app"] = f"mzfile://{app_file_id}"
        return caps

    def with_credential(self, caps: Dict[str, Any]) -> Dict[str, Any]:
        """Add the credential to the capabilities. Call this last, and never print the result.

        API key: `username` and `apiKey` inside `mozark:options`. Token: `mozark:secret`.
        """
        if self.settings.uses_api_key:
            options = {
                **caps["mozark:options"],
                "username": self.settings.username,
                "apiKey": self.settings.api_key,
            }
            return {**caps, "mozark:options": options}
        return {**caps, "mozark:secret": self.settings.token}

    # ---- app upload ----------------------------------------------------

    def upload_app(self, file_path: str, *, wait_for_resign: bool = True) -> str:
        """Upload an .apk or .ipa to your project's files and return its fileId.

        Same request as the portal's File Management > Upload File: multipart `file`
        and `projectId`, Bearer token. A name must be unique in the project: uploading
        the same file name again is refused (HTTP 400 "File with same name and path
        already exists"). Rename the file for a new build.

        An .ipa is re-signed by Mozark after the upload. With `wait_for_resign` (the
        default) this returns only once it is re-signed (see `wait_until_resigned`).
        Raises a RuntimeError naming the file store's message when it answers an error.
        """
        path = Path(file_path)
        suffix = path.suffix.lower()
        if suffix not in self._APP_CONTENT_TYPES:
            raise ValueError("Only .apk (Android) and .ipa (iOS) files can be uploaded.")
        if not path.is_file():
            raise FileNotFoundError(f"App file not found: {file_path}")

        with path.open("rb") as handle:
            response = requests.post(
                self.settings.files_url,
                headers=self.settings.upload_headers,
                files={
                    "projectId": (None, self.settings.project_id),
                    # the file part goes last
                    "file": (path.name, handle, self._APP_CONTENT_TYPES[suffix]),
                },
                timeout=self._UPLOAD_TIMEOUT_SECONDS,
            )
        self._raise_for_status(response, "upload app", api_key=self.settings.upload_uses_api_key)
        file_id = self._json_body(response).get("fileId")
        if not file_id:
            raise RuntimeError(f"'upload app' failed: the file store answered without a fileId: {response.text[:300]}")
        logger.info("Uploaded %s as fileId %s", path.name, file_id)
        if suffix == ".ipa" and wait_for_resign:
            self.wait_until_resigned(str(file_id))
        return str(file_id)

    def file_record(self, file_id: str) -> Dict[str, Any]:
        """The file's record: name, path, status, size and `meta` (with `meta.action` for an .ipa)."""
        response = requests.get(
            f"{self.settings.files_url}{file_id}",
            headers=self.settings.upload_headers,
            timeout=self._REQUEST_TIMEOUT_SECONDS,
        )
        self._raise_for_status(response, "read file", api_key=self.settings.upload_uses_api_key)
        return self._json_body(response)

    def wait_until_resigned(self, file_id: str, timeout_seconds: int = _RESIGN_TIMEOUT_SECONDS) -> None:
        """Poll the .ipa's `meta.action` until it is "resigned".

        "resign" / "resigning": queued or in progress, keep waiting.
        "resign failed - <reason>": raises a RuntimeError with the reason.
        Still not re-signed after `timeout_seconds`: raises a TimeoutError.
        """
        deadline = time.monotonic() + timeout_seconds
        while True:
            action = str((self.file_record(file_id).get("meta") or {}).get("action") or "")
            if action == self._RESIGN_DONE:
                logger.info("fileId %s is re-signed and ready", file_id)
                return
            if action.lower().startswith(self._RESIGN_FAILED_PREFIX):
                raise RuntimeError(f"Re-signing {file_id} failed: {action}. Contact Mozark support with the fileId.")
            if time.monotonic() >= deadline:
                raise TimeoutError(
                    f"{file_id} is not re-signed after {timeout_seconds} s (meta.action={action!r}). "
                    "Check its status in File Management, or contact Mozark support."
                )
            logger.info("fileId %s: meta.action=%r, waiting", file_id, action)
            time.sleep(self._RESIGN_POLL_SECONDS)

    # ---- session start with retry --------------------------------------

    def start_session(
        self,
        platform: str,
        *,
        browser: Optional[str] = None,
        app_file_id: Optional[str] = None,
        device_filters: Optional[Dict[str, Any]] = None,
        device_ids: Optional[List[str]] = None,
        pin_device_ids: Optional[List[str]] = None,
        session_options: Optional[Dict[str, bool]] = None,
        max_attempts: int = 3,
    ):
        """Create a session. By default the hub picks a free device of your organization.

        Asked again, up to `max_attempts` times, only when the answer says a later try
        can work: the device is busy (423), the host could not start the session (409),
        the device could not start Appium (500 `unknown error`), or the service is
        briefly unavailable (503). Everything else (wrong credential, bad scope, unknown
        or inaccessible device, bad filter) is a request problem and raises at once.
        A plan limit (409 with a 429 inside) raises `PlanLimitReachedError` at once, showing the
        refusal's own message; an access refusal (409 with another 4xx inside) raises
        `SessionRequestRejectedError`.

        - default: send `platform` + scope; each try lets the hub pick again.
        - `device_filters` / `device_ids`: narrow the hub's pick (default: the environment).
        - `pin_device_ids`: try exactly these devices, in order (one per attempt).
        - `session_options`: more recording, webcam or performance flags
          (docs/mozark-capabilities.md), such as {"captureAppProfile": True}.
        Returns the driver. Read the chosen device with `describe_device(driver)`.
        """
        # Imported here only so mozark_client can be imported without Appium installed.
        from appium import webdriver
        from appium.options.common import AppiumOptions
        from selenium.common.exceptions import WebDriverException

        targets: List[Optional[str]] = list(pin_device_ids or [])[:max_attempts] or [None] * max_attempts
        last_error: Optional[Exception] = None
        for attempt, pin_device_id in enumerate(targets, start=1):
            logger.info("Attempt %d/%d (%s)", attempt, len(targets), pin_device_id or "hub picks a device")
            caps = self.build_capabilities(
                platform,
                device_filters=device_filters,
                device_ids=device_ids,
                pin_device_id=pin_device_id,
                browser=browser,
                app_file_id=app_file_id,
                session_options=session_options,
            )
            options = AppiumOptions().load_capabilities(self.with_credential(caps))
            connection = _project_connection(self.settings.wd_hub_url, self.settings.project_id)
            try:
                driver = webdriver.Remote(command_executor=connection, options=options)
            except WebDriverException as error:
                last_error = error
                backoff = self._backoff_for(error, connection.last_refusal)
                if attempt < len(targets):
                    time.sleep(backoff)
                continue
            logger.info("Session %s started on %s", driver.session_id, self.describe_device(driver))
            return driver
        raise RuntimeError(
            f"Could not start a session in {len(targets)} attempt(s): "
            f"{self._safe_first_line(last_error, 200)}. "
            "Every matching device may be busy; wait a moment and retry."
        )

    # ---- session files -------------------------------------------------

    def list_assets(self, session_id: str, kind: str = "outputs") -> List[Dict[str, Any]]:
        """The files of a finished session, from the hub's GET /assets/<session-id>/<kind>.

        `kind` is "outputs" (logs, recordings, performance samples, network logs) or
        "screenshots". Each entry is a dict with `fileName`. The hub's answer holds `data.list`,
        file names as text; an answer with `data.files` as dicts is read too.
        Files are uploaded after the session ends, so a list made right after `quit()`
        can be empty or partial: see `wait_for_assets`. Same credential as the device list.
        """
        if kind not in self._ASSET_KINDS:
            raise ValueError(f"kind must be one of {sorted(self._ASSET_KINDS)}, not {kind!r}")
        response = requests.get(
            f"{self.settings.hub_url}/assets/{session_id}/{kind}",
            headers=self.settings.auth_headers,
            timeout=self._REQUEST_TIMEOUT_SECONDS,
        )
        self._raise_for_status(response, f"list session {kind}", api_key=self.settings.uses_api_key)
        data = self._json_body(response).get("data") or {}
        items = data.get("list") or data.get("files") or []
        if not isinstance(items, list):
            return []
        return [
            item if isinstance(item, dict) else {"fileName": str(item)}
            for item in items
            if isinstance(item, (dict, str))
        ]

    def wait_for_assets(
        self,
        session_id: str,
        kind: str = "outputs",
        *,
        timeout_seconds: int = _ASSETS_TIMEOUT_SECONDS,
        until_file_ending: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        """Ask for the session's files until some are listed, or `timeout_seconds` pass.

        Returns the files listed so far (an empty list after the timeout). More files can
        still arrive after the first ones: a long recording uploads last, and the Android
        performance samples come up to about 15 minutes after the session ends (hence the
        20 minute default). With `until_file_ending` (such as "_cpu.txt") it keeps asking
        until a file whose name ends with it is listed, so a partial list is not returned.
        """
        deadline = time.monotonic() + timeout_seconds
        while True:
            files = self.list_assets(session_id, kind)
            ready = bool(files) and (
                until_file_ending is None
                or any(str(item.get("fileName", "")).endswith(until_file_ending) for item in files)
            )
            if ready or time.monotonic() >= deadline:
                return files
            time.sleep(self._ASSETS_POLL_SECONDS)

    def classify_start_error(self, error: Exception, refusal: Optional[Tuple[int, str]] = None) -> str:
        """Sort a failed session start: 'unauthorized', 'request', 'plan_limit',
        'auth_unavailable', 'busy', 'offline' or 'device' (the device or its host could
        not start the session).

        Only the last four are retried. `refusal` is the hub's HTTP status and raw answer
        (`_project_connection`); without it the answer's message text decides.
        """
        by_status = self._classify_refusal(refusal)
        if by_status:
            return by_status
        text = str(error)
        if self._UNAUTHORIZED_PATTERN.search(text):
            return "unauthorized"
        if self._SCOPE_PATTERN.search(text) or any(m in text for m in self._REQUEST_PROBLEM_MARKERS):
            return "request"
        if self._AUTH_UNAVAILABLE_MARKER in text:
            return "auth_unavailable"
        if any(m in text for m in self._BUSY_MARKERS):
            return "busy"
        if any(m in text for m in self._OFFLINE_MARKERS):
            return "offline"
        # Selenium raises the bare WebDriverException for "unknown error" (HTTP 500).
        # Every other W3C error type is a request problem.
        if type(error).__name__ == "WebDriverException":
            return "device"
        return "request"

    def _classify_refusal(self, refusal: Optional[Tuple[int, str]]) -> Optional[str]:
        """The kind a refusal's HTTP status says, or None when the status does not decide."""
        if refusal is None:
            return None
        status, body = refusal
        if status == self._HTTP_UNAUTHORIZED:
            return "unauthorized"
        if status in self._HTTP_REQUEST_PROBLEMS:
            return "request"
        if status == self._HTTP_START_FAILED:
            return self._classify_start_failed(body)
        if status == self._HTTP_BUSY:
            return "busy"
        if status == self._HTTP_SERVER_ERROR:
            return "device"
        if status == self._HTTP_UNAVAILABLE:
            return "auth_unavailable" if self._AUTH_UNAVAILABLE_MARKER in body else "offline"
        return None

    @classmethod
    def _classify_start_failed(cls, body: str) -> str:
        """The kind of a 409: 'plan_limit', 'request' (an access refusal) or 'device'."""
        status = (cls._start_refusal(body) or {}).get("statusCode")
        if status == cls._QUOTA_REFUSED_STATUS:
            return "plan_limit"
        if isinstance(status, int) and status in cls._CLIENT_ERROR_STATUSES:
            return "request"
        return "device"

    @staticmethod
    def _start_refusal(body: str) -> Optional[Dict[str, Any]]:
        """The `details.response` of a 409 body (the start gate's own answer), else None."""
        try:
            answer = json.loads(body)
        except ValueError:
            return None
        details = answer.get("details") if isinstance(answer, dict) else None
        response = details.get("response") if isinstance(details, dict) else None
        return response if isinstance(response, dict) else None

    @classmethod
    def _start_refusal_text(cls, body: str) -> str:
        """The refusal's own message, verbatim, plus `quota` when it holds one."""
        inner = (cls._start_refusal(body) or {}).get("body")
        inner = inner if isinstance(inner, dict) else {}
        text = str(inner.get("message") or "the start was refused")
        quota = inner.get("quota")
        return f"{text} (quota: {json.dumps(quota)})" if quota else text

    def _backoff_for(self, error: Exception, refusal: Optional[Tuple[int, str]] = None) -> int:
        """Log what happened and return the seconds to wait; raise when asking again cannot help."""
        kind = self.classify_start_error(error, refusal)
        first_line = self._safe_first_line(error, 160)
        if kind == "plan_limit" and refusal:
            raise PlanLimitReachedError(
                f"The plan limit refused the session start: {self._start_refusal_text(refusal[1])}. "
                "Another device does not help; see docs/errors-and-troubleshooting.md."
            ) from error
        if kind == "request" and refusal and refusal[0] == self._HTTP_START_FAILED:
            first_line = self._start_refusal_text(refusal[1])
        if kind == "unauthorized":
            raise PermissionError(
                "401 on session start: "
                + (
                    "the API key is wrong, revoked or expired. Check it in the Admin Portal (Integrations > API Keys)."
                    if self.settings.uses_api_key
                    else "the token has expired or is malformed. Copy a fresh one from Appium Testing > Quick Start."
                )
            ) from error
        if kind == "request":
            raise SessionRequestRejectedError(
                f"Session request rejected: {first_line}. "
                "This is a request problem, not a device problem; see docs/errors-and-troubleshooting.md."
            ) from error
        if kind == "auth_unavailable":
            logger.warning("The service is briefly unavailable (HTTP 503); retrying in %d s", self._AUTH_UNAVAILABLE_BACKOFF_SECONDS)
            return self._AUTH_UNAVAILABLE_BACKOFF_SECONDS
        if kind == "busy":
            logger.warning("No free device matched (HTTP 423, the device is busy); retrying")
        elif kind == "offline":
            logger.warning("The hub could not reach a device host (HTTP 503); retrying")
        else:
            logger.warning("The device or its host could not start the session (%s); retrying on another device", first_line)
        return self._BACKOFF_SECONDS

    @staticmethod
    def _safe_first_line(error: Any, limit: int) -> str:
        """First line of an error, cut to `limit`. Raw device data (e.g. a pairing record) is never shown."""
        line = (str(error).strip().splitlines() or ["no message"])[0]
        if "PairRecordData" in line or "Unexpected data:" in line:
            return "the device returned unexpected data while connecting"
        return line[:limit]

    @staticmethod
    def describe_device(driver: Any) -> str:
        """Model and OS version of the device the hub gave this session."""
        caps = driver.capabilities or {}
        name = caps.get("appium:deviceName") or caps.get("deviceName") or "device"
        version = caps.get("appium:platformVersion") or caps.get("platformVersion") or "?"
        return f"{name} ({version})"

    @staticmethod
    def _json_body(response: requests.Response) -> Dict[str, Any]:
        try:
            body = response.json()
        except ValueError:
            return {}
        return body if isinstance(body, dict) else {}

    @classmethod
    def _raise_for_status(cls, response: requests.Response, what: str, *, api_key: bool = False) -> None:
        if response.status_code == 401:
            if api_key:
                raise PermissionError(
                    f"401 on '{what}': the API key is wrong, revoked or expired. "
                    "Check it in the Admin Portal (Integrations > API Keys)."
                )
            raise PermissionError(
                f"401 on '{what}': the token has expired or is malformed. "
                "Copy a fresh one from Appium Testing > Quick Start."
            )
        if not response.ok:
            raise RuntimeError(f"'{what}' failed: HTTP {response.status_code}: {response.text[:300]}")
        # The file store can answer an error as HTTP 200 with a small JSON error body.
        if response.content and len(response.content) < cls._FILE_STORE_ERROR_BODY_MAX_BYTES:
            body = cls._json_body(response)
            status = body.get("status_code")
            if isinstance(status, int) and not isinstance(status, bool) and not 200 <= status < 300:
                raise RuntimeError(f"'{what}' failed: the file store answered {status}: {body.get('status_message')}")
