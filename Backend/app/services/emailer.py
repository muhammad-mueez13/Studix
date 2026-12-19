import smtplib
from email.message import EmailMessage
from app.config import settings

def send_reset_email(to_email: str, token: str) -> bool:
    if not (settings.smtp_host and settings.smtp_from):
        return False
    msg = EmailMessage()
    msg["Subject"] = "Reset your Studix password"
    msg["From"] = settings.smtp_from
    msg["To"] = to_email
    msg.set_content(
        "We received a request to reset your Studix password.\n\n"
        f"Your password reset token is:\n{token}\n\n"
        f"It expires in {settings.reset_token_expire_minutes} minutes. "
        "If you did not request this, you can ignore this email."
    )
    with smtplib.SMTP(settings.smtp_host, settings.smtp_port, timeout=15) as server:
        if settings.smtp_use_tls:
            server.starttls()
        if settings.smtp_username:
            server.login(settings.smtp_username, settings.smtp_password)
        server.send_message(msg)
    return True
