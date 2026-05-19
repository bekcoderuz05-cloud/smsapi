from django.test import TestCase
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient
from unittest.mock import patch
import json

class TelegramWebhookTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.url = reverse('telegram_webhook')

    @patch('sms_app.views.send_sms_logic')
    @patch('requests.post')
    def test_telegram_webhook_success(self, mock_requests_post, mock_send_sms):
        # Mock SMS logic to return success
        mock_send_sms.return_value = (200, {"status": "success"})
        
        data = {
            "update_id": 1,
            "message": {
                "chat": {"id": 12345},
                "text": "998901234567 Hello"
            }
        }
        
        response = self.client.post(self.url, data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        mock_send_sms.assert_called_once_with("998901234567", "Hello")

    @patch('sms_app.views.send_sms_logic')
    def test_telegram_webhook_invalid_format(self, mock_send_sms):
        data = {
            "update_id": 2,
            "message": {
                "chat": {"id": 12345},
                "text": "invalidformat"
            }
        }
        
        response = self.client.post(self.url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        # SMS should not be called
        mock_send_sms.assert_not_called()
