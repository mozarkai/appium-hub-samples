// Android Chrome smoke test with WebdriverIO: open a page, check the title, end the session.
// Run: node test_android_chrome.js
"use strict";

require("dotenv").config();
const { remote } = require("webdriverio");

const TARGET_URL = "https://en.wikipedia.org/wiki/Appium";
const EXPECTED_TITLE_PART = "Appium";
const MAX_ATTEMPTS = 3;
const BACKOFF_MS = 15000;
const AUTH_UNAVAILABLE_BACKOFF_MS = 5000;
// Idle limit in seconds (default 15 min, maximum 30 min). Set it explicitly.
const NEW_COMMAND_TIMEOUT_SECONDS = 600;

// HTTP statuses of the hub's session-start answers (docs/errors-and-troubleshooting.md).
// 409 is "Failed to start session": a plan limit (429 inside, do not retry), an access refusal
// (another 4xx inside, do not retry) or a host that could not start the session (retry). 423 is a busy device or no free match, and 503 says nothing was
// started and to ask again. 400, 403 and 404 are request problems.
const HTTP_UNAUTHORIZED = 401;
const HTTP_REQUEST_PROBLEMS = [400, 403, 404];
const HTTP_START_FAILED = 409;
const HTTP_BUSY = 423;
const HTTP_SERVER_ERROR = 500;
const HTTP_UNAVAILABLE = 503;
// The refusal rides inside the 409 body: details.response is the start gate's own answer.
// statusCode 429 is a plan limit (body.message says which, body.quota may hold the numbers);
// another 4xx, such as 403, is an access refusal.
const QUOTA_REFUSED_STATUS = 429;

