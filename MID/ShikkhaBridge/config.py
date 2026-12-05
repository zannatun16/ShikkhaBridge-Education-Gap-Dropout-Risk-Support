"""Shared constants for ShikkhaBridge (tuples are used for fixed values)."""
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
STUDENT_FILE = os.path.join(DATA_DIR, "students.json")
RESOURCE_FILE = os.path.join(DATA_DIR, "resources.json")

# Fixed option lists -> TUPLES
SUBJECTS = ("Bangla", "English", "Math", "Science", "Social Science")
CATEGORIES = ("Scholarship", "Tutoring", "Learning Materials",
              "Mentorship", "Counselling", "Digital Access")
RISK_LEVELS = ("Low", "Medium", "High")
CLASS_RANGE = (6, 12)

# Analysis thresholds
PASS_MARK = 33          # below this = failed subject
WEAK_SCORE = 40         # below this = weak subject
GAP_THRESHOLD = -15     # more than 15 marks below class average = gap
LOW_INCOME = 10000      # monthly household income (BDT)
HIGH_RISK_POINTS = 6
MEDIUM_RISK_POINTS = 3
