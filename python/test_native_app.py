"""Native app smoke test: upload an .apk or .ipa, start a session with it, check it opened.

Needs MOZARK_APP_FILE in .env, next to your credential. The platform follows the file:
.apk runs on Android, .ipa on iOS. An .ipa is re-signed by Mozark after the upload;
`upload_app` waits until it is re-signed (docs/apps-and-file-management.md). The session
installs the app through `appium:app = mzfile://<fileId>`. The test checks that the
session starts and the app answers; add your own steps after that.

Run: python test_native_app.py
"""

import logging
import os
import sys

from mozark_client import MozarkClient

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("native_app")

PLATFORM_BY_SUFFIX = {".apk": "android", ".ipa": "ios"}


def main() -> None:
    app_file = os.environ.get("MOZARK_APP_FILE")
    if not app_file:
        sys.exit("Set MOZARK_APP_FILE in .env to the path of your .apk or .ipa.")
    platform = PLATFORM_BY_SUFFIX.get(os.path.splitext(app_file)[1].lower())
    if platform is None:
        sys.exit("MOZARK_APP_FILE must be an .apk (Android) or an .ipa (iOS).")

    client = MozarkClient()
    file_id = client.upload_app(app_file)

    driver = None
    try:
        driver = client.start_session(platform, app_file_id=file_id)
        logger.info("Running on %s", client.describe_device(driver))
        if platform == "android":
            package = driver.current_package
            logger.info("Foreground package: %s", package)
            assert package, "Android reported no foreground package"
        else:
            source = driver.page_source
            assert source, "iOS returned an empty page source"
            logger.info("Page source read (%d characters)", len(source))
        driver.get_screenshot_as_file("native_app.png")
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
