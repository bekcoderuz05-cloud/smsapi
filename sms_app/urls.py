from django.urls import path
from .views import SendSMSView, TelegramWebhookView

urlpatterns = [
    path('send-sms/', SendSMSView.as_view(), name='send_sms'),
    path('telegram-webhook/', TelegramWebhookView.as_view(), name='telegram_webhook'),
]
