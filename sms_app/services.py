import requests
import json
import logging
from django.conf import settings

logger = logging.getLogger(__name__)

class TelegramSMSService:
    """
    Service to send SMS requests to a Telegram bridge to bypass 
    PythonAnywhere free tier restrictions.
    """
    
    def __init__(self):
        self.bot_token = getattr(settings, 'TELEGRAM_BOT_TOKEN', None)
        self.chat_id = getattr(settings, 'TELEGRAM_SMS_CHAT_ID', None)
        self.timeout = getattr(settings, 'TELEGRAM_REQUEST_TIMEOUT', 10)
        
        if not self.bot_token or not self.chat_id:
            logger.error("TELEGRAM_BOT_TOKEN or TELEGRAM_SMS_CHAT_ID is not configured in settings.")

    def send_sms_request(self, phone, message):
        """
        Sends a JSON payload to a specific Telegram chat.
        """
        if not self.bot_token or not self.chat_id:
            return False, "Configuration error: Bot token or Chat ID missing."

        url = f"https://api.telegram.org/bot{self.bot_token}/sendMessage"
        
        payload = {
            "phone": phone,
            "message": message
        }
        
        telegram_data = {
            "chat_id": self.chat_id,
            "text": json.dumps(payload, indent=2)
        }

        try:
            logger.info(f"Sending SMS request via Telegram bridge for phone: {phone}")
            response = requests.post(
                url, 
                json=telegram_data, 
                timeout=self.timeout
            )
            
            if response.status_code == 200:
                logger.info(f"Successfully sent Telegram bridge request for {phone}")
                return True, response.json()
            else:
                error_msg = f"Telegram API error: {response.status_code} - {response.text}"
                logger.error(error_msg)
                return False, error_msg
                
        except requests.exceptions.Timeout:
            logger.error(f"Timeout while sending request to Telegram for {phone}")
            return False, "Request timed out."
        except Exception as e:
            logger.error(f"Unexpected error in TelegramSMSService: {str(e)}")
            return False, str(e)
