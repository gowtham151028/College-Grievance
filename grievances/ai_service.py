import re
from .models import Grievance, ActionLog, User, Category

EMERGENCY_KEYWORDS = [
    'fire', 'spark', 'electric shock', 'short circuit', 'smoke', 'bleeding', 'injury',
    'hospital', 'emergency', 'roof collapse', 'gas leak', 'physical fight', 'ragging',
    'sexual harassment', 'suicide', 'danger', 'hazard', 'toxic', 'explosion', 'collapsed'
]

HIGH_KEYWORDS = [
    'drinking water', 'no water', 'water unavailable', 'exam', 'practical', 'deadline',
    'blackout', 'power cut', 'food poisoning', 'vomiting', 'insects in food', 'water leakage',
    'broken glass', 'lab equipment', 'not booting', 'hall ticket', 'bus breakdown', 'sewage'
]

MEDIUM_KEYWORDS = [
    'fan', 'fan not working', 'broken fan', 'light', 'tube light', 'ac not cooling',
    'delay', 'late', 'slow internet', 'wifi issue', 'projector', 'dirty washroom',
    'cleanliness', 'dustbin', 'washroom dirty', 'sound', 'noise', 'bench broken'
]

LOW_KEYWORDS = [
    'minor cleanliness', 'dust', 'cleaning', 'routine', 'library book', 'suggestion',
    'inquiry', 'general', 'feedback', 'cosmetic', 'paint', 'poster'
]

def predict_priority_from_text(text: str):
    """
    Analyzes complaint text and returns (predicted_priority, confidence, reasoning)
    Priority levels:
    - EMERGENCY (🔴)
    - HIGH (🟠)
    - MEDIUM (🟡)
    - LOW (🟢)
    """
    clean_text = text.lower()

    matched_emergency = [w for w in EMERGENCY_KEYWORDS if re.search(r'\b' + re.escape(w) + r'\b', clean_text)]
    matched_high = [w for w in HIGH_KEYWORDS if re.search(r'\b' + re.escape(w) + r'\b', clean_text)]
    matched_medium = [w for w in MEDIUM_KEYWORDS if re.search(r'\b' + re.escape(w) + r'\b', clean_text)]
    matched_low = [w for w in LOW_KEYWORDS if re.search(r'\b' + re.escape(w) + r'\b', clean_text)]

    if matched_emergency:
        words = ', '.join([f"'{w}'" for w in matched_emergency[:3]])
        return (
            'EMERGENCY',
            0.96,
            f"Emergency threat indicators detected: {words}. Immediate physical or electrical danger requires urgent admin intervention."
        )
    elif matched_high:
        words = ', '.join([f"'{w}'" for w in matched_high[:3]])
        return (
            'HIGH',
            0.85,
            f"High-impact keywords detected: {words}. Affects essential health, basic amenities, or scheduled academic exams."
        )
    elif matched_medium:
        words = ', '.join([f"'{w}'" for w in matched_medium[:3]])
        return (
            'MEDIUM',
            0.75,
            f"Operational inconvenience keywords identified: {words}. Requires timely department maintenance."
        )
    elif matched_low:
        words = ', '.join([f"'{w}'" for w in matched_low[:3]])
        return (
            'LOW',
            0.70,
            f"Routine or minor feedback indicators detected: {words}. Can be addressed in standard maintenance queue."
        )
    else:
        # Default based on length or general sentiment
        return (
            'MEDIUM',
            0.65,
            "Standard grievance description analyzed. Assigned default medium priority pending admin review."
        )

def analyze_and_process_grievance(grievance: Grievance):
    """
    Executes AI prediction, updates grievance fields, and creates audit log.
    """
    combined_text = f"{grievance.title} {grievance.description} {grievance.location}".strip()
    predicted_priority, confidence, reasoning = predict_priority_from_text(combined_text)

    grievance.ai_predicted_priority = predicted_priority
    grievance.ai_confidence = confidence
    grievance.ai_reasoning = reasoning
    
    # If priority hasn't been manually altered, set it to the AI predicted priority
    if not grievance.priority or grievance.priority == 'MEDIUM':
        grievance.priority = predicted_priority

    grievance.save()

    # Log action
    ActionLog.objects.create(
        grievance=grievance,
        user=None,
        action_type='AI_ANALYSIS',
        new_status=grievance.status,
        notes=f"AI predicted priority as {predicted_priority} (Confidence: {int(confidence*100)}%). Reasoning: {reasoning}"
    )

    return predicted_priority, confidence, reasoning
