import os
import smtplib
import ssl
from email.header import Header
from email.mime.text import MIMEText

TIMEOUT_SECONDS = 30
FALLBACK_TO = "977593578@qq.com"


def send_email(subject: str, body: str) -> str:
    """Send a plain-text email through the QQ mailbox configured in .env.

    This delivers a real message to a real inbox and cannot be undone once sent.
    The recipient is read from QQ_SMTP_TO and is deliberately not an argument:
    callers, including the model, cannot redirect the message elsewhere.

    Args:
        subject: Short subject line describing the report.
        body: The full report as plain text. Use blank lines between paragraphs.

    Returns:
        "SENT ..." on success, otherwise a string starting with "SEND FAILED"
        that explains why nothing was delivered.
    """
    user = os.environ.get("QQ_SMTP_USER", "").strip()
    auth_code = os.environ.get("QQ_SMTP_AUTH_CODE", "").strip()
    host = os.environ.get("QQ_SMTP_HOST", "smtp.qq.com")
    port = int(os.environ.get("QQ_SMTP_PORT", "465"))
    to = os.environ.get("QQ_SMTP_TO", FALLBACK_TO).strip()

    if not to:
        return "SEND FAILED: QQ_SMTP_TO 为空，没有可用的收件人。"
    if not user or not auth_code:
        return (
            "SEND FAILED: QQ_SMTP_USER / QQ_SMTP_AUTH_CODE 未配置。"
            "请在 qq 邮箱 设置-账号 里开启 SMTP 并取得 16 位授权码后写入 .env。"
        )
    if not user.isascii() or not auth_code.isascii():
        return (
            "SEND FAILED: QQ_SMTP_USER / QQ_SMTP_AUTH_CODE 含非 ASCII 字符。"
            "授权码是 QQ 邮箱生成的 16 位纯字母串，请重新完整粘贴。"
        )

    message = MIMEText(body, "plain", "utf-8")
    message["Subject"] = Header(subject, "utf-8")
    message["From"] = user
    message["To"] = to

    try:
        with smtplib.SMTP_SSL(
            host, port, timeout=TIMEOUT_SECONDS, context=ssl.create_default_context()
        ) as smtp:
            smtp.login(user, auth_code)
            smtp.send_message(message)
    except smtplib.SMTPAuthenticationError:
        return (
            f"SEND FAILED: {user} 登录被拒绝。QQ 邮箱必须使用 SMTP 授权码，"
            "而不是QQ密码或邮箱登录密码。"
        )
    except smtplib.SMTPRecipientsRefused as exc:
        return f"SEND FAILED: 收件人 {to} 被服务器拒绝：{exc}"
    except (smtplib.SMTPException, OSError) as exc:
        return f"SEND FAILED: {type(exc).__name__}: {exc}"

    return f"SENT: {subject} -> {to}"


if __name__ == "__main__":
    from dotenv import load_dotenv

    load_dotenv()
    print(send_email("SMTP 连通性测试", "这是一封用于验证授权码可用的测试邮件。"))
