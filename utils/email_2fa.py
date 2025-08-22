import os
import re
import imaplib
import email
from datetime import datetime, timedelta, timezone


def fetch_email_code() -> str | None:
    """
    Lê o e-mail via IMAP e extrai o código (por padrão, 6 dígitos).
    Env vars:
      IMAP_HOST (default imap.gmail.com)
      IMAP_USER (default usefeva.acessorios@gmail.com)
      IMAP_PASS (senha de app - obrigatório)
      IMAP_FOLDER (default INBOX)
      IMAP_SINCE_MINUTES (default 15)
      TWO_FA_SENDER_FILTER (opcional)
      TWO_FA_CODE_REGEX (default r"\\b(\\d{6})\\b")
    """
    host = os.getenv("IMAP_HOST", "imap.gmail.com")
    user = os.getenv("IMAP_USER", "usefeva.acessorios@gmail.com")
    pwd = os.getenv("IMAP_PASS")
    folder = os.getenv("IMAP_FOLDER", "INBOX")
    since_minutes = int(os.getenv("IMAP_SINCE_MINUTES", "15"))
    sender_filter = os.getenv("TWO_FA_SENDER_FILTER", "")
    code_pattern = os.getenv("TWO_FA_CODE_REGEX", r"\b(\d{6})\b")

    if not all([host, user, pwd]):
        print("IMAP não configurado (IMAP_HOST/IMAP_USER/IMAP_PASS).")
        return None

    try:
        mail = imaplib.IMAP4_SSL(host)
        mail.login(user, pwd)
        mail.select(folder)

        since_date = (datetime.now(timezone.utc) -
                      timedelta(minutes=since_minutes)).strftime("%d-%b-%Y")
        status, data = mail.search(None, f'(SINCE "{since_date}")')
        if status != "OK":
            print("Falha ao buscar e-mails IMAP.")
            return None

        ids = data[0].split()
        for msg_id in reversed(ids[-80:]):
            status, msg_data = mail.fetch(msg_id, "(RFC822)")
            if status != "OK":
                continue
            msg = email.message_from_bytes(msg_data[0][1])
            from_ = msg.get("From", "")

            if sender_filter and sender_filter.lower() not in from_.lower():
                continue

            body_text = ""
            if msg.is_multipart():
                for part in msg.walk():
                    ctype = part.get_content_type()
                    disp = part.get("Content-Disposition", "")
                    if ctype in ("text/plain", "text/html") and "attachment" not in (disp or ""):
                        charset = part.get_content_charset() or "utf-8"
                        try:
                            body_text += part.get_payload(decode=True).decode(
                                charset, errors="ignore") + "\n"
                        except Exception:
                            continue
            else:
                charset = msg.get_content_charset() or "utf-8"
                try:
                    body_text = msg.get_payload(decode=True).decode(
                        charset, errors="ignore")
                except Exception:
                    pass

            m = re.search(code_pattern, body_text)
            if m:
                return m.group(1)
        return None
    except Exception as e:
        print(f"Erro ao ler IMAP: {e}")
        return None


def get_code_manual() -> str:
    """
    Modo manual: pede para o usuário colar o código recebido por e-mail no console.
    """
    print("\n========== Código 2FA ==========")
    print("Cole aqui o código recebido por e-mail e pressione Enter:")
    while True:
        code = input("> ").strip()
        if code:
            only_digits = re.sub(r"\D", "", code)
            if len(only_digits) == 6:
                return only_digits
            return code
