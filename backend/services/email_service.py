"""
Email Service
Send emails via SMTP (Ionos)
"""

import asyncio
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from config import settings
import random
import string


class EmailService:
    """Email sending service"""
    
    @staticmethod
    def generate_verification_code(length: int = 6) -> str:
        """Generate a random verification code"""
        return ''.join(random.choices(string.digits, k=length))
    
    @staticmethod
    def _send_email_sync(to_email: str, subject: str, html_body: str, text_body: str = None):
        """
        Synchronous email sending (runs in thread pool to avoid blocking event loop)
        
        Args:
            to_email: Recipient email address
            subject: Email subject
            html_body: HTML email body
            text_body: Plain text fallback (optional)
        """
        # Create message
        msg = MIMEMultipart('alternative')
        msg['From'] = f"{settings.smtp_from_name} <{settings.smtp_from_email}>"
        msg['To'] = to_email
        msg['Subject'] = subject
        
        # Add plain text part (fallback)
        if text_body:
            part1 = MIMEText(text_body, 'plain')
            msg.attach(part1)
        
        # Add HTML part
        part2 = MIMEText(html_body, 'html')
        msg.attach(part2)
        
        # Connect to SMTP server (blocking I/O)
        with smtplib.SMTP(settings.smtp_host, settings.smtp_port) as server:
            server.starttls()  # Enable TLS
            server.login(settings.smtp_user, settings.smtp_password)
            server.send_message(msg)
        
        return True
    
    @staticmethod
    async def send_email(to_email: str, subject: str, html_body: str, text_body: str = None):
        """
        Send an email via SMTP (non-blocking)
        
        Uses asyncio.to_thread() to run blocking SMTP operations in a thread pool,
        preventing the async event loop from being blocked.
        
        Args:
            to_email: Recipient email address
            subject: Email subject
            html_body: HTML email body
            text_body: Plain text fallback (optional)
        """
        try:
            # Run blocking SMTP in thread pool to avoid blocking event loop
            await asyncio.to_thread(
                EmailService._send_email_sync,
                to_email, subject, html_body, text_body
            )
            
            print(f"✅ Email sent successfully to {to_email}")
            return True
            
        except Exception as e:
            print(f"❌ Failed to send email to {to_email}: {e}")
            return False
    
    @staticmethod
    async def send_verification_email(to_email: str, username: str, verification_code: str):
        """Send verification code email"""
        subject = "Verify Your StarTrade Account"
        
        html_body = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <style>
                body {{
                    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                    margin: 0;
                    padding: 40px 20px;
                }}
                .container {{
                    max-width: 600px;
                    margin: 0 auto;
                    background: white;
                    border-radius: 16px;
                    overflow: hidden;
                    box-shadow: 0 20px 60px rgba(0,0,0,0.3);
                }}
                .header {{
                    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                    padding: 40px;
                    text-align: center;
                }}
                .header h1 {{
                    color: white;
                    margin: 0;
                    font-size: 32px;
                    font-weight: 700;
                }}
                .content {{
                    padding: 40px;
                }}
                .content h2 {{
                    color: #333;
                    margin-top: 0;
                    font-size: 24px;
                }}
                .content p {{
                    color: #666;
                    line-height: 1.6;
                    font-size: 16px;
                }}
                .code-box {{
                    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                    color: white;
                    font-size: 36px;
                    font-weight: bold;
                    letter-spacing: 8px;
                    padding: 30px;
                    text-align: center;
                    border-radius: 12px;
                    margin: 30px 0;
                    box-shadow: 0 10px 30px rgba(102, 126, 234, 0.3);
                }}
                .footer {{
                    background: #f8f9fa;
                    padding: 30px;
                    text-align: center;
                    color: #999;
                    font-size: 14px;
                }}
                .footer a {{
                    color: #667eea;
                    text-decoration: none;
                }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>🚀 StarTrade AI</h1>
                </div>
                <div class="content">
                    <h2>Welcome to StarTrade, {username}!</h2>
                    <p>Thank you for registering. To complete your account setup, please verify your email address using the code below:</p>
                    
                    <div class="code-box">
                        {verification_code}
                    </div>
                    
                    <p><strong>This code will expire in 15 minutes.</strong></p>
                    <p>If you didn't create an account with StarTrade, you can safely ignore this email.</p>
                </div>
                <div class="footer">
                    <p>Need help? Contact us at <a href="mailto:support@startrade.app">support@startrade.app</a></p>
                    <p>© 2025 StarTrade AI. All rights reserved.</p>
                </div>
            </div>
        </body>
        </html>
        """
        
        text_body = f"""
        Welcome to StarTrade, {username}!
        
        Your verification code is: {verification_code}
        
        This code will expire in 15 minutes.
        
        If you didn't create an account with StarTrade, you can safely ignore this email.
        
        Need help? Contact us at support@startrade.app
        © 2025 StarTrade AI. All rights reserved.
        """
        
        return await EmailService.send_email(to_email, subject, html_body, text_body)
    
    @staticmethod
    async def send_contact_form_email(name: str, email: str, subject: str, message: str):
        """Send contact form submission to admin"""
        admin_subject = f"New Contact Form Submission: {subject}"
        
        html_body = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <style>
                body {{ font-family: Arial, sans-serif; line-height: 1.6; }}
                .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
                .field {{ margin-bottom: 15px; }}
                .label {{ font-weight: bold; color: #333; }}
                .value {{ color: #666; }}
            </style>
        </head>
        <body>
            <div class="container">
                <h2>New Contact Form Submission</h2>
                <div class="field">
                    <div class="label">From:</div>
                    <div class="value">{name} ({email})</div>
                </div>
                <div class="field">
                    <div class="label">Subject:</div>
                    <div class="value">{subject}</div>
                </div>
                <div class="field">
                    <div class="label">Message:</div>
                    <div class="value">{message}</div>
                </div>
            </div>
        </body>
        </html>
        """
        
        text_body = f"""
        New Contact Form Submission
        
        From: {name} ({email})
        Subject: {subject}
        
        Message:
        {message}
        """
        
        # Send to admin email (configure in .env)
        admin_email = settings.smtp_user  # Or set a separate ADMIN_EMAIL in config
        return await EmailService.send_email(admin_email, admin_subject, html_body, text_body)


email_service = EmailService()

