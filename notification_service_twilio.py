import os
from dotenv import load_dotenv
from typing import Optional
import json

load_dotenv()

# Twilio credentials for WhatsApp
TWILIO_ACCOUNT_SID = os.getenv('TWILIO_ACCOUNT_SID', '')
TWILIO_AUTH_TOKEN = os.getenv('TWILIO_AUTH_TOKEN', '')
TWILIO_WHATSAPP_NUMBER = os.getenv('TWILIO_WHATSAPP_NUMBER', '')




# (Email via SendGrid removed — this module now sends WhatsApp only)


def _sanitize_phone(number: str) -> str:
    if not number:
        return ''
    n = str(number).strip()
    for ch in [' ', '-', '(', ')']:
        n = n.replace(ch, '')
    if n.startswith('whatsapp:'):
        n = n.split('whatsapp:')[-1]
    if not n.startswith('+'):
        n = '+' + n
    return n


def send_whatsapp_message(phone_number: str, person_name: str, detected_time: Optional[str] = None, content_sid: Optional[str] = None, content_variables: Optional[dict] = None) -> bool:
    try:
        from twilio.rest import Client
    except Exception as e:
        print('twilio package not installed:', e)
        return False

    if not TWILIO_ACCOUNT_SID or not TWILIO_AUTH_TOKEN or not TWILIO_WHATSAPP_NUMBER:
        print('Twilio WhatsApp credentials not configured. Skipping WhatsApp.')
        return False

    client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)

    to_num = _sanitize_phone(phone_number)
    from_num = _sanitize_phone(TWILIO_WHATSAPP_NUMBER)

    if not to_num:
        print('Invalid recipient phone number for WhatsApp.')
        return False

    # If a Twilio Content SID is provided, use the template-based sending API
    try:
        if content_sid:
            # Twilio's python client accepts content_sid and content_variables (as JSON string)
            params = {
                'from_': f'whatsapp:{from_num}',
                'to': f'whatsapp:{to_num}',
                'content_sid': content_sid,
            }
            if content_variables is not None:
                # If caller passed a dict, convert to JSON string. If already a string, use as-is.
                if isinstance(content_variables, dict):
                    try:
                        params['content_variables'] = json.dumps(content_variables)
                    except Exception:
                        # fallback to str()
                        params['content_variables'] = str(content_variables)
                else:
                    params['content_variables'] = str(content_variables)

            msg = client.messages.create(**params)
        else:
            body = f"Person detected: {person_name}\nTime: {detected_time or 'Just now'}"
            msg = client.messages.create(
                from_=f'whatsapp:{from_num}',
                to=f'whatsapp:{to_num}',
                body=body
            )

        print('WhatsApp sent, SID:', getattr(msg, 'sid', None))
        return True
    except Exception as e:
        print('Error sending WhatsApp message:', repr(e))
        return False