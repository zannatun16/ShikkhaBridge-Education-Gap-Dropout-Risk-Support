"""Quick automated checks of validation, storage, analysis and manager logic."""
import os, shutil, tempfile, unittest
from datetime import date

from manager import ShikkhaBridgeManager, RecordNotFoundError
from validation import ValidationError
import analysis

GOOD = {"student_id": "s100", "name": "Test Student", "class_level": "9", "district": "Dhaka",
        "monthly_income": "9000", "attendance": "60",
        "scores": {"Bangla": "40", "English": "30", "Math": "25", "Science": "35", "Social Science": "45"},
        "needs": ["Tutoring", "Scholarship"]}


class Tests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        base = os.path.dirname(os.path.abspath(__file__))
        self.sf = os.path.join(self.tmp, "students.json")
        self.rf = os.path.join(self.tmp, "resources.json")
        shutil.copy(os.path.join(base, "data", "students.json"), self.sf)
        shutil.copy(os.path.join(base, "data", "resources.json"), self.rf)
        self.m = ShikkhaBridgeManager(self.sf, self.rf)
        self.warnings = self.m.load_data()

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def test_load_sample(self):
        self.assertEqual(self.warnings, [])
        self.assertEqual(len(self.m.students), 12)
        self.assertEqual(len(self.m.resources), 10)

    def test_add_persist_and_duplicate(self):
        self.m.add_student(GOOD)
        m2 = ShikkhaBridgeManager(self.sf, self.rf); m2.load_data()
        self.assertEqual(len(m2.students), 13)
        with self.assertRaises(ValidationError):
            self.m.add_student(GOOD)

    def test_validation(self):
        for field, bad in (("attendance", "150"), ("class_level", "3"), ("monthly_income", "-5"),
                           ("name", "  "), ("attendance", "abc")):
            with self.assertRaises(ValidationError):
                self.m.add_student({**GOOD, "student_id": "S200", field: bad})
        with self.assertRaises(ValidationError):
            self.m.add_student({**GOOD, "student_id": "S201", "scores": {**GOOD["scores"], "Math": "101"}})

    def test_not_found(self):
        with self.assertRaises(RecordNotFoundError):
            self.m.delete_student("NOPE1")
        with self.assertRaises(RecordNotFoundError):
            self.m.update_student({**GOOD, "student_id": "S999"})

    def test_update_delete(self):
        self.m.update_student({**GOOD, "student_id": "S001", "attendance": "95"})
        self.assertEqual(self.m.find_student("S001").attendance, 95)
        self.m.delete_student("s001")
        self.assertEqual(len(self.m.students), 11)

    def test_risk_levels(self):
        self.assertEqual(self.m.find_student("S003").average_score() < 40, True)
        self.assertEqual(analysis.risk_assessment(self.m.find_student("S003"))[1], "High")
        self.assertEqual(analysis.risk_assessment(self.m.find_student("S004"))[1], "Low")

    def test_matching_and_closed(self):
        out = self.m.analyze_student("S001")
        ids = [r.resource_id for r, _, _ in out["matches"]]
        self.assertIn("R002", ids)          # weak in Math
        self.assertNotIn("R010", ids)       # expired
        self.assertTrue(all(len(w) > 0 for _, _, w in out["matches"]))

    def test_stats_and_gaps(self):
        stats = self.m.subject_stats()
        self.assertEqual(set(stats), {"Bangla", "English", "Math", "Science", "Social Science"})
        gaps = self.m.analyze_student("S003")["gaps"]
        self.assertEqual(len(gaps), 5)

    def test_bad_files(self):
        open(self.sf, "w").write("{not json")
        open(self.rf, "w").write("")
        m = ShikkhaBridgeManager(self.sf, self.rf)
        w = m.load_data()
        self.assertEqual(len(w), 2); self.assertEqual(m.students, [])
        m2 = ShikkhaBridgeManager(os.path.join(self.tmp, "missing.json"), self.rf)
        self.assertTrue(m2.load_data())
        m2.add_student(GOOD)                # works after starting empty

    def test_export(self):
        path = os.path.join(self.tmp, "r.csv")
        self.assertEqual(self.m.export_report(path), 12)
        self.assertTrue(os.path.getsize(path) > 100)

    def test_resource_add(self):
        raw = {"resource_id": "R050", "title": "X", "category": "Mentorship", "provider": "P",
               "min_class": "6", "max_class": "9", "max_income": "", "deadline": "", "target_subject": ""}
        self.m.add_resource(raw)
        with self.assertRaises(ValidationError):
            self.m.add_resource(raw)
        with self.assertRaises(ValidationError):
            self.m.add_resource({**raw, "resource_id": "R051", "min_class": "10"})


if __name__ == "__main__":
    unittest.main(verbosity=1)
