"""Input and validation functions."""
import re
from datetime import datetime

from config import SUBJECTS, CATEGORIES, CLASS_RANGE


class ValidationError(Exception):
    """Raised when user input breaks a validation rule."""


ID_PATTERN = re.compile(r"^[A-Z0-9\-]{3,10}$")


def require_text(value, field, max_length=60):
    text = "" if value is None else str(value).strip()
    if not text:
        raise ValidationError(f"{field} cannot be empty.")
    if len(text) > max_length:
        raise ValidationError(f"{field} must be at most {max_length} characters.")
    return text


def parse_number(value, field, minimum, maximum, integer=False):
    text = "" if value is None else str(value).strip()
    if not text:
        raise ValidationError(f"{field} cannot be empty.")
    try:
        number = int(text) if integer else float(text)
    except ValueError:
        kind = "whole number" if integer else "number"
        raise ValidationError(f"{field} must be a {kind}.") from None
    if not (minimum <= number <= maximum):
        raise ValidationError(f"{field} must be between {minimum} and {maximum}.")
    return number


def validate_id(value, field, existing_ids, must_be_new=True):
    text = require_text(value, field, 10).upper()
    if not ID_PATTERN.match(text):
        raise ValidationError(f"{field} must be 3-10 letters/digits (e.g. S013).")
    if must_be_new and text in existing_ids:          # SET lookup -> duplicate check
        raise ValidationError(f"{field} '{text}' already exists.")
    return text


def validate_choice(value, options, field):
    text = "" if value is None else str(value).strip()
    for option in options:
        if option.lower() == text.lower():
            return option
    raise ValidationError(f"{field} must be one of: {', '.join(options)}.")


def validate_deadline(value):
    text = "" if value is None else str(value).strip()
    if not text:
        return ""                                      # empty = open all year
    try:
        datetime.strptime(text, "%Y-%m-%d")
    except ValueError:
        raise ValidationError("Deadline must be YYYY-MM-DD (or empty).") from None
    return text


def validate_student_fields(raw, existing_ids, must_be_new=True):
    """Validate a raw dict of student input and return a clean dict."""
    scores = {}
    raw_scores = raw.get("scores", {})
    for subject in SUBJECTS:                           # LOOP over the SUBJECTS tuple
        scores[subject] = parse_number(raw_scores.get(subject, ""), f"{subject} score", 0, 100)
    needs = {validate_choice(n, CATEGORIES, "Need") for n in raw.get("needs", [])}
    return {
        "student_id": validate_id(raw.get("student_id"), "Student ID", existing_ids, must_be_new),
        "name": require_text(raw.get("name"), "Name"),
        "class_level": parse_number(raw.get("class_level"), "Class", *CLASS_RANGE, integer=True),
        "district": require_text(raw.get("district"), "District"),
        "monthly_income": parse_number(raw.get("monthly_income"), "Monthly income", 0, 1_000_000),
        "attendance": parse_number(raw.get("attendance"), "Attendance %", 0, 100),
        "scores": scores,
        "needs": needs,
    }


def validate_resource_fields(raw, existing_ids):
    min_class = parse_number(raw.get("min_class"), "Min class", *CLASS_RANGE, integer=True)
    max_class = parse_number(raw.get("max_class"), "Max class", *CLASS_RANGE, integer=True)
    if min_class > max_class:
        raise ValidationError("Min class cannot be greater than max class.")
    income_text = str(raw.get("max_income") or "").strip()
    max_income = parse_number(income_text, "Max income", 0, 1_000_000) if income_text else None
    subject_text = str(raw.get("target_subject") or "").strip()
    target = validate_choice(subject_text, SUBJECTS, "Target subject") if subject_text else ""
    return {
        "resource_id": validate_id(raw.get("resource_id"), "Resource ID", existing_ids),
        "title": require_text(raw.get("title"), "Title", 80),
        "category": validate_choice(raw.get("category"), CATEGORIES, "Category"),
        "provider": require_text(raw.get("provider"), "Provider", 60),
        "min_class": min_class,
        "max_class": max_class,
        "max_income": max_income,
        "deadline": validate_deadline(raw.get("deadline")),
        "target_subject": target,
        "description": str(raw.get("description") or "").strip()[:200],
    }
