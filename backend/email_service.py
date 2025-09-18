import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
import os
import logging
from typing import Optional, List
from jinja2 import Template

logger = logging.getLogger(__name__)

class EmailService:
    def __init__(self):
        self.smtp_server = os.getenv("SMTP_SERVER", "smtp.gmail.com")
        self.smtp_port = int(os.getenv("SMTP_PORT", "587"))
        self.smtp_username = os.getenv("SMTP_USERNAME")
        self.smtp_password = os.getenv("SMTP_PASSWORD")
        self.from_email = self.smtp_username or "noreply@weaversnodes.com"
        
    def _create_connection(self):
        """Create SMTP connection."""
        if not self.smtp_username or not self.smtp_password:
            logger.warning("SMTP credentials not configured")
            return None
            
        try:
            server = smtplib.SMTP(self.smtp_server, self.smtp_port)
            server.starttls()
            server.login(self.smtp_username, self.smtp_password)
            return server
        except Exception as e:
            logger.error(f"Failed to create SMTP connection: {str(e)}")
            return None
    
    def send_welcome_email(self, to_email: str, user_name: str) -> bool:
        """Send welcome email to new user."""
        try:
            server = self._create_connection()
            if not server:
                return False
                
            subject = "Welcome to WeaversNodes! 🚀"
            
            html_template = """
            <!DOCTYPE html>
            <html>
            <head>
                <style>
                    body { font-family: 'Arial', sans-serif; background: #192633; color: #ffffff; margin: 0; padding: 20px; }
                    .container { max-width: 600px; margin: 0 auto; background: linear-gradient(135deg, #1a2a3a, #2a3a4a); border-radius: 20px; padding: 40px; border: 1px solid #57C3FF; }
                    .header { text-align: center; margin-bottom: 30px; }
                    .logo { font-size: 32px; font-weight: bold; background: linear-gradient(135deg, #57C3FF, #7851EC); -webkit-background-clip: text; -webkit-text-fill-color: transparent; }
                    .content { line-height: 1.6; }
                    .button { display: inline-block; background: linear-gradient(135deg, #57C3FF, #7851EC); color: white; padding: 15px 30px; text-decoration: none; border-radius: 10px; margin: 20px 0; }
                    .footer { text-align: center; margin-top: 30px; color: #6c757d; font-size: 14px; }
                </style>
            </head>
            <body>
                <div class="container">
                    <div class="header">
                        <div class="logo">WeaversNodes</div>
                        <h1>Welcome {{ user_name }}!</h1>
                    </div>
                    <div class="content">
                        <p>Thank you for joining WeaversNodes, the premier dashboard for managing your Pocket Network accounts!</p>
                        <p>With WeaversNodes, you can:</p>
                        <ul>
                            <li>📊 Monitor your POKT balances and rewards in real-time</li>
                            <li>🏦 Track staked amounts across all your accounts</li>
                            <li>📈 View detailed analytics and historical data</li>
                            <li>📄 Generate professional reports with our branding</li>
                            <li>⚡ Receive automated updates and notifications</li>
                        </ul>
                        <p>Get started by adding your first Pocket Network account and exploring your personalized dashboard.</p>
                        <div style="text-align: center;">
                            <a href="http://localhost:4001/dashboard" class="button">Go to Dashboard</a>
                        </div>
                    </div>
                    <div class="footer">
                        <p>Built with ❤️ for the Pocket Network community</p>
                        <p>WeaversNodes - Professional POKT Portfolio Management</p>
                    </div>
                </div>
            </body>
            </html>
            """
            
            template = Template(html_template)
            html_content = template.render(user_name=user_name)
            
            msg = MIMEMultipart("alternative")
            msg["Subject"] = subject
            msg["From"] = self.from_email
            msg["To"] = to_email
            
            html_part = MIMEText(html_content, "html")
            msg.attach(html_part)
            
            server.sendmail(self.from_email, to_email, msg.as_string())
            server.quit()
            
            logger.info(f"Welcome email sent to {to_email}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to send welcome email to {to_email}: {str(e)}")
            return False
    
    def send_password_reset_email(self, to_email: str, user_name: str, reset_token: str) -> bool:
        """Send password reset email."""
        try:
            server = self._create_connection()
            if not server:
                return False
                
            subject = "Reset Your WeaversNodes Password 🔐"
            reset_url = f"http://localhost:4001/reset-password?token={reset_token}"
            
            html_template = """
            <!DOCTYPE html>
            <html>
            <head>
                <style>
                    body { font-family: 'Arial', sans-serif; background: #192633; color: #ffffff; margin: 0; padding: 20px; }
                    .container { max-width: 600px; margin: 0 auto; background: linear-gradient(135deg, #1a2a3a, #2a3a4a); border-radius: 20px; padding: 40px; border: 1px solid #57C3FF; }
                    .header { text-align: center; margin-bottom: 30px; }
                    .logo { font-size: 32px; font-weight: bold; background: linear-gradient(135deg, #57C3FF, #7851EC); -webkit-background-clip: text; -webkit-text-fill-color: transparent; }
                    .content { line-height: 1.6; }
                    .button { display: inline-block; background: linear-gradient(135deg, #57C3FF, #7851EC); color: white; padding: 15px 30px; text-decoration: none; border-radius: 10px; margin: 20px 0; }
                    .warning { background: rgba(220, 53, 69, 0.1); border: 1px solid #dc3545; border-radius: 10px; padding: 15px; margin: 20px 0; }
                    .footer { text-align: center; margin-top: 30px; color: #6c757d; font-size: 14px; }
                </style>
            </head>
            <body>
                <div class="container">
                    <div class="header">
                        <div class="logo">WeaversNodes</div>
                        <h1>Password Reset Request</h1>
                    </div>
                    <div class="content">
                        <p>Hi {{ user_name }},</p>
                        <p>We received a request to reset your WeaversNodes password. Click the button below to create a new password:</p>
                        <div style="text-align: center;">
                            <a href="{{ reset_url }}" class="button">Reset Password</a>
                        </div>
                        <div class="warning">
                            <p><strong>⚠️ Security Notice:</strong></p>
                            <p>This link will expire in 1 hour for security purposes. If you didn't request this reset, please ignore this email.</p>
                        </div>
                        <p>If the button doesn't work, copy and paste this link into your browser:</p>
                        <p style="word-break: break-all; color: #57C3FF;">{{ reset_url }}</p>
                    </div>
                    <div class="footer">
                        <p>WeaversNodes Security Team</p>
                    </div>
                </div>
            </body>
            </html>
            """
            
            template = Template(html_template)
            html_content = template.render(user_name=user_name, reset_url=reset_url)
            
            msg = MIMEMultipart("alternative")
            msg["Subject"] = subject
            msg["From"] = self.from_email
            msg["To"] = to_email
            
            html_part = MIMEText(html_content, "html")
            msg.attach(html_part)
            
            server.sendmail(self.from_email, to_email, msg.as_string())
            server.quit()
            
            logger.info(f"Password reset email sent to {to_email}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to send password reset email to {to_email}: {str(e)}")
            return False
    
    def send_rewards_notification(self, to_email: str, user_name: str, rewards_data: dict) -> bool:
        """Send rewards notification email."""
        try:
            server = self._create_connection()
            if not server:
                return False
                
            subject = f"🎉 New POKT Rewards - {rewards_data.get('total_rewards', 0):.2f} POKT Earned!"
            
            html_template = """
            <!DOCTYPE html>
            <html>
            <head>
                <style>
                    body { font-family: 'Arial', sans-serif; background: #192633; color: #ffffff; margin: 0; padding: 20px; }
                    .container { max-width: 600px; margin: 0 auto; background: linear-gradient(135deg, #1a2a3a, #2a3a4a); border-radius: 20px; padding: 40px; border: 1px solid #57C3FF; }
                    .header { text-align: center; margin-bottom: 30px; }
                    .logo { font-size: 32px; font-weight: bold; background: linear-gradient(135deg, #57C3FF, #7851EC); -webkit-background-clip: text; -webkit-text-fill-color: transparent; }
                    .content { line-height: 1.6; }
                    .rewards-box { background: linear-gradient(135deg, rgba(87, 195, 255, 0.1), rgba(120, 81, 236, 0.1)); border: 1px solid #57C3FF; border-radius: 15px; padding: 20px; margin: 20px 0; text-align: center; }
                    .reward-amount { font-size: 36px; font-weight: bold; color: #57C3FF; }
                    .button { display: inline-block; background: linear-gradient(135deg, #57C3FF, #7851EC); color: white; padding: 15px 30px; text-decoration: none; border-radius: 10px; margin: 20px 0; }
                    .footer { text-align: center; margin-top: 30px; color: #6c757d; font-size: 14px; }
                </style>
            </head>
            <body>
                <div class="container">
                    <div class="header">
                        <div class="logo">WeaversNodes</div>
                        <h1>🎉 Rewards Update!</h1>
                    </div>
                    <div class="content">
                        <p>Great news {{ user_name }}!</p>
                        <p>Your Pocket Network accounts have earned new rewards:</p>
                        <div class="rewards-box">
                            <div class="reward-amount">{{ total_rewards }} POKT</div>
                            <p>Total Daily Rewards</p>
                            {% if usd_value %}
                            <p style="color: #28a745; font-size: 18px;">≈ ${{ usd_value }} USD</p>
                            {% endif %}
                        </div>
                        <p>View your complete dashboard to see detailed breakdowns by account and track your performance over time.</p>
                        <div style="text-align: center;">
                            <a href="http://localhost:4001/dashboard" class="button">View Dashboard</a>
                        </div>
                    </div>
                    <div class="footer">
                        <p>Keep staking, keep earning! 🚀</p>
                        <p>WeaversNodes - Your POKT Portfolio Companion</p>
                    </div>
                </div>
            </body>
            </html>
            """
            
            template = Template(html_template)
            html_content = template.render(
                user_name=user_name,
                total_rewards=rewards_data.get('total_rewards', 0),
                usd_value=rewards_data.get('usd_value')
            )
            
            msg = MIMEMultipart("alternative")
            msg["Subject"] = subject
            msg["From"] = self.from_email
            msg["To"] = to_email
            
            html_part = MIMEText(html_content, "html")
            msg.attach(html_part)
            
            server.sendmail(self.from_email, to_email, msg.as_string())
            server.quit()
            
            logger.info(f"Rewards notification sent to {to_email}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to send rewards notification to {to_email}: {str(e)}")
            return False

# Global email service instance
email_service = EmailService()


