import sys, smtplib, ssl
sys.path.insert(0, "E:\\WorkSpace\\OpenCodeFiles\\blog")
from app.mail import load_settings

settings = load_settings()
print("Settings:")
for k in ("host", "port", "user", "from_email", "use_tls"):
    print(f"  {k}: {settings.get(k)}")

host = settings["host"]
port = settings["port"]
user = settings["user"]
password = settings["password"]
from_email = settings["from_email"]

try:
    print(f"\nConnecting to {host}:{port}...")
    smtp = smtplib.SMTP(host, port, timeout=5)
    smtp.ehlo()
    smtp.starttls(context=ssl.create_default_context())
    smtp.ehlo()
    print("  TLS OK")
    smtp.login(user, password)
    print("  LOGIN OK!")

    from email.mime.text import MIMEText
    msg = MIMEText("SMTP 测试成功！明远小馆邮件推送功能已就绪。", "plain", "utf-8")
    msg["Subject"] = "明远小馆 SMTP 测试"
    msg["From"] = f"明远小馆 <{from_email}>"
    msg["To"] = from_email
    smtp.sendmail(from_email, [from_email], msg.as_string())
    print("  SEND OK! 请检查QQ邮箱收件箱。")
    smtp.quit()
    print("\nSMTP 配置正确，邮件推送功能可以正常使用。")

except smtplib.SMTPAuthenticationError as e:
    print(f"  AUTH FAILED: {e}")
    print("  授权码不正确，请重新获取。")
except Exception as e:
    print(f"  ERROR: {type(e).__name__}: {e}")
