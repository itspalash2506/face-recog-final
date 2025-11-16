import os
from dotenv import load_dotenv
import resend
from datetime import datetime

load_dotenv()

# Resend configuration
resend_api_key = os.getenv('RESEND_API_KEY')
resend_from = "Palash <palash@resend.dev>"

# If resend module is available and API key provided, configure the module
if resend and resend_api_key:
    try:
        resend.api_key = resend_api_key
    except Exception:
        # ignore if setting api_key fails; the send will catch it
        pass


def send_email_notification(to_email, person_name, contact_email=None, detected_time=None):
    try:
        if not resend:
            print("Resend library not installed. Install 'resend' package to enable email notifications.")
            return False

        if not to_email:
            print("No recipient email provided. Skipping notification.")
            return False

        subject = f"Face Recognition Alert: {person_name} detected"

        # Format detection time: accept datetime or string; default to now
        if detected_time is None:
            ts = datetime.now()
        elif isinstance(detected_time, str):
            # assume ISO string or already-formatted string; use as-is
            try:
                ts = datetime.fromisoformat(detected_time)
            except Exception:
                # fallback: use the raw string
                ts = detected_time
        else:
            ts = detected_time

        if isinstance(ts, datetime):
            time_str = ts.strftime("%Y-%m-%d %H:%M:%S")
        else:
            time_str = str(ts)

        html = f"""
<p><strong>Face Recognition Alert!</strong></p>
<p>Person Detected: <strong>{person_name}</strong></p>
<p>Time: {time_str}</p>
"""
        if contact_email:
            html += f"<p>Contact Email on file: {contact_email}</p>\n"
        html += "<p>This is an automated notification from your Face Recognition System.</p>"

        from_field = resend_from if resend_from else "Palash <palash@resend.dev>"

        payload = {
            "from": from_field,
            "to": to_email,
            "subject": subject,
            "html": html,
        }

        # Use the top-level API style the user requested
        resp = resend.Emails.send(payload) # type: ignore

        # resp may be a dict-like object with an 'id' key on success
        try:
            msg_id = resp.get('id') if isinstance(resp, dict) else getattr(resp, 'id', None)
        except Exception:
            msg_id = None

        print(f"Email sent via Resend. id: {msg_id}")
        return True

    except Exception as e:
        try:
            print("Error sending email via Resend:", repr(e))
        except Exception:
            print(f"Error sending email via Resend: {str(e)}")
        return False
