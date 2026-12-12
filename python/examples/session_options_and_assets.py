"""Example, Android Chrome: performance capture, then list the session's files.

Start with ../test_android_chrome.py. This one turns on more session options
(../../docs/session-options.md):
- `captureAppProfile`: device and app performance samples, uploaded after the session.
After `quit()` it waits for the uploads and lists the files.

Run from the python/ folder: python examples/session_options_and_assets.py
"""

import logging
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from mozark_client import MozarkClient  # noqa: E402

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("session_options_and_assets")

PLATFORM = "android"
TARGET_URL = "https://www.wikipedia.org/"
# Time to collect some performance samples (one about every 2 s plus the time the command takes).
WATCH_SECONDS = 60
# Send a command more often than the idle limit while waiting.
KEEP_ALIVE_SECONDS = 10

SESSION_OPTIONS = {
    "captureAppProfile": True,
}


def main() -> None:
    client = MozarkClient()
    driver = None
    session_id = None
    try:
        driver = client.start_session(
            PLATFORM,
            browser="Chrome",
            session_options=SESSION_OPTIONS,
        )
        session_id = driver.session_id
        driver.get(TARGET_URL)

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

    # Files are uploaded only after the session ends. The Android performance samples arrive
    # last, up to about 15 minutes later, so wait until the CPU file is listed (up to 20 min).
    logger.info("Session %s ended. Waiting for its files (up to 20 minutes)...", session_id)
    outputs = client.wait_for_assets(session_id, "outputs", until_file_ending="_cpu.txt")
    if not any(str(item.get("fileName", "")).endswith("_cpu.txt") for item in outputs):
        logger.warning("The performance files are not listed yet. Ask again later, or open the session in the portal.")
    for item in outputs:
        logger.info("  %s (%s bytes)", item.get("fileName"), item.get("size"))
    screenshots = client.list_assets(session_id, "screenshots")
    logger.info("%d output file(s), %d screenshot(s)", len(outputs), len(screenshots))


if __name__ == "__main__":
    main()
