"""Data model classes: Student and Resource."""
from datetime import date, datetime

from config import PASS_MARK, WEAK_SCORE
from validation import validate_student_fields, validate_resource_fields


class Student:
    """A student profile (fictional/non-sensitive data only)."""

    def __init__(self, student_id, name, class_level, district,
                 monthly_income, attendance, scores, needs):
        self.student_id = student_id
        self.name = name
        self.class_level = class_level
        self.district = district
        self.monthly_income = monthly_income
        self.attendance = attendance
        self.scores = dict(scores)        # {subject: mark}
        self.needs = set(needs)           # unique support categories

    def average_score(self):
        return sum(self.scores.values()) / len(self.scores) if self.scores else 0.0

    def failed_subjects(self):
        return [s for s, mark in self.scores.items() if mark < PASS_MARK]

    def weak_subjects(self):
        return [s for s, mark in self.scores.items() if mark < WEAK_SCORE]

    def to_dict(self):
        return {
            "student_id": self.student_id, "name": self.name,
            "class_level": self.class_level, "district": self.district,
            "monthly_income": self.monthly_income, "attendance": self.attendance,
            "scores": self.scores, "needs": sorted(self.needs),
        }

    @classmethod
    def from_dict(cls, data):
        """Build a Student from stored data (re-validates it)."""
        clean = validate_student_fields(data, existing_ids=set(), must_be_new=False)
        return cls(**clean)

    def __str__(self):
        return f"{self.student_id} - {self.name} (Class {self.class_level})"


class Resource:
    """A scholarship / tutoring / support opportunity."""

    def __init__(self, resource_id, title, category, provider, min_class, max_class,
                 max_income, deadline, target_subject, description):
        self.resource_id = resource_id
        self.title = title
        self.category = category
        self.provider = provider
        self.min_class = min_class
        self.max_class = max_class
        self.max_income = max_income      # None = no income limit
        self.deadline = deadline          # "YYYY-MM-DD" or "" (open)
        self.target_subject = target_subject
        self.description = description

    def is_open(self, today=None):
        if not self.deadline:
            return True
        today = today or date.today()
        return datetime.strptime(self.deadline, "%Y-%m-%d").date() >= today

    def eligibility_problems(self, student):
        """Return a list of reasons the student is NOT eligible (empty = eligible)."""
        problems = []
        if not (self.min_class <= student.class_level <= self.max_class):
            problems.append(f"class must be {self.min_class}-{self.max_class}")
        if self.max_income is not None and student.monthly_income > self.max_income:
            problems.append(f"income above {self.max_income:.0f}")
        return problems

    def to_dict(self):
        return dict(self.__dict__)

    @classmethod
    def from_dict(cls, data):
        clean = validate_resource_fields(data, existing_ids=set())
        return cls(**clean)
