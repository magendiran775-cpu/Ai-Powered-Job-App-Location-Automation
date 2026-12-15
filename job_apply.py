import logging
from pathlib import Path
from urllib.parse import quote_plus

import requests
from selenium import webdriver
from selenium.common.exceptions import TimeoutException, WebDriverException
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
from webdriver_manager.chrome import ChromeDriverManager

import config_store
from job_matcher import JobMatchError, match_job
from resume_reader import read_resume


BASE_DIR = Path(__file__).resolve().parent
LOG_PATH = Path(config_store.CONFIG_PATH).parent / "logs" / "vanmam.log"
LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
logging.basicConfig(
    filename=str(LOG_PATH),
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)
MAX_LISTINGS = 25


def send_telegram(config, message):
    token = config.get("telegram_token", "")
    chat_id = config.get("chat_id", "")
    if not token or not chat_id:
        return

    try:
        response = requests.post(
            f"https://api.telegram.org/bot{token}/sendMessage",
            data={"chat_id": chat_id, "text": message},
            timeout=15,
        )
        response.raise_for_status()
    except requests.RequestException as error:
        logger.error("Could not send Telegram notification: %s", type(error).__name__)
        print("Telegram notification failed. See the local log for details.")


def card_elements(driver):
    cards = driver.find_elements(By.CSS_SELECTOR, ".job-card-container")
    if not cards:
        cards = driver.find_elements(
            By.CSS_SELECTOR, ".job-card-list__entity-lockup"
        )
    return cards


def job_description(driver):
    selectors = (
        ".jobs-description__content",
        ".jobs-box__html-content",
        ".jobs-description-content__text",
    )
    for selector in selectors:
        elements = driver.find_elements(By.CSS_SELECTOR, selector)
        if elements and elements[0].text.strip():
            return elements[0].text.strip()
    return ""


def easy_apply_button(driver):
    buttons = driver.find_elements(
        By.CSS_SELECTOR,
        "button.jobs-apply-button, button[aria-label*='Easy Apply']",
    )
    for button in buttons:
        if "easy apply" in button.text.lower() or "easy apply" in (
            button.get_attribute("aria-label") or ""
        ).lower():
            return button
    return None


def start_driver():
    options = webdriver.ChromeOptions()
    return webdriver.Chrome(
        service=Service(ChromeDriverManager().install()),
        options=options,
    )


def parse_roles(value):
    return [role.strip() for role in value.split(",") if role.strip()]


def review_role(driver, role, config, resume_text):
    search_url = (
        "https://www.linkedin.com/jobs/search/?"
        f"keywords={quote_plus(role)}&f_AL=true"
    )
    driver.get(search_url)
    try:
        WebDriverWait(driver, 30).until(lambda browser: card_elements(browser))
    except TimeoutException:
        logger.info("No job listings loaded for role %s", role)
        print(f"No job listings loaded for: {role}")
        return 0, 0, False

    reviewed = 0
    confirmed = 0
    available = min(len(card_elements(driver)), MAX_LISTINGS)
    for index in range(available):
        cards = card_elements(driver)
        if index >= len(cards):
            break

        card = cards[index]
        driver.execute_script(
            "arguments[0].scrollIntoView({block: 'center'});", card
        )
        title = card.text.strip()
        try:
            card.click()
        except WebDriverException:
            logger.exception("Could not open listing %s for %s", index + 1, role)
            print("Could not open this listing; skipping it.")
            continue

        try:
            WebDriverWait(driver, 15).until(
                lambda browser: bool(job_description(browser))
                or bool(easy_apply_button(browser))
            )
        except TimeoutException:
            logger.warning("Listing %s did not load details for %s", index + 1, role)
            print("Job details did not load; skipping this listing.")
            continue

        description = job_description(driver)
        reviewed += 1
        print(f"\n--- {role}: listing {reviewed}/{available} ---\n{title}")

        if config.get("ai_consent"):
            try:
                summary = match_job(
                    resume_text,
                    description,
                    config.get("api_key", ""),
                    profile_context=(
                        f"Years of experience: {config.get('years', '')}; "
                        f"months: {config.get('months', '')}; "
                        f"profile links: {config.get('links', '')}"
                    ),
                )
                print(f"\nAI match:\n{summary}")
            except JobMatchError as error:
                logger.error("AI matching failed: %s", type(error).__name__)
                print(f"AI matching failed: {error}")
                answer = input("Skip this listing? [Y/n] ").strip().lower()
                if answer not in ("n", "no"):
                    continue

        answer = input(
            "\nOpen Easy Apply for your review? [y/N/q to quit] "
        ).strip().lower()
        if answer == "q":
            return reviewed, confirmed, True
        if answer not in ("y", "yes"):
            continue

        button = easy_apply_button(driver)
        if button is None:
            print("Easy Apply is unavailable for this listing.")
            continue

        try:
            button.click()
        except WebDriverException:
            logger.exception("Could not open Easy Apply for %s", role)
            print("Could not open Easy Apply; skipping this listing.")
            continue

        print(
            "Complete and review the application in Chrome. "
            "This assistant will not submit it for you."
        )
        result = input(
            "After your manual review, type 'submitted', 'skip', or 'q': "
        ).strip().lower()
        if result == "submitted":
            confirmed += 1
        elif result == "q":
            return reviewed, confirmed, True

        driver.get(search_url)
        WebDriverWait(driver, 30).until(lambda browser: card_elements(browser))

    return reviewed, confirmed, False


def run():
    config = config_store.load_config()
    roles = parse_roles(config.get("roles", ""))
    if not roles:
        raise ValueError("No target roles are configured. Run first_run.bat first.")

    resume_text = ""
    if config.get("ai_consent"):
        resume_text = read_resume(config.get("resume_path", ""))

    driver = start_driver()
    reviewed = 0
    confirmed = 0

    try:
        driver.maximize_window()
        driver.get("https://www.linkedin.com/login")
        try:
            WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.ID, "username"))
            )
            username = driver.find_element(By.ID, "username")
            password = driver.find_element(By.ID, "password")
            username.clear()
            username.send_keys(config.get("user_id", ""))
            password.clear()
            password.send_keys(config.get("password", ""))
            password.send_keys(Keys.ENTER)
        except TimeoutException:
            logger.info("Login form not shown; using the current browser session")

        input(
            "Complete any LinkedIn verification in Chrome, sign in if prompted, "
            "then press Enter here to search jobs."
        )
        for role in roles:
            role_reviewed, role_confirmed, should_quit = review_role(
                driver, role, config, resume_text
            )
            reviewed += role_reviewed
            confirmed += role_confirmed
            if should_quit:
                break

        message = (
            f"Job search finished. Listings reviewed: {reviewed}. "
            f"Applications you confirmed: {confirmed}."
        )
        logger.info(message)
        send_telegram(config, message)
        print(f"\n{message}")
    finally:
        driver.quit()


if __name__ == "__main__":
    try:
        run()
    except Exception:
        logger.exception("Job assistant stopped unexpectedly")
        print(f"Assistant stopped unexpectedly. Check the log at {LOG_PATH}.")
        raise
