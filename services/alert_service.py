from dotenv import load_dotenv

load_dotenv()

import os
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

# India WBGT alert thresholds (override generic WHO bands):
# WBGT below 35  = no alert
# WBGT 35–38     = WARNING
# WBGT 38–40     = DANGER
# WBGT above 40  = EMERGENCY

ALERT_LEVELS = ('warning', 'danger', 'emergency')

MESSAGES = {
    'warning': {
        'en': (
            '⚠️ HeatGuard Warning - {site_name}\n'
            'Temp: {temperature}°C | Heat Index: {wbgt_score}\n'
            'Workers must drink water every 30 mins and take shade breaks. Stay alert.'
        ),
        'te': (
            '⚠️ హీట్‌గార్డ్ హెచ్చరిక - {site_name}\n'
            'ఉష్ణోగ్రత: {temperature}°C\n'
            'కార్మికులు నీళ్ళు తాగాలి మరియు నీడలో విశ్రాంతి తీసుకోవాలి.'
        ),
        'hi': (
            '⚠️ हीटगार्ड चेतावनी - {site_name}\n'
            'तापमान: {temperature}°C\n'
            'मजदूर पानी पियें और छाया में आराम करें।'
        ),
    },
    'danger': {
        'en': (
            '🚨 HeatGuard DANGER - {site_name}\n'
            'Temp: {temperature}°C | Heat Index: {wbgt_score}\n'
            'DANGEROUS HEAT. Mandatory 15-min break every hour. Ensure cold water available NOW.'
        ),
        'te': (
            '🚨 హీట్‌గార్డ్ ప్రమాదం - {site_name}\n'
            'ఉష్ణోగ్రత: {temperature}°C\n'
            'ప్రమాదకర వేడి. గంటకు 15 నిమిషాల విరామం తప్పనిసరి.'
        ),
        'hi': (
            '🚨 हीटगार्ड खतरा - {site_name}\n'
            'तापमान: {temperature}°C\n'
            'खतरनाक गर्मी। हर घंटे 15 मिनट का ब्रेक अनिवार्य।'
        ),
    },
    'emergency': {
        'en': (
            '🆘 HeatGuard EMERGENCY - {site_name}\n'
            'Temp: {temperature}°C | Heat Index: {wbgt_score}\n'
            'STOP ALL WORK IMMEDIATELY. Move all workers to shade. Heat emergency in progress.'
        ),
        'te': (
            '🆘 హీట్‌గార్డ్ అత్యవసర పరిస్థితి - {site_name}\n'
            'ఉష్ణోగ్రత: {temperature}°C\n'
            'పని వెంటనే ఆపండి. కార్మికులందరినీ నీడకు తరలించండి.'
        ),
        'hi': (
            '🆘 हीटगार्ड आपातकाल - {site_name}\n'
            'तापमान: {temperature}°C\n'
            'तुरंत सभी काम बंद करें। सभी मजदूरों को छाया में ले जाएं।'
        ),
    },
}


def get_india_danger_level(wbgt_score):
    """Map WBGT to India alert level (or None if no alert)."""
    if wbgt_score < 35:
        return None
    if wbgt_score < 38:
        return 'warning'
    if wbgt_score <= 40:
        return 'danger'
    return 'emergency'


def is_twilio_configured():
    sid = os.getenv('TWILIO_ACCOUNT_SID', '')
    token = os.getenv('TWILIO_AUTH_TOKEN', '')
    phone = os.getenv('TWILIO_PHONE_NUMBER', '')
    for value in (sid, token, phone):
        if not value or 'your-' in value.lower():
            return False
    return True


def format_phone(phone):
    if not phone:
        return None

    phone = phone.strip()
    if phone.startswith('whatsapp:+91'):
        return phone
    if phone.startswith('+91'):
        return f'whatsapp:{phone}'

    digits = ''.join(char for char in phone if char.isdigit())
    if len(digits) == 10:
        return f'whatsapp:+91{digits}'

    return None


def _format_sms_phone(phone):
    if not phone:
        return None

    phone = phone.strip()
    if phone.startswith('whatsapp:'):
        phone = phone.replace('whatsapp:', '', 1)

    if phone.startswith('+91'):
        return phone

    digits = ''.join(char for char in phone if char.isdigit())
    if len(digits) == 10:
        return f'+91{digits}'
    if digits.startswith('91') and len(digits) >= 12:
        return f'+{digits}'

    return None


