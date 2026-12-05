"""Manager class: coordinates records, operations, file handling and reports."""
from config import STUDENT_FILE, RESOURCE_FILE
from models import Student, Resource
from validation import validate_student_fields, validate_resource_fields, ValidationError
import analysis
import storage
from storage import StorageError


class RecordNotFoundError(Exception):
    """Raised when a student/resource ID does not exist."""


class ShikkhaBridgeManager:
    def __init__(self, student_file=STUDENT_FILE, resource_file=RESOURCE_FILE):
        self.student_file = student_file
        self.resource_file = resource_file
        self.students = []            # LIST of Student objects
        self.resources = []           # LIST of Resource objects
        self._student_ids = set()     # SET -> fast duplicate prevention
        self._resource_ids = set()

    # ---------- load / save ----------
    def load_data(self):
        """Load both files. Returns a list of warning messages."""
        warnings = []
        self.students, self._student_ids = [], set()
        self.resources, self._resource_ids = [], set()

        records, msg = storage.load_json_list(self.student_file)
        if msg:
            warnings.append(msg)
        skipped = 0
        for rec in records:
            try:
                student = Student.from_dict(rec)
                if student.student_id in self._student_ids:
                    raise ValidationError("duplicate id")
            except (ValidationError, AttributeError, TypeError):
                skipped += 1
                continue
            self.students.append(student)
            self._student_ids.add(student.student_id)

        records, msg = storage.load_json_list(self.resource_file)
        if msg:
            warnings.append(msg)
        for rec in records:
            try:
                res = Resource.from_dict(rec)
                if res.resource_id in self._resource_ids:
                    raise ValidationError("duplicate id")
            except (ValidationError, AttributeError, TypeError):
                skipped += 1
                continue
            self.resources.append(res)
            self._resource_ids.add(res.resource_id)

        if skipped:
            warnings.append(f"{skipped} invalid record(s) were skipped while loading.")
        return warnings

    def save_data(self):
        storage.save_json_list(self.student_file, [s.to_dict() for s in self.students])
        storage.save_json_list(self.resource_file, [r.to_dict() for r in self.resources])

    # ---------- students ----------
    def find_student(self, student_id):
        wanted = str(student_id).strip().upper()
        for s in self.students:
            if s.student_id == wanted:
                return s
        raise RecordNotFoundError(f"Student '{wanted}' was not found.")

    def add_student(self, raw):
        clean = validate_student_fields(raw, self._student_ids)
        student = Student(**clean)
        self.students.append(student)
        self._student_ids.add(student.student_id)
        self.save_data()
        return student

    def update_student(self, raw):
        existing = self.find_student(raw.get("student_id", ""))
        clean = validate_student_fields(raw, self._student_ids, must_be_new=False)
        updated = Student(**clean)
        self.students[self.students.index(existing)] = updated
        self.save_data()
        return updated

    def delete_student(self, student_id):
        student = self.find_student(student_id)
        self.students.remove(student)
        self._student_ids.discard(student.student_id)
        self.save_data()
        return student

    def search_students(self, keyword="", risk_level="All"):
        keyword = keyword.strip().lower()
        found = []
        for s in self.students:
            text = f"{s.student_id} {s.name} {s.district}".lower()
            if keyword and keyword not in text:
                continue
            if risk_level != "All" and analysis.risk_assessment(s)[1] != risk_level:
                continue
            found.append(s)
        return found

    # ---------- resources ----------
    def add_resource(self, raw):
        clean = validate_resource_fields(raw, self._resource_ids)
        res = Resource(**clean)
        self.resources.append(res)
        self._resource_ids.add(res.resource_id)
        self.save_data()
        return res

    def delete_resource(self, resource_id):
        wanted = str(resource_id).strip().upper()
        for res in self.resources:
            if res.resource_id == wanted:
                self.resources.remove(res)
                self._resource_ids.discard(wanted)
                self.save_data()
                return res
        raise RecordNotFoundError(f"Resource '{wanted}' was not found.")

    # ---------- analysis ----------
    def analyze_student(self, student_id):
        student = self.find_student(student_id)
        points, level, reasons = analysis.risk_assessment(student)
        gaps = analysis.learning_gaps(student, self.students)
        matches = analysis.match_resources(student, self.resources)
        return {"student": student, "points": points, "level": level,
                "reasons": reasons, "gaps": gaps, "matches": matches}

    def summary(self):
        return analysis.dashboard_summary(self.students, self.resources)

    def subject_stats(self):
        return analysis.subject_statistics(self.students)

    def export_report(self, path):
        header = ["Student ID", "Name", "Class", "District", "Monthly Income",
                  "Attendance %", "Average Score", "Failed Subjects",
                  "Risk Points", "Risk Level", "Matching Resources"]
        rows = []
        for s in self.students:
            points, level, _ = analysis.risk_assessment(s)
            n_match = len(analysis.match_resources(s, self.resources))
            rows.append([s.student_id, s.name, s.class_level, s.district,
                         s.monthly_income, s.attendance, round(s.average_score(), 1),
                         "; ".join(s.failed_subjects()) or "-", points, level, n_match])
        storage.export_csv(path, header, rows)
        return len(rows)
