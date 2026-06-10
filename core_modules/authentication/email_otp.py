import smtplib
import os
import random
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

# SMTP credentials are loaded from environment variables — never hardcode them.
# Set these before running (see README / .env.example):
#   SFS_SENDER_EMAIL    - the Gmail address used to send OTP emails
#   SFS_SENDER_PASSWORD - a Gmail App Password (NOT your account password)
SMTP_SERVER = os.environ.get("SFS_SMTP_SERVER", "smtp.gmail.com")
SMTP_PORT = int(os.environ.get("SFS_SMTP_PORT", "587"))
SENDER_EMAIL = os.environ.get("SFS_SENDER_EMAIL", "")
SENDER_PASSWORD = os.environ.get("SFS_SENDER_PASSWORD", "")

def generate_otp():
    """Generate a 6-digit OTP"""
    return str(random.randint(100000, 999999))

def send_otp_email(recipient_email, otp_code, username):
    """Send OTP via email"""
    try:
        # Create message
        msg = MIMEMultipart()
        msg['From'] = SENDER_EMAIL
        msg['To'] = recipient_email
        msg['Subject'] = "🔐 CryptoVault - Your Login OTP"
        
        # Email body
        body = f"""
Hello {username},

Your One-Time Password (OTP) for CryptoVault login is:

            {otp_code}

This code will expire in 5 minutes.

⚠️ Security Notice:
- Do not share this code with anyone
- CryptoVault will never ask for your OTP via phone or text

If you did not request this login, please secure your account immediately.

Best regards,
CryptoVault Security Team
        """
        
        msg.attach(MIMEText(body, 'plain'))
        
        # Send email
        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
        server.starttls()
        server.login(SENDER_EMAIL, SENDER_PASSWORD)
        text = msg.as_string()
        server.sendmail(SENDER_EMAIL, recipient_email, text)
        server.quit()
        
        return True, f"OTP sent successfully to {recipient_email}"
    
    except Exception as e:
        return False, f"Failed to send email: {str(e)}"
