import os
import time
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from utils.dom import wait_dom_ready, aceitar_cookies
from config import LOGIN_EMAIL


class Auth:
    def __init__(self, driver):
        self.driver = driver

    # ---------- Ações específicas do site ----------
    def abrir_menu_e_clicar_entrar(self) -> bool:
        wait_dom_ready(self.driver)
        entrar_selectors = [
            (By.CSS_SELECTOR, "a[href='/login?returnUrl=']"),
            (By.XPATH,
             "//a[contains(@href,'/login') and contains(.,'Entrar')]"),
        ]
        for by, sel in entrar_selectors:
            els = self.driver.find_elements(by, sel)
            if els:
                try:
                    els[0].click()
                    return True
                except Exception:
                    pass

        gatilhos = [
            (By.CSS_SELECTOR,
             "a[href='/account'], .account, .nav-account, .usuario-cart"),
            (By.XPATH,
             "//a[contains(., 'Faça Login') or contains(., 'Minha conta')]"),
        ]
        for by, sel in gatilhos:
            els = self.driver.find_elements(by, sel)
            if els:
                try:
                    els[0].click()
                    time.sleep(0.6)
                    break
                except Exception:
                    continue

        for by, sel in entrar_selectors:
            els = self.driver.find_elements(by, sel)
            if els:
                try:
                    els[0].click()
                    return True
                except Exception:
                    continue
        return False

    def preencher_email_no_modal(self, email_login: str, timeout=25) -> bool:
        wait = WebDriverWait(self.driver, timeout)
        try:
            email_input = wait.until(
                EC.visibility_of_element_located((By.ID, "loginGnvEmail")))
            email_input.clear()
            email_input.send_keys(email_login)
        except TimeoutException:
            try:
                email_input = wait.until(EC.visibility_of_element_located(
                    (By.XPATH, "//div[contains(@class,'modal-dialog')]//input[@type='email']")))
                email_input.clear()
                email_input.send_keys(email_login)
            except TimeoutException:
                print("Não encontrei o campo de e-mail do modal.")
                return False

        botoes = [
            (By.XPATH,
             "//div[contains(@class,'modal-dialog')]//button[contains(., 'Entrar')]"),
            (By.CSS_SELECTOR, ".modal-dialog button.btn, .modal-dialog button"),
        ]
        for by, sel in botoes:
            try:
                time.sleep(1.0)
                btn = self.driver.find_element(by, sel)
                if btn.is_displayed() and btn.is_enabled():
                    btn.click()
                    time.sleep(0.8)
                    return True
            except NoSuchElementException:
                continue
            except Exception:
                continue
        print("Não encontrei botão 'Entrar' no modal de e-mail.")
        return False

    def aguardar_usuario_preencher_email_e_confirmar(self, timeout: int = 180) -> bool:
        print("\nDigite seu e-mail no modal e clique em 'Entrar'.")
        print(f"Tempo máximo: {timeout} segundos.\n")
        try:
            email_input = WebDriverWait(self.driver, 20).until(
                EC.visibility_of_element_located((By.ID, "loginGnvEmail"))
            )
        except TimeoutException:
            try:
                email_input = WebDriverWait(self.driver, 10).until(
                    EC.visibility_of_element_located(
                        (By.XPATH, "//div[contains(@class,'modal-dialog')]//input[@type='email']"))
                )
            except TimeoutException:
                print("Não encontrei o campo de e-mail para modo manual.")
                return False
        try:
            email_input.click()
        except Exception:
            pass

        end = time.time() + timeout
        while time.time() < end:
            try:
                if EC.invisibility_of_element_located((By.ID, "loginGnvEmail"))(self.driver):
                    return True
            except Exception:
                pass
            time.sleep(0.5)
        return False

    def clicar_receber_chave_por_email(self, timeout=30) -> bool:
        wait = WebDriverWait(self.driver, timeout)
        candidatos = [
            (By.XPATH,
             "//button[.//span[@data-i18n='vtexid.getEmailAccessToken']]"),
            (By.XPATH,
             "//button[contains(., 'Receber chave de acesso rápido por email')]"),
            (By.CSS_SELECTOR, ".modal-dialog .btn-success"),
        ]
        for by, sel in candidatos:
            try:
                btn = wait.until(EC.element_to_be_clickable((by, sel)))
                btn.click()
                time.sleep(0.8)
                return True
            except TimeoutException:
                continue
            except Exception:
                continue
        return False

    def estabilizar_modal_codigo(self, timeout: int = 10) -> None:
        t0 = time.time()
        while time.time() - t0 < timeout:
            try:
                if self.driver.find_elements(By.ID, "access-code"):
                    return
            except Exception:
                pass
            try:
                self.driver.execute_script("window.scrollTo(0, 0);")
            except Exception:
                pass
            try:
                size = self.driver.get_window_size()
                self.driver.set_window_size(size["width"], size["height"] + 1)
                self.driver.set_window_size(size["width"], size["height"])
            except Exception:
                pass
            time.sleep(0.3)

    def esperar_campo_codigo(self, timeout=60):
        wait = WebDriverWait(self.driver, timeout)
        candidatos = [
            (By.ID, "access-code"),
            (By.NAME, "accessCode"),
            (By.CSS_SELECTOR,
             "input[id*='access'][id*='code'], input[name*='access'][name*='code']"),
            (By.XPATH,
             "//div[contains(@class,'modal-dialog')]//input[@type='text' or @type='tel']"),
        ]
        for by, sel in candidatos:
            try:
                return wait.until(EC.visibility_of_element_located((by, sel)))
            except TimeoutException:
                continue
        return None

    def aguardar_usuario_inserir_codigo_e_confirmar(self, timeout=300) -> bool:
        print("\nAguarde: a janela para inserir o código foi aberta.")
        print("Digite o código no modal do site e clique no botão 'Entrar'.")
        print(f"Tempo máximo de espera: {timeout} segundos.\n")

        end = time.time() + timeout
        while time.time() < end:
            try:
                not_visible = EC.invisibility_of_element_located(
                    (By.ID, "access-code"))
                if not_visible(self.driver):
                    return True
            except Exception:
                pass
            time.sleep(0.5)
        return False

    # -------------------- Fluxo principal de login --------------------
    def login_por_email_code(self, base_url: str, max_wait_code_secs: int = 120):
        wait_dom_ready(self.driver)
        self.driver.get(base_url)
        wait_dom_ready(self.driver)

        aceitar_cookies(self.driver, timeout=15)

        login_email = os.getenv("LOGIN_EMAIL", LOGIN_EMAIL)
        if not login_email:
            raise RuntimeError("Defina LOGIN_EMAIL com o e-mail de acesso.")

        if not self.abrir_menu_e_clicar_entrar():
            print(
                "Não consegui clicar em 'Entrar' pelo menu; indo direto para /login ...")
            self.driver.get("https://www.fujiokadistribuidor.com.br/login")
            wait_dom_ready(self.driver)
            aceitar_cookies(self.driver, timeout=8)

        manual_email = os.getenv("MANUAL_EMAIL", "false").lower() == "true"
        if manual_email:
            if not self.aguardar_usuario_preencher_email_e_confirmar(timeout=180):
                raise TimeoutException(
                    "Tempo esgotado esperando você digitar o e-mail e confirmar no modal.")
        else:
            if not self.preencher_email_no_modal(login_email):
                raise RuntimeError(
                    "Não foi possível preencher o e-mail no modal de login.")

        if not self.clicar_receber_chave_por_email():
            print("Não encontrei o botão 'Receber chave de acesso rápido por email'. Continuando (talvez já tenha ido para o input de código).")

        self.estabilizar_modal_codigo(timeout=8)

        code_input = self.esperar_campo_codigo(timeout=60)
        if not code_input:
            raise TimeoutException(
                "Não apareceu o campo para inserir o código do e-mail.")
        try:
            code_input.click()
        except Exception:
            pass

        if not self.aguardar_usuario_inserir_codigo_e_confirmar(timeout=max_wait_code_secs):
            raise TimeoutException(
                "Tempo esgotado esperando você inserir o código e clicar em 'Entrar' no modal.")

        time.sleep(1.5)
        self.driver.get("https://www.fujiokadistribuidor.com.br/consumo")
        wait_dom_ready(self.driver)
