import requests
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.conf import settings

def send_sms_logic(phone, message):
    # External SMS service details
    url = "https://devsms.uz/api/send_sms.php"
    token = settings.SMS_SERVICE_TOKEN
    
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    
    payload = {
        "phone": phone,
        "message": message
    }

    try:
        response = requests.post(url, json=payload, headers=headers)
        return response.status_code, response.json()
    except Exception as e:
        return 500, {"error": str(e)}

class SendSMSView(APIView):
    def post(self, request):
        phone = request.data.get('phone')
        message = request.data.get('message')

        if not phone or not message:
            return Response(
                {"error": "Phone and message are required."},
                status=status.HTTP_400_BAD_REQUEST
            )

        status_code, response_data = send_sms_logic(phone, message)
        
        if status_code == 200:
            return Response(response_data, status=status.HTTP_200_OK)
        else:
            return Response(
                {"error": "Failed to send SMS", "details": response_data},
                status=status_code
            )

class TelegramWebhookView(APIView):
    def post(self, request):
        # Telegram sends updates as JSON
        update = request.data
        
        if "message" in update:
            chat_id = update["message"]["chat"]["id"]
            text = update["message"].get("text", "")

            # Assume format: "phone message" e.g. "998901234567 Hello"
            parts = text.split(" ", 1)
            if len(parts) == 2:
                phone, sms_text = parts
                status_code, sms_response = send_sms_logic(phone, sms_text)
                
                if status_code == 200:
                    reply = f"SMS muvaffaqiyatli yuborildi: {phone}"
                else:
                    reply = f"SMS yuborishda xatolik: {sms_response.get('error', 'Noma\'lum xato')}"
            else:
                reply = "Iltimos, formatni saqlang: '998901234567 xabar_matni'"

            # Send reply back to Telegram (Optional - requires BOT_TOKEN)
            bot_token = getattr(settings, 'TELEGRAM_BOT_TOKEN', None)
            if bot_token:
                tel_url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
                requests.post(tel_url, json={
                    "chat_id": chat_id,
                    "text": reply
                })

        return Response({"status": "ok"}, status=status.HTTP_200_OK)
