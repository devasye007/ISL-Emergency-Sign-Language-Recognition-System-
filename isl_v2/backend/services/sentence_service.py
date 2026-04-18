"""
sentence_service.py — Returns translated sentences for all supported languages.
Updated with premium neural voice optimized text.
"""

MESSAGES: dict[str, dict[str, str]] = {
    "call_ambulance": {
        "en": "Please call an ambulance immediately.",
        "hi": "कृपया तुरंत एम्बुलेंस बुलाइए।",
        "ta": "தயவுசெய்து உடனே ஆம்புலன்ஸ் அழைக்கவும்।",
    },
    "call_police": {
        "en": "Please call the police, it's an emergency.",
        "hi": "कृपया तुरंत पुलिस बुलाइए, यह एक आपात स्थिति है।",
        "ta": "உடனடியாக காவல்துறையை அழைக்கவும், இது ஒரு அவசரநிலை.",
    },
    "fire_emergency": {
        "en": "There is a fire emergency, please evacuate immediately.",
        "hi": "आग लग गई है, कृपया तुरंत यहाँ से निकलें।",
        "ta": "தீ விபத்து ஏற்பட்டுள்ளது, தயவுசெய்து உடனடியாக வெளியேறவும்.",
    },
    "i_am_in_pain": {
        "en": "I am in severe pain and need medical assistance.",
        "hi": "मुझे बहुत तेज दर्द हो रहा है और डॉक्टरी सहायता चाहिए।",
        "ta": "எனக்கு கடுமையான வலி உள்ளது, மருத்துவ உதவி தேவை.",
    },
    "i_need_water": {
        "en": "I am very thirsty, please give me some water.",
        "hi": "मुझे बहुत प्यास लगी है, कृपया थोड़ा पानी दें।",
        "ta": "எனக்கு மிகவும் தாகமாக இருக்கிறது, தயவுசெய்து தண்ணீர் தரவும்.",
    },
    "please_help_me": {
        "en": "Please help me immediately.",
        "hi": "कृपया तुरंत मेरी मदद कीजिए।",
        "ta": "தயவுசெய்து உடனே எனக்கு உதவுங்கள்.",
    },
    "women_help": {
        "en": "I am a woman in danger and need protection right now.",
        "hi": "मैं एक महिला हूँ और खतरे में हूँ, मुझे अभी सुरक्षा चाहिए।",
        "ta": "நான் ஆபத்தில் இருக்கும் ஒரு பெண், எனக்கு இப்போது பாதுகாப்பு தேவை.",
    },
    "family_help": {
        "en": "Please contact my family members immediately.",
        "hi": "कृपया मेरे परिवार के सदस्यों से तुरंत संपर्क करें।",
        "ta": "தயவுசெய்து என் குடும்பத்தினரை உடனடியாக தொடர்புகொள்ளவும்.",
    },
}


def get_sentence(label: str, lang: str = "en") -> str:
    """Get sentence for a single language."""
    return MESSAGES.get(label, {}).get(lang, label.replace("_", " "))


def get_all_sentences(label: str) -> dict[str, str]:
    """Get all language variants for a label."""
    entry = MESSAGES.get(label, {})
    return {
        "sentence_en": entry.get("en", label.replace("_", " ")),
        "sentence_hi": entry.get("hi", label.replace("_", " ")),
        "sentence_ta": entry.get("ta", label.replace("_", " ")),
    }
