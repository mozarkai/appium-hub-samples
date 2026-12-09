"""Android Chrome smoke test: open a page, check the title, end the session.

Run: python test_android_chrome.py
For scripts and cookies see examples/advanced_js_and_cookies.py.
"""

import logging

from mozark_client import MozarkClient

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("android_chrome")

TARGET_URL = "https://en.wikipedia.org/wiki/Appium"
EXPECTED_TITLE_PART = "Appium"


def main() -> None:
    client = MozarkClient()
    driver = None
    try:
        driver = client.start_session("android", browser="Chrome")
        logger.info("Running on %s", client.describe_device(driver))
        driver.get(TARGET_URL)
        logger.info("Title: %s", driver.title)
        assert EXPECTED_TITLE_PART in driver.title
        logger.info("PASS")
    finally:
        if driver is not None:
            session_id = driver.session_id
            try:
                driver.quit()
            except Exception as error:  # quit can fail if the hub already ended the session
                logger.warning("quit failed (the device is still released): %s", error)
            logger.info("Session %s ended. Results: portal > Automation > Appium Testing > View Sessions", session_id)


if __name__ == "__main__":
    main()
