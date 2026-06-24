import smtplib, json, os, ssl, traceback
from email.header import Header
from email.utils import formataddr
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

_SETTINGS_FILE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "smtp_settings.json")

DEFAULT_SETTINGS = {
    "host": "",
    "port": 587,
    "user": "",
    "password": "",
    "from_name": "明远小馆",
    "from_email": "",
    "use_tls": True,
}


def load_settings() -> dict:
    if os.path.exists(_SETTINGS_FILE):
        with open(_SETTINGS_FILE, "r", encoding="utf-8") as f:
            return {**DEFAULT_SETTINGS, **json.load(f)}
    return dict(DEFAULT_SETTINGS)


def save_settings(data: dict):
    with open(_SETTINGS_FILE, "w", encoding="utf-8") as f:
        json.dump({k: v for k, v in data.items() if k in DEFAULT_SETTINGS}, f, ensure_ascii=False, indent=2)


def is_configured() -> bool:
    s = load_settings()
    return bool(s.get("host") and s.get("user") and s.get("from_email"))


def _connect_smtp(settings: dict):
    """Connect and login to SMTP, return smtp object."""
    smtp = smtplib.SMTP(settings["host"], settings["port"], timeout=10)
    if settings.get("use_tls", True):
        smtp.ehlo()
        smtp.starttls(context=ssl.create_default_context())
        smtp.ehlo()
    smtp.login(settings["user"], settings["password"])
    return smtp


def send_test_email() -> tuple[bool, str]:
    """Send a test email to self. Returns (success, message)."""
    settings = load_settings()
    if not is_configured():
        return False, "SMTP not configured"
    try:
        smtp = _connect_smtp(settings)
        body = "SMTP 测试成功！明远小馆的邮件推送功能已就绪。"
        msg = MIMEText(body, "plain", "utf-8")
        msg["Subject"] = Header("明远小馆 SMTP 测试", "utf-8")
        msg["From"] = formataddr((str(Header(settings["from_name"], "utf-8")), settings["from_email"]))
        msg["To"] = settings["from_email"]
        smtp.sendmail(settings["from_email"], [settings["from_email"]], msg.as_string())
        smtp.quit()
        return True, "测试邮件已发送，请检查收件箱（留意垃圾邮件）"
    except smtplib.SMTPAuthenticationError as e:
        return False, f"认证失败：{e}"
    except smtplib.SMTPException as e:
        return False, f"SMTP 错误：{e}"
    except OSError as e:
        return False, f"连接失败（{settings['host']}:{settings['port']}）：{e}"
    except Exception as e:
        return False, f"未知错误：{e}"


def send_newsletter(subject: str, html_content: str, to_emails: list[str]) -> tuple[bool, str, int]:
    """Send newsletter to a list of emails. Returns (success, message, sent_count)."""
    settings = load_settings()
    if not settings["host"] or not settings["user"] or not settings["from_email"]:
        return False, "SMTP not configured", 0
    if not to_emails:
        return False, "No recipients", 0

    errors = []
    sent = 0
    try:
        smtp = _connect_smtp(settings)
        for email in to_emails:
            try:
                msg = MIMEText(html_content, "html", "utf-8")
                msg["Subject"] = Header(subject, "utf-8")
                msg["From"] = formataddr((str(Header(settings["from_name"], "utf-8")), settings["from_email"]))
                msg["To"] = email
                smtp.sendmail(settings["from_email"], [email], msg.as_string())
                sent += 1
            except smtplib.SMTPRecipientsRefused as e:
                errors.append(f"{email}: 收件人拒绝")
            except smtplib.SMTPSenderRefused as e:
                errors.append(f"{email}: 发件人拒绝（{settings['from_email']} 未被授权）")
            except smtplib.SMTPDataError as e:
                errors.append(f"{email}: 内容被拒")
            except Exception as e:
                errors.append(f"{email}: {e}")
        smtp.quit()
        msg = f"已发送 {sent}/{len(to_emails)}"
        if errors:
            msg += " | 失败: " + "; ".join(errors[:3])
        return True, msg, sent
    except smtplib.SMTPAuthenticationError as e:
        return False, f"认证失败：{e}", sent
    except smtplib.SMTPException as e:
        return False, f"SMTP 错误：{e}", sent
    except OSError as e:
        return False, f"连接失败（{settings['host']}:{settings['port']}）：{e}", sent
    except Exception as e:
        return False, f"未知错误：{traceback.format_exc()}", sent
