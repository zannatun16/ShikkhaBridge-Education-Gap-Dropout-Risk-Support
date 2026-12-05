"""Interface functions: Tkinter GUI for ShikkhaBridge."""
import os
import tkinter as tk
from tkinter import ttk, messagebox, filedialog

from config import SUBJECTS, CATEGORIES, RISK_LEVELS, BASE_DIR
from manager import ShikkhaBridgeManager, RecordNotFoundError
from storage import StorageError
from validation import ValidationError
import analysis

KNOWN_ERRORS = (ValidationError, RecordNotFoundError, StorageError)
RISK_COLORS = {"Low": "#2e9e5b", "Medium": "#e0a21b", "High": "#d64545"}


def make_tree(parent, columns, widths, height=10):
    """Create a Treeview with a vertical scrollbar. columns = tuple of headings."""
    frame = ttk.Frame(parent)
    tree = ttk.Treeview(frame, columns=columns, show="headings", height=height)
    for col, width in zip(columns, widths):
        tree.heading(col, text=col)
        tree.column(col, width=width, anchor="w")
    scroll = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
    tree.configure(yscrollcommand=scroll.set)
    tree.pack(side="left", fill="both", expand=True)
    scroll.pack(side="right", fill="y")
    return frame, tree


class ShikkhaBridgeApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("ShikkhaBridge - Education Gap & Dropout Risk Support")
        self.geometry("1150x700")
        self.minsize(1000, 620)

        self.manager = ShikkhaBridgeManager()
        warnings = self.manager.load_data()

        self.status = tk.StringVar(value="Ready.")
        notebook = ttk.Notebook(self)
        notebook.pack(fill="both", expand=True, padx=8, pady=(8, 0))
        ttk.Label(self, textvariable=self.status, anchor="w").pack(fill="x", padx=10, pady=4)

        self.tab_dashboard = ttk.Frame(notebook)
        self.tab_students = ttk.Frame(notebook)
        self.tab_analysis = ttk.Frame(notebook)
        self.tab_resources = ttk.Frame(notebook)
        notebook.add(self.tab_dashboard, text="Dashboard")
        notebook.add(self.tab_students, text="Students")
        notebook.add(self.tab_analysis, text="Gap & Support Finder")
        notebook.add(self.tab_resources, text="Resources")

        self.build_dashboard()
        self.build_students_tab()
        self.build_analysis_tab()
        self.build_resources_tab()
        self.refresh_all()

        if warnings:
            messagebox.showwarning("Loading notes", "\n".join(warnings))

    # ------------------------------------------------------------ helpers
    def say(self, message):
        self.status.set(message)

    def show_error(self, err):
        self.say(f"Error: {err}")
        messagebox.showerror("Cannot complete action", str(err))

    def refresh_all(self):
        self.refresh_student_table()
        self.refresh_analysis_choices()
        self.refresh_resource_table()
        self.refresh_dashboard()

    # ------------------------------------------------------------ dashboard
    def build_dashboard(self):
        top = ttk.Frame(self.tab_dashboard)
        top.pack(fill="x", padx=10, pady=10)
        ttk.Button(top, text="Refresh", command=self.refresh_dashboard).pack(side="left")
        ttk.Button(top, text="Export report (CSV)", command=self.export_report).pack(side="left", padx=8)

        self.summary_label = ttk.Label(self.tab_dashboard, font=("Segoe UI", 11), justify="left")
        self.summary_label.pack(anchor="w", padx=12)

        mid = ttk.Frame(self.tab_dashboard)
        mid.pack(fill="both", expand=True, padx=10, pady=10)

        left = ttk.LabelFrame(mid, text="Dropout-risk distribution")
        left.pack(side="left", fill="both", expand=True, padx=(0, 6))
        self.canvas = tk.Canvas(left, height=260, bg="white", highlightthickness=0)
        self.canvas.pack(fill="both", expand=True, padx=6, pady=6)

        right = ttk.LabelFrame(mid, text="Subject statistics (NumPy)")
        right.pack(side="left", fill="both", expand=True, padx=(6, 0))
        cols = ("Subject", "Mean", "Median", "Std Dev", "Min", "Max")
        frame, self.stats_tree = make_tree(right, cols, (110, 60, 60, 70, 50, 50), height=8)
        frame.pack(fill="both", expand=True, padx=6, pady=6)

    def refresh_dashboard(self):
        data = self.manager.summary()
        districts = ", ".join(f"{d}: {n}" for d, n in sorted(data["district_counts"].items())) or "-"
        self.summary_label.config(text=(
            f"Students: {data['total']}    |    Open resources: {data['open_resources']}\n"
            f"Average attendance: {data['avg_attendance']:.1f}%    |    "
            f"Average score: {data['avg_score']:.1f}\n"
            f"High-risk students: {data['risk_counts']['High']} ({data['high_risk_pct']:.0f}%)\n"
            f"Students by district: {districts}"))

        # simple bar chart drawn on a Canvas
        self.canvas.delete("all")
        self.canvas.update_idletasks()
        height = max(self.canvas.winfo_height(), 240)
        counts = data["risk_counts"]
        biggest = max(max(counts.values()), 1)
        for i, level in enumerate(RISK_LEVELS):
            x0 = 60 + i * 130
            bar_h = int((counts[level] / biggest) * (height - 90))
            y1 = height - 40
            self.canvas.create_rectangle(x0, y1 - bar_h, x0 + 80, y1, fill=RISK_COLORS[level], outline="")
            self.canvas.create_text(x0 + 40, y1 - bar_h - 12, text=str(counts[level]), font=("Segoe UI", 11, "bold"))
            self.canvas.create_text(x0 + 40, y1 + 16, text=level, font=("Segoe UI", 10))

        self.stats_tree.delete(*self.stats_tree.get_children())
        for subject, s in self.manager.subject_stats().items():
            self.stats_tree.insert("", "end", values=(
                subject, f"{s['mean']:.1f}", f"{s['median']:.1f}", f"{s['std']:.1f}",
                f"{s['min']:.0f}", f"{s['max']:.0f}"))

    def export_report(self):
        path = filedialog.asksaveasfilename(
            defaultextension=".csv", initialdir=BASE_DIR, initialfile="risk_report.csv",
            filetypes=[("CSV files", "*.csv")])
        if not path:
            return
        try:
            count = self.manager.export_report(path)
            self.say(f"Exported {count} students to {os.path.basename(path)}.")
            messagebox.showinfo("Report exported", f"Saved {count} rows to:\n{path}")
        except KNOWN_ERRORS as err:
            self.show_error(err)

    # ------------------------------------------------------------ students tab
    def build_students_tab(self):
        left = ttk.Frame(self.tab_students)
        left.pack(side="left", fill="both", expand=True, padx=8, pady=8)

        search = ttk.Frame(left)
        search.pack(fill="x", pady=(0, 6))
        ttk.Label(search, text="Search (ID / name / district):").pack(side="left")
        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", lambda *_: self.refresh_student_table())
        ttk.Entry(search, textvariable=self.search_var, width=24).pack(side="left", padx=6)
        ttk.Label(search, text="Risk:").pack(side="left")
        self.risk_filter = tk.StringVar(value="All")
        box = ttk.Combobox(search, textvariable=self.risk_filter, state="readonly",
                           values=("All",) + RISK_LEVELS, width=8)
        box.pack(side="left", padx=6)
        box.bind("<<ComboboxSelected>>", lambda _e: self.refresh_student_table())

        cols = ("ID", "Name", "Class", "District", "Avg", "Attend %", "Risk")
        frame, self.student_tree = make_tree(left, cols, (60, 150, 50, 90, 55, 70, 70), height=20)
        frame.pack(fill="both", expand=True)
        self.student_tree.bind("<<TreeviewSelect>>", self.on_student_select)
        for level, color in RISK_COLORS.items():
            self.student_tree.tag_configure(level, foreground=color)

        form = ttk.LabelFrame(self.tab_students, text="Student form")
        form.pack(side="right", fill="y", padx=8, pady=8)
        self.student_vars = {}
        fields = (("student_id", "Student ID"), ("name", "Name"), ("class_level", "Class (6-12)"),
                  ("district", "District"), ("monthly_income", "Monthly income (BDT)"),
                  ("attendance", "Attendance %"))
        row = 0
        for key, label in fields:
            ttk.Label(form, text=label).grid(row=row, column=0, sticky="w", padx=6, pady=2)
            self.student_vars[key] = tk.StringVar()
            ttk.Entry(form, textvariable=self.student_vars[key], width=22).grid(row=row, column=1, padx=6, pady=2)
            row += 1
        ttk.Separator(form).grid(row=row, column=0, columnspan=2, sticky="ew", pady=4); row += 1
        self.score_vars = {}
        for subject in SUBJECTS:
            ttk.Label(form, text=f"{subject} (0-100)").grid(row=row, column=0, sticky="w", padx=6, pady=2)
            self.score_vars[subject] = tk.StringVar()
            ttk.Entry(form, textvariable=self.score_vars[subject], width=22).grid(row=row, column=1, padx=6, pady=2)
            row += 1
        ttk.Separator(form).grid(row=row, column=0, columnspan=2, sticky="ew", pady=4); row += 1
        ttk.Label(form, text="Support needed:").grid(row=row, column=0, columnspan=2, sticky="w", padx=6); row += 1
        self.need_vars = {}
        for cat in CATEGORIES:
            self.need_vars[cat] = tk.BooleanVar()
            ttk.Checkbutton(form, text=cat, variable=self.need_vars[cat]).grid(
                row=row, column=0, columnspan=2, sticky="w", padx=14); row += 1
        buttons = ttk.Frame(form)
        buttons.grid(row=row, column=0, columnspan=2, pady=8)
        ttk.Button(buttons, text="Add", command=self.add_student).grid(row=0, column=0, padx=2)
        ttk.Button(buttons, text="Update", command=self.update_student).grid(row=0, column=1, padx=2)
        ttk.Button(buttons, text="Delete", command=self.delete_student).grid(row=0, column=2, padx=2)
        ttk.Button(buttons, text="Clear", command=self.clear_student_form).grid(row=0, column=3, padx=2)

    def read_student_form(self):
        return {
            **{key: var.get() for key, var in self.student_vars.items()},
            "scores": {sub: var.get() for sub, var in self.score_vars.items()},
            "needs": [cat for cat, var in self.need_vars.items() if var.get()],
        }

    def clear_student_form(self):
        for var in self.student_vars.values():
            var.set("")
        for var in self.score_vars.values():
            var.set("")
        for var in self.need_vars.values():
            var.set(False)
        self.student_tree.selection_remove(self.student_tree.selection())

    def on_student_select(self, _event=None):
        selected = self.student_tree.selection()
        if not selected:
            return
        student_id = self.student_tree.item(selected[0])["values"][0]
        try:
            s = self.manager.find_student(student_id)
        except RecordNotFoundError as err:
            self.show_error(err)
            return
        self.student_vars["student_id"].set(s.student_id)
        self.student_vars["name"].set(s.name)
        self.student_vars["class_level"].set(str(s.class_level))
        self.student_vars["district"].set(s.district)
        self.student_vars["monthly_income"].set(f"{s.monthly_income:g}")
        self.student_vars["attendance"].set(f"{s.attendance:g}")
        for sub in SUBJECTS:
            self.score_vars[sub].set(f"{s.scores[sub]:g}")
        for cat in CATEGORIES:
            self.need_vars[cat].set(cat in s.needs)

    def refresh_student_table(self):
        self.student_tree.delete(*self.student_tree.get_children())
        for s in self.manager.search_students(self.search_var.get(), self.risk_filter.get()):
            level = analysis.risk_assessment(s)[1]
            self.student_tree.insert("", "end", tags=(level,), values=(
                s.student_id, s.name, s.class_level, s.district,
                f"{s.average_score():.1f}", f"{s.attendance:g}", level))

    def add_student(self):
        try:
            s = self.manager.add_student(self.read_student_form())
        except KNOWN_ERRORS as err:
            self.show_error(err)
            return
        self.say(f"Added {s}. Data saved.")
        self.clear_student_form()
        self.refresh_all()

    def update_student(self):
        try:
            s = self.manager.update_student(self.read_student_form())
        except KNOWN_ERRORS as err:
            self.show_error(err)
            return
        self.say(f"Updated {s}. Data saved.")
        self.refresh_all()

    def delete_student(self):
        student_id = self.student_vars["student_id"].get()
        if not student_id.strip():
            self.show_error("Select a student (or type an ID) to delete.")
            return
        if not messagebox.askyesno("Confirm delete", f"Delete student {student_id.upper()}?"):
            return
        try:
            s = self.manager.delete_student(student_id)
        except KNOWN_ERRORS as err:
            self.show_error(err)
            return
        self.say(f"Deleted {s}. Data saved.")
        self.clear_student_form()
        self.refresh_all()

    # ------------------------------------------------------------ analysis tab
    def build_analysis_tab(self):
        top = ttk.Frame(self.tab_analysis)
        top.pack(fill="x", padx=10, pady=10)
        ttk.Label(top, text="Choose student:").pack(side="left")
        self.analysis_choice = tk.StringVar()
        self.analysis_box = ttk.Combobox(top, textvariable=self.analysis_choice, state="readonly", width=40)
        self.analysis_box.pack(side="left", padx=8)
        self.analysis_box.bind("<<ComboboxSelected>>", lambda _e: self.run_analysis())
        ttk.Button(top, text="Analyze", command=self.run_analysis).pack(side="left")

        self.risk_label = ttk.Label(self.tab_analysis, text="Select a student to see risk, gaps and support.",
                                    font=("Segoe UI", 11, "bold"), justify="left", wraplength=1050)
        self.risk_label.pack(anchor="w", padx=12, pady=4)

        gap_box = ttk.LabelFrame(self.tab_analysis, text="Learning gaps (vs. classmates)")
        gap_box.pack(fill="x", padx=10, pady=4)
        cols = ("Subject", "Score", "Class mean", "Gap", "Status")
        frame, self.gap_tree = make_tree(gap_box, cols, (140, 80, 100, 80, 120), height=5)
        frame.pack(fill="x", padx=6, pady=6)
        self.gap_tree.tag_configure("WEAK", foreground=RISK_COLORS["High"])
        self.gap_tree.tag_configure("Below peers", foreground=RISK_COLORS["Medium"])

        res_box = ttk.LabelFrame(self.tab_analysis, text="Recommended support (open & eligible)")
        res_box.pack(fill="both", expand=True, padx=10, pady=4)
        cols = ("ID", "Opportunity", "Category", "Provider", "Deadline", "Why recommended")
        frame, self.match_tree = make_tree(res_box, cols, (55, 230, 120, 160, 85, 330), height=8)
        frame.pack(fill="both", expand=True, padx=6, pady=6)

    def refresh_analysis_choices(self):
        values = [str(s) for s in self.manager.students]
        self.analysis_box["values"] = values
        if self.analysis_choice.get() not in values:
            self.analysis_choice.set("")

    def run_analysis(self):
        choice = self.analysis_choice.get()
        if not choice:
            self.show_error("Please choose a student first.")
            return
        student_id = choice.split(" - ")[0]
        try:
            result = self.manager.analyze_student(student_id)
        except KNOWN_ERRORS as err:
            self.show_error(err)
            return
        reasons = "; ".join(result["reasons"]) or "no risk indicators"
        self.risk_label.config(
            text=f"Risk: {result['level']} ({result['points']} points)  -  {reasons}",
            foreground=RISK_COLORS[result["level"]])

        self.gap_tree.delete(*self.gap_tree.get_children())
        for subject, score, mean, gap, status in result["gaps"]:
            self.gap_tree.insert("", "end", tags=(status,), values=(
                subject, f"{score:g}", f"{mean:.1f}", f"{gap:+.1f}", status))

        self.match_tree.delete(*self.match_tree.get_children())
        for res, _score, why in result["matches"]:
            self.match_tree.insert("", "end", values=(
                res.resource_id, res.title, res.category, res.provider,
                res.deadline or "Open", ", ".join(why)))
        if not result["matches"]:
            self.say("No open, eligible resources match this student right now.")
        else:
            self.say(f"Found {len(result['matches'])} recommended resource(s).")

    # ------------------------------------------------------------ resources tab
    def build_resources_tab(self):
        left = ttk.Frame(self.tab_resources)
        left.pack(side="left", fill="both", expand=True, padx=8, pady=8)
        cols = ("ID", "Title", "Category", "Classes", "Max income", "Deadline", "Subject")
        frame, self.resource_tree = make_tree(left, cols, (55, 230, 110, 60, 80, 85, 90), height=20)
        frame.pack(fill="both", expand=True)
        self.resource_tree.bind("<<TreeviewSelect>>", self.on_resource_select)

        form = ttk.LabelFrame(self.tab_resources, text="Resource form")
        form.pack(side="right", fill="y", padx=8, pady=8)
        self.resource_vars = {}
        fields = (("resource_id", "Resource ID"), ("title", "Title"), ("category", "Category"),
                  ("provider", "Provider"), ("min_class", "Min class"), ("max_class", "Max class"),
                  ("max_income", "Max income (blank = none)"), ("deadline", "Deadline (YYYY-MM-DD)"),
                  ("target_subject", "Target subject (optional)"), ("description", "Description"))
        for row, (key, label) in enumerate(fields):
            ttk.Label(form, text=label).grid(row=row, column=0, sticky="w", padx=6, pady=2)
            self.resource_vars[key] = tk.StringVar()
            if key == "category":
                widget = ttk.Combobox(form, textvariable=self.resource_vars[key], values=CATEGORIES,
                                      state="readonly", width=20)
            elif key == "target_subject":
                widget = ttk.Combobox(form, textvariable=self.resource_vars[key],
                                      values=("",) + SUBJECTS, state="readonly", width=20)
            else:
                widget = ttk.Entry(form, textvariable=self.resource_vars[key], width=23)
            widget.grid(row=row, column=1, padx=6, pady=2)
        buttons = ttk.Frame(form)
        buttons.grid(row=len(fields), column=0, columnspan=2, pady=8)
        ttk.Button(buttons, text="Add", command=self.add_resource).grid(row=0, column=0, padx=3)
        ttk.Button(buttons, text="Delete", command=self.delete_resource).grid(row=0, column=1, padx=3)
        ttk.Button(buttons, text="Clear", command=self.clear_resource_form).grid(row=0, column=2, padx=3)

    def clear_resource_form(self):
        for var in self.resource_vars.values():
            var.set("")

    def on_resource_select(self, _event=None):
        selected = self.resource_tree.selection()
        if not selected:
            return
        rid = str(self.resource_tree.item(selected[0])["values"][0])
        for r in self.manager.resources:
            if r.resource_id == rid:
                data = r.to_dict()
                for key, var in self.resource_vars.items():
                    value = data.get(key)
                    var.set("" if value is None else str(value))
                break

    def refresh_resource_table(self):
        self.resource_tree.delete(*self.resource_tree.get_children())
        for r in self.manager.resources:
            income = "-" if r.max_income is None else f"{r.max_income:g}"
            deadline = r.deadline or "Open"
            if not r.is_open():
                deadline += " (closed)"
            self.resource_tree.insert("", "end", values=(
                r.resource_id, r.title, r.category, f"{r.min_class}-{r.max_class}",
                income, deadline, r.target_subject or "Any"))

    def add_resource(self):
        try:
            r = self.manager.add_resource({k: v.get() for k, v in self.resource_vars.items()})
        except KNOWN_ERRORS as err:
            self.show_error(err)
            return
        self.say(f"Added resource {r.resource_id}. Data saved.")
        self.clear_resource_form()
        self.refresh_all()

    def delete_resource(self):
        rid = self.resource_vars["resource_id"].get()
        if not rid.strip():
            self.show_error("Select a resource (or type an ID) to delete.")
            return
        if not messagebox.askyesno("Confirm delete", f"Delete resource {rid.upper()}?"):
            return
        try:
            self.manager.delete_resource(rid)
        except KNOWN_ERRORS as err:
            self.show_error(err)
            return
        self.say(f"Deleted resource {rid.upper()}. Data saved.")
        self.clear_resource_form()
        self.refresh_all()