def send_whatsapp(to_number, message):
    if not is_twilio_configured():
        print('[HeatGuard] Twilio not configured — skipping WhatsApp')
        return False

    whatsapp_from = os.getenv('TWILIO_WHATSAPP_NUMBER', '')
    if not whatsapp_from or 'your-' in whatsapp_from.lower():
        print('[HeatGuard] TWILIO_WHATSAPP_NUMBER not configured — skipping WhatsApp')
        return False

    formatted = format_phone(to_number)
    if not formatted:
        print(f'[HeatGuard] Invalid WhatsApp number: {to_number}')
        return False

    try:
        from twilio.rest import Client

        client = Client(os.getenv('TWILIO_ACCOUNT_SID'), os.getenv('TWILIO_AUTH_TOKEN'))
        result = client.messages.create(
            body=message,
            from_=whatsapp_from,
            to=formatted,
        )
        print(f'[HeatGuard] WhatsApp sent to {formatted} (SID: {result.sid})')
        return True
    except Exception as e:
        print(f'[HeatGuard] WhatsApp error to {formatted}: {e}')
        return False


def send_sms(to_number, message):
    if not is_twilio_configured():
        print('[HeatGuard] Twilio not configured — skipping SMS')
        return False

    formatted = _format_sms_phone(to_number)
    if not formatted:
        print(f'[HeatGuard] Invalid SMS number: {to_number}')
        return False

    try:
        from twilio.rest import Client

        client = Client(os.getenv('TWILIO_ACCOUNT_SID'), os.getenv('TWILIO_AUTH_TOKEN'))
        result = client.messages.create(
            body=message,
            from_=os.getenv('TWILIO_PHONE_NUMBER'),
            to=formatted,
        )
        print(f'[HeatGuard] SMS sent to {formatted} (SID: {result.sid})')
        return True
    except Exception as e:
        print(f'[HeatGuard] SMS error to {formatted}: {e}')
        return False


def build_alert_message(site_name, danger_level, temperature, wbgt_score, language='en'):
    level = danger_level.lower()
    if level not in MESSAGES:
        raise ValueError(f'Unknown danger level: {danger_level}')

    lang = language.lower()
    if lang not in ('en', 'te', 'hi'):
        lang = 'en'

    template = MESSAGES[level][lang]
    return template.format(
        site_name=site_name,
        temperature=round(float(temperature), 1),
        wbgt_score=round(float(wbgt_score), 1),
    )


def send_site_alert(site, temperature, wbgt_score, danger_level):
    level = danger_level.lower() if danger_level else ''
    if level not in ALERT_LEVELS:
        print(f'[HeatGuard] No alert sent for {site.name}: level is {danger_level!r}')
        return False

    if not site.supervisor_phone:
        print(f'[HeatGuard] No supervisor phone for {site.name} — alert not sent')
        return False

    try:
        messages = {
            'en': build_alert_message(site.name, level, temperature, wbgt_score, 'en'),
            'te': build_alert_message(site.name, level, temperature, wbgt_score, 'te'),
            'hi': build_alert_message(site.name, level, temperature, wbgt_score, 'hi'),
        }

        print(f'[HeatGuard] Alert messages built for {site.name} ({level}):')
        print(f'  EN: {messages["en"][:80]}...')
        print(f'  TE: {messages["te"][:80]}...')
        print(f'  HI: {messages["hi"][:80]}...')

        sent = send_whatsapp(site.supervisor_phone, messages['en'])
        if sent:
            print(f'[HeatGuard] Site alert WhatsApp sent to supervisor for {site.name}')
        else:
            print(f'[HeatGuard] Site alert WhatsApp failed for {site.name}')

        return sent
    except Exception as e:
        print(f'[HeatGuard] Error sending site alert for {site.name}: {e}')
        return False


def send_morning_briefing(contractor_name, contractor_phone, sites_summary):
    if not sites_summary:
        lines = [
            f'Good morning {contractor_name},',
            'HeatGuard morning briefing:',
            '',
            'No active sites to report today.',
            'Stay safe.',
        ]
    else:
        lines = [
            f'Good morning {contractor_name},',
            'HeatGuard morning briefing — your sites today:',
            '',
        ]
        for site in sites_summary:
            site_name = site.get('site_name', 'Unknown site')
            temp = site.get('temperature', 'N/A')
            level = site.get('danger_level', 'unknown')
            lines.append(f'• {site_name}: {temp}°C — {level.upper()}')

        lines.extend(['', 'Ensure hydration breaks and shade rest per heat level.'])

    message = '\n'.join(lines)

    try:
        sent = send_whatsapp(contractor_phone, message)
        if sent:
            print(f'[HeatGuard] Morning briefing sent to {contractor_name}')
        else:
            print(f'[HeatGuard] Morning briefing failed for {contractor_name}')
        return sent
    except Exception as e:
        print(f'[HeatGuard] Error sending morning briefing to {contractor_name}: {e}')
        return False
