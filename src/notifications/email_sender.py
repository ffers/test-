"""Email notification sender using SendGrid."""
import logging
from sendgrid import SendGridAPIClient
from sendgrid.helpers.mail import Mail, Email, To, Content
from src.config import config

logger = logging.getLogger(__name__)


class EmailSender:
    """Email notification sender."""

    def __init__(self):
        self.client = None
        if config.SENDGRID_API_KEY:
            self.client = SendGridAPIClient(config.SENDGRID_API_KEY)

    def send_listing_alert(self, to_email: str, listing_data: dict) -> bool:
        """
        Send listing alert via email.

        Args:
            to_email: Recipient email address
            listing_data: Listing information

        Returns:
            True if sent successfully, False otherwise
        """
        if not self.client:
            logger.warning("SendGrid not configured, skipping email")
            return False

        try:
            # Build email content
            subject = f"New Rental: {listing_data['title']}"

            html_content = f"""
            <html>
            <head>
                <style>
                    body {{ font-family: Arial, sans-serif; }}
                    .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
                    .header {{ background-color: #4CAF50; color: white; padding: 20px; text-align: center; }}
                    .content {{ background-color: #f9f9f9; padding: 20px; }}
                    .listing {{ background-color: white; padding: 15px; margin: 10px 0; border-radius: 5px; }}
                    .price {{ color: #4CAF50; font-size: 24px; font-weight: bold; }}
                    .button {{
                        background-color: #4CAF50;
                        color: white;
                        padding: 10px 20px;
                        text-decoration: none;
                        display: inline-block;
                        border-radius: 5px;
                        margin-top: 10px;
                    }}
                </style>
            </head>
            <body>
                <div class="container">
                    <div class="header">
                        <h1>🏠 New Rental Listing!</h1>
                    </div>
                    <div class="content">
                        <div class="listing">
                            <h2>{listing_data['title']}</h2>
                            <p><strong>📍 Location:</strong> {listing_data['city']}</p>
                            <p class="price">€{listing_data['price']}/month</p>
            """

            if listing_data.get('area'):
                html_content += f"<p><strong>📏 Area:</strong> {listing_data['area']}m²</p>"

            html_content += f"""
                            <p><strong>📱 Source:</strong> {listing_data['source'].title()}</p>
                            <a href="{listing_data['url']}" class="button">View Listing</a>
                        </div>
                        <p style="text-align: center; color: #666; font-size: 12px; margin-top: 20px;">
                            Rental Alert Bot NL - No more agent fees!
                        </p>
                    </div>
                </div>
            </body>
            </html>
            """

            # Create message
            message = Mail(
                from_email=Email(config.FROM_EMAIL),
                to_emails=To(to_email),
                subject=subject,
                html_content=Content("text/html", html_content)
            )

            # Send email
            response = self.client.send(message)

            if response.status_code in [200, 201, 202]:
                logger.info(f"Email sent to {to_email}")
                return True
            else:
                logger.error(f"Failed to send email: {response.status_code}")
                return False

        except Exception as e:
            logger.error(f"Error sending email to {to_email}: {e}")
            return False

    def send_trial_expiring_alert(self, to_email: str, hours_left: int) -> bool:
        """Send trial expiring notification."""
        if not self.client:
            return False

        try:
            subject = "Your trial is ending soon!"

            html_content = f"""
            <html>
            <body style="font-family: Arial, sans-serif;">
                <div style="max-width: 600px; margin: 0 auto; padding: 20px;">
                    <h2>⏰ Your trial ends in {hours_left} hours!</h2>
                    <p>Don't miss out on new rental listings without agents.</p>
                    <p>Subscribe now for just €{config.MONTHLY_PRICE_EUR}/month!</p>
                    <p>Use /subscribe in the bot to continue.</p>
                </div>
            </body>
            </html>
            """

            message = Mail(
                from_email=Email(config.FROM_EMAIL),
                to_emails=To(to_email),
                subject=subject,
                html_content=Content("text/html", html_content)
            )

            response = self.client.send(message)
            return response.status_code in [200, 201, 202]

        except Exception as e:
            logger.error(f"Error sending trial alert: {e}")
            return False


# Global email sender instance
email_sender = EmailSender()
