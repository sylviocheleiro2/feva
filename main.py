from browser import Browser
from auth import Auth
from config import URL_FUJIOKA, KEEP_BROWSER_SECONDS


def main():
    # Abra com headless=False para ver a janela
    browser = Browser(headless=False)
    driver = browser.driver

    try:
        auth = Auth(driver)
        print(
            f"Navegando para (com login por código via e-mail): {URL_FUJIOKA}")
        auth.login_por_email_code(URL_FUJIOKA, max_wait_code_secs=150)
        print("Login concluído. Pronto para continuar a lógica.")
    except Exception as e:
        print(f"Falha no fluxo de login: {e}")
    finally:
        print(
            f"Manterei o navegador aberto por {KEEP_BROWSER_SECONDS} segundos...")
        import time
        try:
            time.sleep(KEEP_BROWSER_SECONDS)
        finally:
            browser.close()
            print("Navegador fechado. Script finalizado.")


if __name__ == "__main__":
    main()
