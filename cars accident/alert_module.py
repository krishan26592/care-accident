import logging
from twilio.rest import Client
import smtplib
from email.mime.text import MIMEText

logger = logging.getLogger(__name__)

class AlertManager:
    """
    Manages sending alerts via SMS, email, and mock calls.
    """

    def __init__(self, emergency_contacts, alert_email=None):
        self.emergency_contacts = emergency_contacts
        self.alert_email = alert_email
        # Twilio placeholders
        self.twilio_sid = 'your_account_sid_here'
        self.twilio_token = 'your_auth_token_here'
        self.twilio_from = '+1234567890'

    def generate_maps_link(self, lat, lon):
        return f"https://www.google.com/maps?q={lat},{lon}"

    def send_sms_alerts(self, alert_data):
        try:
            client = Client(self.twilio_sid, self.twilio_token)
            message = f"Emergency: Vehicle crash at {alert_data['maps_link']}"
            for contact in self.emergency_contacts:
                client.messages.create(body=message, from_=self.twilio_from, to=contact)
                logger.info(f"SMS sent to {contact}")
        except Exception as e:
            logger.error(f"Failed to send SMS: {e}")

    def send_email_alert(self, alert_data):
        if not self.alert_email:
            return
        try:
            msg = MIMEText(f"Emergency alert: {alert_data}")
            msg['Subject'] = 'Vehicle Crash Alert'
            msg['From'] = 'alert@example.com'
            msg['To'] = self.alert_email

            # This is a placeholder; in real use, configure SMTP
            # server = smtplib.SMTP('smtp.example.com')
            # server.login('user', 'pass')
            # server.sendmail('alert@example.com', self.alert_email, msg.as_string())
            # server.quit()
            logger.info(f"Email alert sent to {self.alert_email}")
        except Exception as e:
            logger.error(f"Failed to send email: {e}")

    def mock_emergency_call(self, location):
        print("Emergency Call Initialized")
        logger.info("Mock emergency call initiated")