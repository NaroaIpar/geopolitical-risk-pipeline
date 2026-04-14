# scoring.py
from utils import clip_and_round

def calculate_risk_score(physical_score, escalation_score, evidence_score):
    """
    Calculates the final risk score based on the SPEC.md formula.
    risk_score = 0.45 * physical_score + 0.35 * escalation_score + 0.20 * evidence_score
    """
    raw_score = (0.45 * physical_score) + (0.35 * escalation_score) + (0.20 * evidence_score)
    return clip_and_round(raw_score)

def derive_model_score(event_labels):
    """
    Calculates a proxy model_score based on how many labels were detected.
    Fewer labels = higher certainty.
    """
    num_labels = len(event_labels)
    if num_labels == 1:
        return 1.00
    elif num_labels == 2:
        return 0.80
    elif num_labels >= 3:
        return 0.50
    else:
        # If no labels were detected, model is uncertain it's a real event
        return 0.00 

def calculate_confidence(evidence_score, signal_score, event_labels):
    """
    Calculates the numeric confidence score and maps it to a category.
    confidence_score = 0.5 * evidence_score + 0.3 * signal_score + 0.2 * model_score
    """
    # 1. Derive the model score
    model_score = derive_model_score(event_labels)
    
    # 2. Apply the formula
    raw_confidence = (0.5 * evidence_score) + (0.3 * signal_score) + (0.2 * model_score)
    final_confidence_score = clip_and_round(raw_confidence)
    
    # 3. Map to categorical thresholds defined in SPEC.md
    if final_confidence_score >= 0.70:
        confidence_category = "high"
    elif final_confidence_score >= 0.40:
        confidence_category = "medium"
    else:
        confidence_category = "low"
        
    return confidence_category