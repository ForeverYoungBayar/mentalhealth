# burnout_risk_scoring.py
# Adds a 0–100 risk score + category mapping, preserving your 3-band grade thresholds and absence clamping.

from typing import Tuple, Literal, Optional

Grade3 = Literal["Good", "Average", "Bad"]
RiskCategory5 = Literal["Very Healthy", "Healthy but Risky", "Risky", "Needs Attention", "Very Risky"]

def clamp_absences(a: int) -> int:
    if a is None:
        return 0
    if a < 0:
        return 0
    if a > 3:
        return 3
    return int(a)

def grade_to_label_from_percent_3band(pct: Optional[float]) -> Grade3:
    if pct is None:
        return "Bad"
    if pct >= 85.0:
        return "Good"
    if pct >= 70.0:
        return "Average"
    return "Bad"

def compute_risk_score(absences: int, grade_label: Grade3) -> float:
    """
    Score formula (0–100):
      absence_base = (A/3)*70  where A is clamped to [0,3]
      grade_addon = 0 (Good), 15 (Average), 30 (Bad)
      score = min(100, absence_base + grade_addon)

    Special note: the category mapping handles the override for (A=3, Good).
    """
    A = clamp_absences(absences)
    if grade_label == "Good":
        addon = 0.0
    elif grade_label == "Average":
        addon = 15.0
    else:
        addon = 30.0
    absence_base = (A / 3.0) * 70.0
    score = absence_base + addon
    return min(100.0, round(score, 1))

def map_score_to_category(score: float) -> RiskCategory5:
    """
    Default mapping (without overrides):
      0–19  → Very Healthy
      20–39 → Needs Attention
      40–69 → Risky
      70–100→ Very Risky
    """
    if score < 20:
        return "Very Healthy"
    if score < 40:
        return "Needs Attention"
    if score < 70:
        return "Risky"
    return "Very Risky"

def classify_absence_grade_3band(absences: int, grade_label: Grade3) -> Tuple[RiskCategory5, str]:
    """
    Previous rule-based classifier (kept for compatibility).
    """
    A = clamp_absences(absences)
    G = grade_label

    if A == 0 and G == "Good":
        return ("Very Healthy", "Maintain habits; optional wellness resources.")
    if A == 3 and G == "Good":
        return ("Healthy but Risky", "Suggest therapy check-in; stress-management workshop.")
    if A == 3 and G == "Bad":
        return ("Very Risky", "Immediate intervention: counseling + advisor + peer mentor.")

    if A == 0:
        if G == "Average":
            return ("Needs Attention", "Academic coaching, planning skills; light wellness check-in.")
        if G == "Bad":
            return ("Needs Attention", "Academic counseling/tutoring; screen for hidden stress.")
    elif A in (1, 2):
        if G == "Good":
            return ("Needs Attention", "Preventive check-in; teach balance strategies; micro-breaks.")
        if G == "Average":
            return ("Risky", "Advisor check-in; workload adjustment; study+sleep plan for 2 weeks.")
        if G == "Bad":
            return ("Risky", "Prioritize support: tutoring + counseling referral; monitor weekly.")
    elif A == 3:
        if G == "Average":
            return ("Risky", "Therapy check-in + academic advisor; reduce overload; follow-up in 1 week.")

    return ("Needs Attention", "General check-in; offer academic and wellness resources.")

def classify_with_score(absences: int, grade_percent: Optional[float]) -> Tuple[float, RiskCategory5, str, Grade3]:
    """
    End-to-end helper: takes absences and raw percentage grade.
    Returns: (risk_score, category, recommendation, grade_label)
    - Applies 3-band grade thresholds
    - Computes score
    - Applies category mapping with override for (A=3, Good)
    """
    A = clamp_absences(absences)
    G = grade_to_label_from_percent_3band(grade_percent)
    score = compute_risk_score(A, G)

    # Special override: (A=3, Good) → "Healthy but Risky" and score nudged to 75.0 (optional)
    if A == 3 and G == "Good":
        category = "Healthy but Risky"
        score = 75.0  # place near top but distinct from "Very Risky"
        recommendation = "Suggest therapy check-in; stress-management workshop."
        return (score, category, recommendation, G)

    # Default mapping
    category = map_score_to_category(score)

    # Use the legacy recommendation text for consistency with your prior rules
    legacy_category, recommendation = classify_absence_grade_3band(A, G)
    # If legacy and score-based disagree (rare), prefer the more conservative (higher-risk) category
    priority = {"Very Healthy": 0, "Needs Attention": 1, "Risky": 2, "Healthy but Risky": 3, "Very Risky": 4}
    if priority.get(legacy_category, 0) > priority.get(category, 0):
        category = legacy_category

    return (score, category, recommendation, G)