// What a failed session start says, read from the hub's answer text. WebdriverIO shows the
// message only, not the hub's error code, so each answer is matched on its message.
const UNAUTHORIZED_PATTERN = /Unauthori[sz]ed/;
const REQUEST_PROBLEM_PATTERN = /Invalid \S+ scope|is not accessible in the given orgId\/projectId|Invalid request!/;
const AUTH_UNAVAILABLE_PATTERN = /temporarily unavailable/;
const BUSY_PATTERN = /is not available \(status|Failed to acquire a free device/;
const OFFLINE_PATTERN = /not routable/;
// HTTP 500 "unknown error": WebdriverIO raises a plain Error whose message reads
// "WebDriverError: An unknown server-side error occurred ...", so match the message.
const DEVICE_ERROR_PATTERN = /unknown server-side error|unknown error/i;

function env(name, fallback) {
  const value = process.env[name] || fallback;
  if (!value) {
    throw new Error(`Missing environment variable ${name}. Copy .env.example to .env.`);
  }
  if (value.trim().startsWith("<")) {
    throw new Error(`${name} still holds a placeholder (${value.trim().slice(0, 40)}). Replace it with your value, or delete the line, in .env.`);
  }
  return value;
}

// Credential: the API key (MOZARK_USERNAME + MOZARK_API_KEY) when both are set, else the
// temporary Bearer token (MOZARK_TOKEN). Never log any of them.
function authHeaders(cfg) {
  if (cfg.username && cfg.apiKey) return { "X-Username": cfg.username, "X-Api-Key": cfg.apiKey };
  return { Authorization: `Bearer ${cfg.token}` };
}

function unauthorizedMessage(cfg) {
  return cfg.username && cfg.apiKey
    ? "401: the API key is wrong, revoked or expired. Check it in the Admin Portal (Integrations > API Keys)."
    : "401: the token has expired or is malformed. Copy a fresh one from Appium Testing > Quick Start.";
}

function deviceFiltersFromEnv() {
  const filters = {};
  if (process.env.MOZARK_DEVICE_BRAND) filters.brand = process.env.MOZARK_DEVICE_BRAND;
  if (process.env.MOZARK_DEVICE_MODEL_NAME) filters.modelName = process.env.MOZARK_DEVICE_MODEL_NAME;
  if (process.env.MOZARK_DEVICE_OS_VERSION) filters.osVersion = process.env.MOZARK_DEVICE_OS_VERSION;
  return filters;
}

// First line of an error, cut to `limit`. Raw device data (e.g. a pairing record) is never shown.
function safeFirstLine(message, limit) {
  const line = String(message).split("\n")[0];
  if (line.includes("PairRecordData") || line.includes("Unexpected data:")) {
    return "the device returned unexpected data while connecting";
  }
  return line.slice(0, limit);
}

// OPTIONAL. The organization's free Android devices, from the hub's POST /devices/free.
// Not needed to start a session: by default the hub picks a free device itself.
// Rows whose deviceParameters.deviceStatus is not "free" are left out.
async function listFreeAndroidDevices(cfg) {
  const response = await fetch(`${cfg.hubUrl}/devices/free`, {
    method: "POST",
    headers: { ...authHeaders(cfg), "Content-Type": "application/json" },
    body: JSON.stringify({
      orgId: cfg.orgId,
      projectId: cfg.projectId,
      appId: cfg.appId,
      platform: "android",
      ...cfg.deviceFilters,
    }),
  });
  if (response.status === 401) {
    throw new Error(unauthorizedMessage(cfg));
  }
  if (!response.ok) {
    throw new Error(`list free devices failed: HTTP ${response.status}`);
  }
  const body = await response.json();
  // Each row has uuid (the device ID), brand, modelName, osVersion, deviceParameters and pool ("public" | "private").
  return (body.devices ?? []).filter((row) => row.deviceParameters?.deviceStatus === "free");
}

// The device ID is the row's uuid. Send it in mozark:options.device.deviceIds.
const deviceId = (row) => row.uuid;

// What a 409 body says about the refusal: details.response is the start gate's own answer.
function startRefusal(body) {
  return body?.details?.response;
}

// The refusal's own message, verbatim, plus body.quota when it holds one.
function startRefusalText(body) {
  const inner = startRefusal(body)?.body;
  const text = inner?.message || "the start was refused";
  return inner?.quota ? `${text} (quota: ${JSON.stringify(inner.quota)})` : text;
}

// The kind of a 409: "plan_limit", "request" (an access refusal) or "device".
function classifyStartFailed(body) {
  const status = startRefusal(body)?.statusCode;
  if (status === QUOTA_REFUSED_STATUS) return "plan_limit";
  if (Number.isInteger(status) && status >= 400 && status < 500) return "request";
  return "device";
}

// The kind the hub's HTTP status says, or undefined when the status does not decide.
function classifyRefusal(refusal) {
  if (!refusal) return undefined;
  const { status, body } = refusal;
  if (status === HTTP_UNAUTHORIZED) return "unauthorized";
  if (HTTP_REQUEST_PROBLEMS.includes(status)) return "request";
  if (status === HTTP_START_FAILED) return classifyStartFailed(body);
  if (status === HTTP_BUSY) return "busy";
  if (status === HTTP_SERVER_ERROR) return "device";
  if (status === HTTP_UNAVAILABLE) return AUTH_UNAVAILABLE_PATTERN.test(JSON.stringify(body)) ? "auth_unavailable" : "offline";
  return undefined;
}

// Sorts a failed start. Only busy, offline, auth_unavailable and device are retried. `refusal` is
// the hub's HTTP status and answer; without it the answer's message text decides.
function classifyStartError(error, refusal) {
  const byStatus = classifyRefusal(refusal);
  if (byStatus) return byStatus;
  const text = String(error.message);
  if (UNAUTHORIZED_PATTERN.test(text)) return "unauthorized";
  if (REQUEST_PROBLEM_PATTERN.test(text)) return "request";
  if (AUTH_UNAVAILABLE_PATTERN.test(text)) return "auth_unavailable";
  if (BUSY_PATTERN.test(text)) return "busy";
  if (OFFLINE_PATTERN.test(text)) return "offline";
  if (DEVICE_ERROR_PATTERN.test(text) || DEVICE_ERROR_PATTERN.test(String(error.name))) return "device";
  return "request";
}

// MOZARK_SESSION_OPTIONS="captureAppProfile,captureNetworkLogs" turns those session options on
// (docs/mozark-capabilities.md), next to the three recording options this sample always sends.
function sessionOptionsFromEnv() {
  const options = {};
  for (const name of (process.env.MOZARK_SESSION_OPTIONS || "").split(",")) {
    if (name.trim()) options[name.trim()] = true;
  }
  return options;
}

async function startSession(cfg, pinDeviceIds) {
  const hub = new URL(cfg.hubUrl);
  // Default: MAX_ATTEMPTS tries, the hub picks a device each time.
  // With pinDeviceIds: one try per listed device, in order.
  const targets = pinDeviceIds.length ? pinDeviceIds.slice(0, MAX_ATTEMPTS) : Array(MAX_ATTEMPTS).fill(undefined);
  let lastError;
  for (const [index, pinDeviceId] of targets.entries()) {
    console.log(`Attempt ${index + 1}/${targets.length} (${pinDeviceId ?? "hub picks a device"})`);
    const device = { platform: "android", ...cfg.deviceFilters };
    // One device ID in deviceIds means exactly that device.
    if (pinDeviceId) device.deviceIds = [pinDeviceId];
    else if (cfg.deviceIds.length) device.deviceIds = cfg.deviceIds;
    // The hub's refusal of the new-session request (status and answer), kept for the classification.
    let refusal;
    try {
      const driver = await remote({
        protocol: hub.protocol.replace(":", ""),
        hostname: hub.hostname,
        port: hub.port ? Number(hub.port) : hub.protocol === "https:" ? 443 : 80,
        // projectId must be a real query parameter: a "?projectId=" inside `path`
        // would arrive as "?projectId=<id>/session" and the hub rejects it.
        path: "/wd/hub",
        queryParams: { projectId: cfg.projectId },
        logLevel: "warn",
        // WebdriverIO asks again up to 3 times by default. This sample decides itself.
        connectionRetryCount: 0,
        transformResponse: (response) => {
          if (response.statusCode >= 400) refusal = { status: response.statusCode, body: response.body };
          return response;
        },
        capabilities: {
          platformName: "Android",
          "appium:automationName": "UiAutomator2",
          "appium:chromedriverAutodownload": true,
          "appium:newCommandTimeout": NEW_COMMAND_TIMEOUT_SECONDS,
          browserName: "Chrome",
          // API key: username + apiKey inside mozark:options. Token: mozark:secret.
          ...(cfg.username && cfg.apiKey ? {} : { "mozark:secret": cfg.token }),
          "mozark:options": {
            ...(cfg.username && cfg.apiKey ? { username: cfg.username, apiKey: cfg.apiKey } : {}),
            // The organization scope lives here only: orgId anywhere else is rejected with a 400.
            orgId: cfg.orgId,
            projectId: cfg.projectId,
            appId: cfg.appId,
            device,
            additionalCapabilities: {
              recordDeviceScreen: true,
              captureDeviceScreenShots: true,
              captureDeviceLogs: true,
              ...cfg.sessionOptions,
            },
          },
        },
      });
      return driver;
    } catch (error) {
      lastError = error;
      const kind = classifyStartError(error, refusal);
      const firstLine = refusal?.status === HTTP_START_FAILED && kind === "request"
        ? startRefusalText(refusal.body)
        : safeFirstLine(error.message, 160);
      if (kind === "unauthorized") throw new Error(unauthorizedMessage(cfg));
      if (kind === "plan_limit") {
        throw new Error(`The plan limit refused the session start: ${startRefusalText(refusal.body)}. Another device does not help; see docs/errors-and-troubleshooting.md.`);
      }
      if (kind === "request") {
        throw new Error(`Session request rejected: ${firstLine}. This is a request problem, not a device problem; see docs/errors-and-troubleshooting.md.`);
      }
      let backoffMs = BACKOFF_MS;
      if (kind === "auth_unavailable") {
        console.warn("The service is briefly unavailable (HTTP 503); retrying in 5 s");
        backoffMs = AUTH_UNAVAILABLE_BACKOFF_MS;
      } else if (kind === "busy") console.warn("No free device matched (HTTP 423, the device is busy); retrying");
      else if (kind === "offline") console.warn("The hub could not reach a device host (HTTP 503); retrying");
      else console.warn(`The device or its host could not start the session (${firstLine}); retrying on another device`);
      if (index < targets.length - 1) await new Promise((resolve) => setTimeout(resolve, backoffMs));
    }
  }
  throw new Error(
    `Could not start a session in ${targets.length} attempt(s): ${safeFirstLine(lastError.message, 200)}. Every matching device may be busy; wait a moment and retry.`
  );
}

async function main() {
  const cfg = {
    username: process.env.MOZARK_USERNAME,
    apiKey: process.env.MOZARK_API_KEY,
    token: process.env.MOZARK_TOKEN,
    orgId: env("MOZARK_ORG_ID"),
    projectId: env("MOZARK_PROJECT_ID"),
    appId: env("MOZARK_APP_ID"),
    hubUrl: env("MOZARK_HUB_URL", "https://appium-hub.mozark.ai"),
  };
  for (const name of ["MOZARK_USERNAME", "MOZARK_API_KEY", "MOZARK_TOKEN"]) {
    if ((process.env[name] || "").trim().startsWith("<")) {
      throw new Error(`${name} still holds a placeholder. Replace it with your value, or delete the line, in .env.`);
    }
  }

  if (!(cfg.username && cfg.apiKey) && !cfg.token) {
    throw new Error("Set MOZARK_USERNAME + MOZARK_API_KEY (or MOZARK_TOKEN). Copy .env.example to .env.");
  }

  cfg.deviceFilters = deviceFiltersFromEnv();
  cfg.sessionOptions = sessionOptionsFromEnv();
  cfg.deviceIds = (process.env.MOZARK_DEVICE_IDS || "").split(",").map((v) => v.trim()).filter(Boolean);

  // Default: no device call, the hub picks. Optional: list and pin.
  let pinDeviceIds = [];
  if (process.env.MOZARK_PIN_FREE_DEVICE === "1") {
    const free = await listFreeAndroidDevices(cfg);
    if (free.length === 0) {
      throw new Error("No free Android device in your organization. A device can stay busy for a short time after a session ends.");
    }
    pinDeviceIds = free.map(deviceId);
  }

  let driver;
  try {
    driver = await startSession(cfg, pinDeviceIds);
    const caps = driver.capabilities || {};
    console.log(
      "Running on:",
      caps["appium:deviceName"] || caps.deviceName || "device",
      `(${caps["appium:platformVersion"] || caps.platformVersion || "?"})`
    );
    await driver.url(TARGET_URL);
    const title = await driver.getTitle();
    console.log("Title:", title);
    if (!title.includes(EXPECTED_TITLE_PART)) throw new Error(`unexpected title: ${title}`);
    console.log("PASS");
  } finally {
    if (driver) {
      const sessionId = driver.sessionId;
      try {
        await driver.deleteSession();
      } catch (error) {
        console.warn("deleteSession failed (the device is still released):", error.message);
      }
      console.log(`Session ${sessionId} ended. Results: portal > Automation > Appium Testing > View Sessions`);
    }
  }
}

main().catch((error) => {
  console.error(error.message);
  process.exit(1);
});
