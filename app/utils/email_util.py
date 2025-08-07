from fastapi_mail import FastMail, MessageSchema, ConnectionConfig
from app.core.config import settings

conf = ConnectionConfig(
    MAIL_USERNAME=settings.MAIL_USERNAME,
    MAIL_PASSWORD=settings.MAIL_PASSWORD,
    MAIL_FROM=settings.MAIL_FROM,
    MAIL_PORT=settings.MAIL_PORT,
    MAIL_SERVER=settings.MAIL_SERVER,
    MAIL_STARTTLS=settings.MAIL_STARTTLS,
    MAIL_SSL_TLS=settings.MAIL_SSL_TLS,
    USE_CREDENTIALS=True,
    VALIDATE_CERTS=True
)

async def send_reset_password_email(email_to: str, reset_token: str):
    reset_url = f"http://localhost:8000/reset-password?token={reset_token}"

    html_content = f"""
    <p>Halo,</p>
    <p>Anda menerima email ini karena ada permintaan untuk mereset kata sandi akun Anda.</p>
    <p>Silakan klik link di bawah ini untuk melanjutkan:</p>
    <p><a href="{reset_url}">{reset_url}</a></p>
    <p>Jika Anda tidak merasa melakukan permintaan ini, abaikan saja email ini.</p>
    <p>Terima kasih.</p>
    """

    message = MessageSchema(
        subject="Reset Kata Sandi Anda",
        recipients=[email_to],
        body=html_content,
        subtype="html"
    )

    fm = FastMail(conf)
    await fm.send_message(message)