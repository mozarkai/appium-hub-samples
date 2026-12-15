"""Advanced example, Android Chrome: run a small and a large script, read and clear cookies.

Start with ../test_android_chrome.py. This one shows `execute_script` with a
large script (../assets/big-script.js) and the cookie calls.

Run from the python/ folder: python examples/advanced_js_and_cookies.py
"""

import logging
import sys
import time
from pathlib import Path

from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.wait import WebDriverWait

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from mozark_client import MozarkClient  # noqa: E402

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("advanced_js_and_cookies")

TARGET_URL = "https://www.wikipedia.org/"
SEARCH_TERM = "Appium"
BIG_SCRIPT_PATH = Path(__file__).resolve().parent.parent / "assets" / "big-script.js"
BIG_SCRIPT_FLAG = "__MY_SCRIPT_LOADED__"
SMALL_SCRIPT_FLAG = "__MY_SMALL_SCRIPT_LOADED__"
WAIT_SECONDS = 20
FLAG_TIMEOUT_SECONDS = 120
FLAG_POLL_SECONDS = 2

SMALL_SCRIPT = """
const banner = document.createElement('div');
banner.textContent = 'JS injected by Appium';
banner.style.cssText = 'position:fixed;top:0;left:0;right:0;background:#bdf;padding:6px;z-index:9999;text-align:center';
document.body.prepend(banner);
window.__MY_SMALL_SCRIPT_LOADED__ = true;
return document.title;
"""

# Runs a large script by adding it to the page as a <script> element.
INJECT_SCRIPT = """
(function(code){
  var s = document.createElement('script');
  s.textContent = code;
  document.head.appendChild(s);
})(arguments[0]);
"""


def wait_for_flag(driver, flag_name: str) -> None:
    """Poll until window[flag_name] is true."""
    deadline = time.time() + FLAG_TIMEOUT_SECONDS
    while time.time() < deadline:
        if driver.execute_script(f"return !!window['{flag_name}'];"):
            logger.info("Found flag %s", flag_name)
            return
        time.sleep(FLAG_POLL_SECONDS)
    raise RuntimeError(f"Timeout waiting for flag {flag_name}")


def run_journey(driver) -> None:
    driver.get(TARGET_URL)
    WebDriverWait(driver, WAIT_SECONDS).until(
        lambda d: d.execute_script("return document.readyState") == "complete"
    )
    logger.info("Contexts: %s, current: %s", driver.contexts, driver.current_context)

    box = WebDriverWait(driver, WAIT_SECONDS).until(
        EC.presence_of_element_located((By.CSS_SELECTOR, "input[name='search']"))
    )
    box.send_keys(SEARCH_TERM + "\n")
    WebDriverWait(driver, WAIT_SECONDS).until(
        EC.presence_of_element_located((By.CSS_SELECTOR, "h1#firstHeading"))
    )
    logger.info("Results page loaded: %s", driver.title)

    logger.info("Small script returned: %s", driver.execute_script(SMALL_SCRIPT))
    wait_for_flag(driver, SMALL_SCRIPT_FLAG)

    logger.info("Big script: %s (%d bytes)", BIG_SCRIPT_PATH.name, BIG_SCRIPT_PATH.stat().st_size)
    driver.execute_script(INJECT_SCRIPT, BIG_SCRIPT_PATH.read_text(encoding="utf-8"))
    wait_for_flag(driver, BIG_SCRIPT_FLAG)

    cookies = driver.get_cookies()
    logger.info("Cookies before: %d (%s)", len(cookies), sorted(c["name"] for c in cookies))
    assert cookies, "expected at least one cookie on wikipedia.org"
    driver.delete_all_cookies()
    time.sleep(1)
    remaining = driver.get_cookies()
    logger.info("Cookies after: %d", len(remaining))
    assert not remaining, f"cookies still present: {remaining}"


def main() -> None:
    client = MozarkClient()
    driver = None
    try:
        driver = client.start_session("android", browser="Chrome")
        logger.info("Running on %s", client.describe_device(driver))
        run_journey(driver)
        logger.info("PASS")
    finally:
        if driver is not None:
            session_id = driver.session_id
            try:
                driver.quit()
            except Exception as error:  # quit can fail if the hub already ended the session
                logger.warning("quit failed (device is still released): %s", error)
            logger.info("Session %s ended. Results: portal > Automation > Appium Testing > View Sessions", session_id)


if __name__ == "__main__":
    main()
