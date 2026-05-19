import requests
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.conf import settings
from .services import TelegramSMSService

def send_sms_logic(phone, message):
    """
    Wrapper logic for sending SMS. 
    Now uses the Telegram bridge to bypass restrictions.
    """
    service = TelegramSMSService()
    success, result = service.send_sms_request(phone, message)
    
    if success:
        return 200, result
    else:
        # Return 500 or appropriate status if the bridge fails
        return 500, {"error": result}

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
            return Response(
                {"status": "queued_via_telegram", "details": response_data}, 
                status=status.HTTP_200_OK
            )
        else:
            return Response(
                {"error": "Failed to queue SMS via Telegram bridge", "details": response_data},
                status=status_code
            )

class TelegramWebhookView(APIView):
    def post(self, request):
        update = request.data
        
        if "message" in update:
            chat_id = update["message"]["chat"]["id"]
            text = update["message"].get("text", "")

            phone = None
            sms_text = None

            # 1. Try to parse as JSON (for PythonAnywhere bridge)
            try:
                import json
                data = json.loads(text)
                phone = data.get("phone")
                sms_text = data.get("message")
            except:
                # 2. Fallback to manual format: "phone message"
                parts = text.split(" ", 1)
                if len(parts) == 2:
                    phone, sms_text = parts

            if phone and sms_text:
                # Use the existing SMS logic (which now points to the bridge or direct API)
                # For Render, you might want this to call the REAL SMS API directly
                # Let's use a helper that calls the external API
                status_code, sms_response = self.call_external_sms_api(phone, sms_text)
                
                if status_code == 200:
                    reply = f"✅ SMS yuborildi: {phone}"
                else:
                    reply = f"❌ Xatolik: {sms_response.get('error', 'Noma\'lum')}"
            else:
                reply = "⚠️ Format xato. JSON yoki 'phone message' ishlating."

            # Reply to Telegram
            bot_token = getattr(settings, 'TELEGRAM_BOT_TOKEN', None)
            if bot_token:
                requests.post(f"https://api.telegram.org/bot{bot_token}/sendMessage", json={
                    "chat_id": chat_id,
                    "text": reply
                })

        return Response({"status": "ok"}, status=status.HTTP_200_OK)

    def call_external_sms_api(self, phone, message):
        """Haqiqiy devsms.uz API-siga so'rov yuborish (Faqat Render/VPS-da ishlaydi)"""
        # Raqamdan '+' belgisini olib tashlash
        clean_phone = str(phone).replace('+', '').strip()
        
        url = "https://devsms.uz/api/send_sms.php"
        token = settings.SMS_SERVICE_TOKEN
        headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
        payload = {"phone": clean_phone, "message": message}
        try:
            res = requests.post(url, json=payload, headers=headers, timeout=10)
            return res.status_code, res.json()
        except Exception as e:
            return 500, {"error": str(e)}
