import os
import shutil
import tempfile
from selenium import webdriver
from selenium.common.exceptions import WebDriverException
from selenium.webdriver.firefox.options import Options as FirefoxOptions
from config import FIREFOX_PROFILE_PATH, FIREFOX_PREFS, FIREFOX_BIN_CANDIDATES


def clonar_perfil_firefox(origem: str) -> str | None:
    try:
        if not origem or not os.path.isdir(origem):
            return None
        base_tmp = tempfile.mkdtemp(prefix="ff_profile_")
        clone_dir = os.path.join(base_tmp, "profile")
        shutil.copytree(origem, clone_dir, dirs_exist_ok=True)
        return clone_dir
    except Exception as e:
        print(
            f"Aviso: falha ao clonar o perfil do Firefox: {e}. Prosseguindo sem perfil clonado.")
        return None


class Browser:
    def __init__(self, headless: bool = False):
        print("Iniciando o navegador (Firefox)...")
        options = FirefoxOptions()
        if headless:
            options.add_argument("--headless")

        # Preferências
        for k, v in FIREFOX_PREFS.items():
            options.set_preference(k, v)

        # Perfil clonado (evita lock/prefs)
        perfil_clonado = clonar_perfil_firefox(FIREFOX_PROFILE_PATH)
        if perfil_clonado:
            options.add_argument("-profile")
            options.add_argument(perfil_clonado)

        # Tenta iniciar
        self.driver = self._iniciar_firefox(options)

    def _iniciar_firefox(self, options: FirefoxOptions) -> webdriver.Firefox:
        try:
            return webdriver.Firefox(options=options)
        except WebDriverException as e:
            for caminho in FIREFOX_BIN_CANDIDATES:
                if os.path.exists(caminho):
                    options.binary_location = caminho
                    return webdriver.Firefox(options=options)
            print("Falha ao iniciar o Firefox com Selenium.")
            print(
                "Verifique se o Firefox e o geckodriver estão instalados e acessíveis no PATH.")
            print(f"Detalhes do erro original: {e}")
            raise

    def close(self):
        try:
            self.driver.quit()
        except Exception:
            pass
