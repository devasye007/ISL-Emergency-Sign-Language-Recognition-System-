def get_severity(label: str) -> str:
    high = {"call_ambulance", "call_police", "fire_emergency", "women_help", "family_help"}
    medium = {"i_am_in_pain", "i_need_water"}
    
    if label in high:
        return "high"
    elif label in medium:
        return "medium"
    return "low"
