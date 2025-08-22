import time
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait


def wait_dom_ready(drv, timeout=20):
    WebDriverWait(drv, timeout).until(lambda d: d.execute_script(
        "return document.readyState") == "complete")


def aceitar_cookies(driver, timeout: int = 15) -> bool:
    """
    Aceita o banner de cookies (AdOpt) para liberar a interação no site.
    Tenta no DOM principal e também dentro de iframes visíveis.
    """
    try:
        def _try_click() -> bool:
            candidatos = [
                (By.ID, "adopt-accept-all-button"),
                (By.XPATH,
                 "//button[contains(@id,'adopt-accept-all-button')]"),
                (By.XPATH,
                 "//button[contains(., 'Aceitar') or contains(., 'Accept')]"),
                (By.CSS_SELECTOR, "button#adopt-accept-all-button, .adopt-accept-all-button"),
            ]
            for by, sel in candidatos:
                try:
                    btns = driver.find_elements(by, sel)
                    for btn in btns:
                        if btn.is_displayed() and btn.is_enabled():
                            btn.click()
                            return True
                except Exception:
                    continue
            return False

        end = time.time() + timeout
        while time.time() < end:
            if _try_click():
                time.sleep(0.3)
                return True
            time.sleep(0.3)

        iframes = driver.find_elements(By.TAG_NAME, "iframe")
        for frame in iframes:
            try:
                if not frame.is_displayed():
                    continue
                driver.switch_to.frame(frame)
                if _try_click():
                    driver.switch_to.default_content()
                    time.sleep(0.3)
                    return True
            except Exception:
                driver.switch_to.default_content()
                continue
            finally:
                try:
                    driver.switch_to.default_content()
                except Exception:
                    pass
        return False
    except Exception:
        return False
