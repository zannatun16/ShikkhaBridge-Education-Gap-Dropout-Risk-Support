"""Calculation functions: risk scoring, learning-gap analysis (NumPy), resource matching."""
from collections import Counter

import numpy as np

from config import (SUBJECTS, WEAK_SCORE, GAP_THRESHOLD, LOW_INCOME,
                    HIGH_RISK_POINTS, MEDIUM_RISK_POINTS)


def risk_assessment(student):
    """Rule-based dropout-risk score. Returns (points, level, reasons)."""
    points, reasons = 0, []

    if student.attendance < 60:
        points += 3; reasons.append(f"very low attendance ({student.attendance:.0f}%)")
    elif student.attendance < 75:
        points += 2; reasons.append(f"low attendance ({student.attendance:.0f}%)")
    elif student.attendance < 85:
        points += 1; reasons.append(f"attendance below 85% ({student.attendance:.0f}%)")

    avg = student.average_score()
    if avg < 40:
        points += 3; reasons.append(f"very low average score ({avg:.1f})")
    elif avg < 50:
        points += 2; reasons.append(f"low average score ({avg:.1f})")
    elif avg < 60:
        points += 1; reasons.append(f"average score below 60 ({avg:.1f})")

    failed = student.failed_subjects()
    if len(failed) >= 2:
        points += 2; reasons.append(f"failing {len(failed)} subjects ({', '.join(failed)})")
    elif len(failed) == 1:
        points += 1; reasons.append(f"failing {failed[0]}")

    if student.monthly_income <= LOW_INCOME:
        points += 2; reasons.append("low household income")
    elif student.monthly_income <= LOW_INCOME * 1.5:
        points += 1; reasons.append("limited household income")

    if points >= HIGH_RISK_POINTS:
        level = "High"
    elif points >= MEDIUM_RISK_POINTS:
        level = "Medium"
    else:
        level = "Low"
    return points, level, reasons


def subject_statistics(students):
    """NumPy summary per subject: mean, median, std, min, max."""
    if not students:
        return {}
    matrix = np.array([[s.scores[sub] for sub in SUBJECTS] for s in students], dtype=float)
    stats = {}
    for i, subject in enumerate(SUBJECTS):
        column = matrix[:, i]
        stats[subject] = {
            "mean": float(np.mean(column)), "median": float(np.median(column)),
            "std": float(np.std(column)), "min": float(np.min(column)),
            "max": float(np.max(column)),
        }
    return stats


def learning_gaps(student, all_students):
    """Compare a student with classmates (same class if >=3, else everyone).
    Returns a list of tuples: (subject, score, cohort_mean, gap, status)."""
    cohort = [s for s in all_students if s.class_level == student.class_level]
    if len(cohort) < 3:
        cohort = list(all_students)
    result = []
    for subject in SUBJECTS:
        marks = np.array([s.scores[subject] for s in cohort], dtype=float)
        mean = float(np.mean(marks))
        score = student.scores[subject]
        gap = score - mean
        if score < WEAK_SCORE:
            status = "WEAK"
        elif gap < GAP_THRESHOLD:
            status = "Below peers"
        else:
            status = "OK"
        result.append((subject, score, mean, gap, status))
    return result


def match_resources(student, resources, today=None):
    """Rank open, eligible resources for a student.
    Returns a list of tuples: (resource, score, reasons)."""
    _, level, _ = risk_assessment(student)
    weak = set(student.weak_subjects())
    matches = []
    for res in resources:
        if not res.is_open(today) or res.eligibility_problems(student):
            continue
        score, why = 0, []
        if res.category in student.needs:
            score += 3; why.append("matches a selected need")
        if res.target_subject and res.target_subject in weak:
            score += 3; why.append(f"supports weak subject {res.target_subject}")
        elif res.target_subject and res.target_subject not in weak:
            continue                                   # subject-specific but not needed
        if score == 0:
            continue
        if level == "High":
            score += 1; why.append("high dropout risk")
        if res.category == "Scholarship" and student.monthly_income <= LOW_INCOME:
            score += 1; why.append("low household income")
        matches.append((res, score, why))
    matches.sort(key=lambda m: (-m[1], m[0].deadline or "9999-12-31"))
    return matches


def dashboard_summary(students, resources, today=None):
    """Overall numbers for the dashboard."""
    if not students:
        return {"total": 0, "avg_attendance": 0.0, "avg_score": 0.0,
                "risk_counts": {"Low": 0, "Medium": 0, "High": 0},
                "district_counts": {}, "open_resources": 0, "high_risk_pct": 0.0}
    attendance = np.array([s.attendance for s in students], dtype=float)
    averages = np.array([s.average_score() for s in students], dtype=float)
    counts = Counter(risk_assessment(s)[1] for s in students)
    risk_counts = {lvl: counts.get(lvl, 0) for lvl in ("Low", "Medium", "High")}
    return {
        "total": len(students),
        "avg_attendance": float(np.mean(attendance)),
        "avg_score": float(np.mean(averages)),
        "risk_counts": risk_counts,
        "district_counts": dict(Counter(s.district for s in students)),
        "open_resources": sum(1 for r in resources if r.is_open(today)),
        "high_risk_pct": 100.0 * risk_counts["High"] / len(students),
    }
