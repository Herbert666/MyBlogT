import sys, smtplib, ssl
from email.header import Header
from email.utils import formataddr
sys.path.insert(0, "E:\\WorkSpace\\OpenCodeFiles\\blog")
from app.mail import load_settings

settings = load_settings()
host = settings["host"]
port = settings["port"]
user = settings["user"]
password = settings["password"]
from_email = settings["from_email"]
from_name = settings["from_name"]

try:
    smtp = smtplib.SMTP(host, port, timeout=8)
    smtp.ehlo()
    smtp.starttls(context=ssl.create_default_context())
    smtp.ehlo()
    smtp.login(user, password)
    print("LOGIN OK")

    from email.mime.text import MIMEText
    msg = MIMEText("Test from Mingyuan's Nook", "plain", "utf-8")
    msg["Subject"] = Header("Direct SMTP Test", "utf-8")
    msg["From"] = formataddr((str(Header(from_name, "utf-8")), from_email))
    msg["To"] = from_email

    smtp.sendmail(from_email, [from_email], msg.as_string())
    print("SEND OK")
    smtp.quit()
except Exception as e:
    print(f"ERROR: {type(e).__name__}: {e}")
    import traceback
    traceback.print_exc()
