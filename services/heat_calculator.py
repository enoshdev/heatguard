import math

DANGER_LEVELS = ('safe', 'caution', 'danger', 'emergency')
LEVEL_RANK = {level: index for index, level in enumerate(DANGER_LEVELS)}

MESSAGES = {
    'safe': {
        'en': '{site_name}: Heat conditions are safe. WBGT is within normal limits. Continue regular work with standard hydration breaks.',
        'te': '{site_name}: వేడి పరిస్థితులు సురక్షితంగా ఉన్నాయి. WBGT సాధారణ పరిమితులలో ఉంది. సాధారణ నీటి విరామాలతో పని కొనసాగించండి.',
        'hi': '{site_name}: गर्मी की स्थिति सुरक्षित है। WBGT सामान्य सीमा में है। नियमित पानी के अंतराल के साथ काम जारी रखें।',
    },
    'caution': {
        'en': '{site_name}: CAUTION — Elevated heat stress detected. Increase water breaks every 30 minutes and monitor workers for fatigue.',
        'te': '{site_name}: జాగ్రత్త — ఎక్కువ వేడి ఒత్తిడి కనిపిస్తోంది. ప్రతి 30 నిమిషాలకు నీటి విరామాలు పెంచండి మరియు కార్మికుల అలసటను గమనించండి.',
        'hi': '{site_name}: सावधानी — बढ़ा हुआ गर्मी तनाव पाया गया। हर 30 मिनट में पानी का अंतराल बढ़ाएं और श्रमिकों की थकान पर नज़र रखें।',
    },
    'danger': {
        'en': '{site_name}: DANGER — High heat stress. Reduce strenuous work, enforce shaded rest breaks every 20 minutes, and ensure continuous hydration.',
        'te': '{site_name}: ప్రమాదం — అధిక వేడి ఒత్తిడి. కఠినమైన పనిని తగ్గించండి, ప్రతి 20 నిమిషాలకు నీడలో విరామం తప్పనిసరి, నిరంతరం నీళ్లు తాగించండి.',
        'hi': '{site_name}: खतरा — उच्च गर्मी तनाव। कठिन कार्य कम करें, हर 20 मिनट में छाया में अवश्य विश्राम कराएं, और लगातार पानी सुनिश्चित करें।',
    },
    'emergency': {
        'en': '{site_name}: EMERGENCY — Extreme heat conditions. Stop outdoor work immediately, move all workers to shade, and activate your heat emergency plan.',
        'te': '{site_name}: అత్యవసరం — అత్యంత వేడి పరిస్థితులు. వెంటనే బహిరంగ పని ఆపండి, అందరినీ నీడకు తరలించండి, మరియు వేడి అత్యవసర ప్రణాళికను ప్రారంభించండి.',
        'hi': '{site_name}: आपातकाल — अत्यधिक गर्मी की स्थिति। तुरंत बाहरी कार्य रोकें, सभी श्रमिकों को छाया में ले जाएं, और अपनी गर्मी आपात योजना सक्रिय करें।',
    },
}


def calculate_wbgt(temperature, humidity, activity_level='high'):
    wet_bulb = (
        temperature * math.atan(0.151977 * (humidity + 8.313659) ** 0.5)
        + math.atan(temperature + humidity)
        - math.atan(humidity - 1.676331)
        + 0.00391838 * humidity ** 1.5 * math.atan(0.023101 * humidity)
        - 4.686035
    )

    activity = activity_level.lower()
    if activity == 'high':
        globe_temp = temperature + 2
    elif activity == 'medium':
        globe_temp = temperature + 1
    else:
        globe_temp = temperature

    wbgt = (0.7 * wet_bulb) + (0.2 * temperature) + (0.1 * globe_temp)
    return round(wbgt, 2)


def get_danger_level(wbgt_score):
    if wbgt_score < 28:
        return 'safe'
    if wbgt_score < 32:
        return 'caution'
    if wbgt_score < 38:
        return 'danger'
    return 'emergency'


def get_danger_message(danger_level, site_name):
    level = danger_level.lower()
    if level not in MESSAGES:
        raise ValueError(f'Unknown danger level: {danger_level}')

    templates = MESSAGES[level]
    return {
        'en': templates['en'].format(site_name=site_name),
        'te': templates['te'].format(site_name=site_name),
        'hi': templates['hi'].format(site_name=site_name),
    }


def should_alert(previous_level, current_level):
    previous = previous_level.lower()
    current = current_level.lower()

    if previous not in LEVEL_RANK or current not in LEVEL_RANK:
        raise ValueError('Invalid danger level provided')

    return LEVEL_RANK[current] > LEVEL_RANK[previous]


if __name__ == '__main__':
    wbgt_score = calculate_wbgt(42, 65)
    danger_level = get_danger_level(wbgt_score)
    print(f'WBGT Score: {wbgt_score}')
    print(f'Danger Level: {danger_level}')
