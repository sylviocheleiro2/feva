import os

# URL alvo
URL_FUJIOKA = "https://www.fujiokadistribuidor.com.br/"

# Email para login (padrão: o mesmo do seu script)
LOGIN_EMAIL = os.getenv("LOGIN_EMAIL", "usefeva.acessorios@gmail.com")

# Modo manual para digitar o e-mail no modal (true/false)
MANUAL_EMAIL = os.getenv("MANUAL_EMAIL", "false").lower() == "true"

# Quantos segundos manter o browser aberto ao final
KEEP_BROWSER_SECONDS = int(os.getenv("KEEP_BROWSER_SECONDS", "30"))

# Caminho do perfil do Firefox (se quiser usar o seu perfil do Windows)
FIREFOX_PROFILE_PATH = os.getenv(
    "FIREFOX_PROFILE_PATH",
    r"C:\Users\Estagiário\AppData\Roaming\Mozilla\Firefox\Profiles\ogc0k1k.default-release"
)

# Preferências do Firefox (mantive as mesmas do seu código)
FIREFOX_PREFS = {
    "network.cookie.cookieBehavior": 0,
    "network.cookie.lifetimePolicy": 0,
    "privacy.trackingprotection.enabled": False,
    "privacy.trackingprotection.pbmode.enabled": False,
    "browser.contentblocking.category": "standard",
    "dom.security.https_only_mode": False,
}

# Locais comuns do binário do Firefox (fallback)
FIREFOX_BIN_CANDIDATES = [
    r"C:\Program Files\Mozilla Firefox\firefox.exe",
    r"C:\Program Files (x86)\Mozilla Firefox\firefox.exe",
]
