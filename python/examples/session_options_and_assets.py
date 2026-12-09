"""Example, Android Chrome: performance capture and live view, then list the session's files.

Start with ../test_android_chrome.py. This one turns on more session options
(../../docs/session-options.md):
- `captureAppProfile`: device and app performance samples, uploaded after the session;
- `streamDeviceVideo` + `liveInteractions`: watch and touch the device in the browser
  while the session runs (the address is printed).
After `quit()` it waits for the uploads and lists the files.

Needs MOZARK_TOKEN in .env: the file list uses the portal token.

Run from the python/ folder: python examples/session_options_and_assets.py
"""

import logging
import sys
import time
from pathlib import Path
from urllib.parse import quote, urlencode

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from mozark_client import MozarkClient  # noqa: E402

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("session_options_and_assets")

PLATFORM = "android"
TARGET_URL = "https://www.wikipedia.org/"
LIVE_VIEW_URL = "https://interact.mozark.ai/embed/live-device"
# Time to open the live view and to collect some performance samples (one every 2 s).
WATCH_SECONDS = 60
# Send a command more often than the idle limit while waiting.
KEEP_ALIVE_SECONDS = 10

SESSION_OPTIONS = {
    "captureAppProfile": True,
    "streamDeviceVideo": True,
    "liveInteractions": True,
}


def live_view_url(serial: str, width: int, height: int) -> str:
    """The page that shows the device and takes taps. Open it where you are signed in to the portal."""
    query = urlencode({"platform": PLATFORM, "width": width, "height": height})
    return f"{LIVE_VIEW_URL}/{quote(serial, safe='')}?{query}"


def main() -> None:
    client = MozarkClient()
    # Fail before the session starts if the token for the file list is missing.
    client.settings.assets_headers

    # Pick a free device first: the live view address needs its `serial`.
    row = client.free_devices(PLATFORM)[0]
    logger.info("Using %s %s", row.get("brand"), row.get("modelName"))

    driver = None
    session_id = None
    try:
        driver = client.start_session(
            PLATFORM,
            browser="Chrome",
            pin_device_ids=[client.device_id(row)],
            session_options=SESSION_OPTIONS,
        )
        session_id = driver.session_id
        driver.get(TARGET_URL)

        size = driver.get_window_size()
        logger.info("Live view: %s", live_view_url(str(row["serial"]), size["width"], size["height"]))

        deadline = time.monotonic() + WATCH_SECONDS
        while time.monotonic() < deadline:
            logger.info("Page title: %s", driver.title)
            time.sleep(KEEP_ALIVE_SECONDS)
        logger.info("PASS")
    finally:
        if driver is not None:
            try:
                driver.quit()
            except Exception as error:  # quit can fail if the hub already ended the session
                logger.warning("quit failed (the device is still released): %s", error)

    # Files are uploaded only after the session ends.
    logger.info("Session %s ended. Waiting for its files...", session_id)
    outputs = client.wait_for_assets(session_id, "outputs")
    if not outputs:
        logger.warning("No file listed yet. Ask again later, or open the session in the portal.")
    for item in outputs:
        logger.info("  %s (%s bytes)", item.get("fileName"), item.get("size"))
    screenshots = client.list_assets(session_id, "screenshots")
    logger.info("%d output file(s), %d screenshot(s)", len(outputs), len(screenshots))


if __name__ == "__main__":
    main()
