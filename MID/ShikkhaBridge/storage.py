"""File functions: safe JSON load/save and CSV export."""
import csv
import json
import os


class StorageError(Exception):
    """Raised when a file cannot be written or exported."""


def load_json_list(path):
    """Load a JSON list. Returns (records, message). Never raises."""
    name = os.path.basename(path)
    try:
        with open(path, "r", encoding="utf-8") as f:
            content = f.read()
    except FileNotFoundError:
        return [], f"{name} was not found. Starting with an empty list."
    except OSError as err:
        return [], f"{name} could not be read ({err.strerror})."

    if not content.strip():
        return [], f"{name} is empty. Starting with an empty list."
    try:
        data = json.loads(content)
    except json.JSONDecodeError:
        try:
            os.replace(path, path + ".corrupt")   # keep the bad file for inspection
        except OSError:
            pass
        return [], f"{name} was malformed and was moved to {name}.corrupt."
    if not isinstance(data, list):
        return [], f"{name} has an unexpected format (a list was expected)."
    return data, ""


def save_json_list(path, records):
    """Write records to JSON safely (temp file, then replace)."""
    tmp_path = path + ".tmp"
    try:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(tmp_path, "w", encoding="utf-8") as f:
            json.dump(records, f, indent=2, ensure_ascii=False)
        os.replace(tmp_path, path)
    except OSError as err:
        raise StorageError(f"Could not save {os.path.basename(path)}: {err.strerror}") from err


def export_csv(path, header, rows):
    """Export rows to a CSV report."""
    try:
        with open(path, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(header)
            writer.writerows(rows)
    except OSError as err:
        raise StorageError(f"Could not export report: {err.strerror}") from err
