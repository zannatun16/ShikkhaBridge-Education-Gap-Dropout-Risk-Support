# ShikkhaBridge — Education Gap & Dropout Risk Support
CSC 4162 Mid-Term Project (Fall 2026–27) · Main file: `main.py`

**Problem:** Students facing financial or learning difficulties often don't know which scholarships, tutoring
or support programs they qualify for, and teachers/volunteers lack a simple way to spot who is at risk.
**Users:** Teachers, school volunteers and community education groups.
**Solution:** Record student profiles → compute dropout-risk and subject-wise learning gaps → recommend open, eligible resources.
(All sample data is fictional. No phone numbers, addresses or other sensitive data are collected. Not a diagnostic tool.)

## Run
```
pip install numpy
python main.py          # Tkinter GUI
python test_logic.py    # automated checks (11 tests)
```

## Files
| File | Role (Section 7 structure) |
|---|---|
| `models.py` | Data model classes `Student`, `Resource` |
| `manager.py` | `ShikkhaBridgeManager` – records, operations, file handling, summaries |
| `validation.py` | Input & validation functions, `ValidationError` |
| `analysis.py` | Calculation functions: risk score, NumPy statistics, learning gaps, resource matching |
| `storage.py` | File functions: JSON load/save (safe), CSV export |
| `gui.py` | Interface functions (Tkinter) |
| `config.py` | Constants (tuples) and thresholds |
| `data/students.json`, `data/resources.json` | 12 sample students, 10 sample resources |
| `make_sample_data.py` | Regenerates sample data |

## Requirement map
- **Operations (FR-2, 10+):** add / view / search+filter / update / delete student; add / view / delete resource; risk assessment; learning-gap analysis; resource matching; dashboard summary; CSV export; auto save/load.
- **Data structures:** list (students, resources, matches) · tuple (`SUBJECTS`, `CATEGORIES`, `RISK_LEVELS`, `CLASS_RANGE`) · set (unique IDs, student needs) · dict (scores per subject, JSON records, statistics, district counts).
- **OOP:** `Student`, `Resource`, `ShikkhaBridgeManager`, `ValidationError`, `StorageError`, `RecordNotFoundError`.
- **File handling:** JSON persisted after every change; missing / empty / malformed files and invalid records handled without crashing.
- **Exception handling:** non-numeric input, out-of-range values, empty fields, duplicate IDs, invalid choices, record not found, file errors — all shown as messages; app keeps running.
- **Libraries:** NumPy (mean, median, std, min, max, cohort comparison), Tkinter (GUI, tables, forms, message boxes). `csv`, `json`, `os`, `datetime`, `re`, `collections` from the standard library.

## How the analysis works
- **Risk points** = attendance (0–3) + average score (0–3) + failed subjects (0–2) + household income (0–2).
  High ≥ 6, Medium 3–5, Low < 3 (thresholds in `config.py`).
- **Learning gap:** each subject is compared with the class average (NumPy). `WEAK` = below 40; `Below peers` = 15+ marks under class mean.
- **Matching:** resource must be open (deadline), match class range and income limit, and either match a selected need or support a weak subject. Ranked by relevance.

## Limitations / future work
Rule-based scoring (not machine learning); single-user local files; could add trend tracking across terms, charts with matplotlib, and a Bangla interface for the final term.
