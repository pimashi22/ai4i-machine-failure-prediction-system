"""
Turns a failure probability into a Low / Medium / High risk label.
The thresholds are a business decision (not learned by the model) and can be
tuned by a factory depending on how many false alarms it can accept.
"""

HIGH_THRESHOLD = 0.60
MEDIUM_THRESHOLD = 0.30


def risk_from_probability(probability: float):
    """Return (risk_level, recommended_action) for a failure probability (0-1)."""
    if probability >= HIGH_THRESHOLD:
        return "High", "Schedule inspection within 24 hours"
    if probability >= MEDIUM_THRESHOLD:
        return "Medium", "Monitor closely and plan an inspection this week"
    return "Low", "No immediate action needed"
