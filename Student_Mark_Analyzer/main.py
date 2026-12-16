import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import json
import os
import csv

import numpy as np
import pandas as pd

from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg


# =========================================================
# 1. CONFIGURATION
# =========================================================

APP_NAME = "Student Analytics Pro"
DATA_FILE = "students.json"
EXPORT_DIR = "exports"

SUBJECTS = [
    "English",
    "Mathematics",
    "Science",
    "Computer",
    "Social Studies"
]

BG = "#F1F5F9"
SIDEBAR = "#172554"
PRIMARY = "#2563EB"
WHITE = "#FFFFFF"
TEXT = "#1E293B"
MUTED = "#64748B"
GREEN = "#16A34A"
RED = "#DC2626"

os.makedirs(EXPORT_DIR, exist_ok=True)


# =========================================================
# 2. JSON STORAGE SYSTEM (NO SQL)
# =========================================================

def load_students():

    if not os.path.exists(DATA_FILE):
        return []

    try:
        with open(DATA_FILE, "r", encoding="utf-8") as file:
            data = json.load(file)

        if not isinstance(data, list):
            raise ValueError("Invalid student data format.")

        return data

    except (json.JSONDecodeError, OSError, ValueError) as error:

        messagebox.showerror(
            "Storage Error",
            f"Could not read student records:\n{error}"
        )

        return []


def save_students():

    temp_file = DATA_FILE + ".tmp"

    try:
        with open(temp_file, "w", encoding="utf-8") as file:
            json.dump(students, file, indent=4)

        os.replace(temp_file, DATA_FILE)

    except OSError as error:

        messagebox.showerror(
            "Storage Error",
            f"Could not save records:\n{error}"
        )


students = load_students()


# =========================================================
# 3. ACADEMIC CALCULATIONS
# =========================================================

def get_marks(student):

    return [student[s] for s in SUBJECTS]


def calculate_result(marks):

    total = sum(marks)
    percentage = total / len(SUBJECTS)

    if percentage >= 90:
        grade = "A+"
    elif percentage >= 80:
        grade = "A"
    elif percentage >= 70:
        grade = "B"
    elif percentage >= 60:
        grade = "C"
    elif percentage >= 50:
        grade = "D"
    else:
        grade = "F"

    result = (
        "PASS" if all(mark >= 35 for mark in marks)
        else "FAIL"
    )

    return total, percentage, grade, result


def student_statistics(student):

    marks = get_marks(student)

    total, percentage, grade, result = (
        calculate_result(marks)
    )

    return {
        "total": total,
        "percentage": percentage,
        "grade": grade,
        "result": result,
        "average": np.mean(marks),
        "highest": SUBJECTS[int(np.argmax(marks))],
        "lowest": SUBJECTS[int(np.argmin(marks))],
        "passed_subjects": sum(m >= 35 for m in marks)
    }


def get_class_statistics():

    if not students:
        return None

    percentages = [
        student_statistics(s)["percentage"]
        for s in students
    ]

    attendance = [
        s["attendance"] for s in students
    ]

    passed = sum(
        student_statistics(s)["result"] == "PASS"
        for s in students
    )

    return {
        "count": len(students),
        "average": float(np.mean(percentages)),
        "highest": float(max(percentages)),
        "lowest": float(min(percentages)),
        "attendance": float(np.mean(attendance)),
        "passed": passed,
        "failed": len(students) - passed
    }


# =========================================================
# 4. MAIN WINDOW
# =========================================================

root = tk.Tk()

root.title(APP_NAME)
root.geometry("1400x850")
root.minsize(1100, 700)
root.configure(bg=BG)

style = ttk.Style()
style.theme_use("clam")

style.configure(
    "Treeview",
    background=WHITE,
    foreground=TEXT,
    rowheight=32,
    fieldbackground=WHITE,
    font=("Segoe UI", 10)
)

style.configure(
    "Treeview.Heading",
    background="#E2E8F0",
    foreground=TEXT,
    font=("Segoe UI", 10, "bold")
)

style.map(
    "Treeview",
    background=[("selected", "#BFDBFE")],
    foreground=[("selected", TEXT)]
)


# =========================================================
# 5. MAIN LAYOUT
# =========================================================

sidebar = tk.Frame(
    root,
    bg=SIDEBAR,
    width=235
)

sidebar.pack(side="left", fill="y")
sidebar.pack_propagate(False)

content = tk.Frame(
    root,
    bg=BG
)

content.pack(
    side="right",
    fill="both",
    expand=True
)


# =========================================================
# 6. COMMON GUI FUNCTIONS
# =========================================================

def clear_content():

    for widget in content.winfo_children():
        widget.destroy()


def label(parent, text, size=11,
          color=TEXT, bold=False):

    return tk.Label(
        parent,
        text=text,
        bg=parent.cget("bg"),
        fg=color,
        font=(
            "Segoe UI",
            size,
            "bold" if bold else "normal"
        )
    )


def button(parent, text, command,
           color=PRIMARY, width=18):

    return tk.Button(
        parent,
        text=text,
        command=command,
        bg=color,
        fg=WHITE,
        activebackground=color,
        activeforeground=WHITE,
        font=("Segoe UI", 10, "bold"),
        relief="flat",
        cursor="hand2",
        width=width,
        pady=9
    )


def card(parent, title, value, color=PRIMARY):

    frame = tk.Frame(
        parent,
        bg=WHITE,
        padx=18,
        pady=16,
        highlightbackground="#E2E8F0",
        highlightthickness=1
    )

    label(
        frame, title, 10, MUTED, True
    ).pack(anchor="w")

    tk.Label(
        frame,
        text=str(value),
        bg=WHITE,
        fg=color,
        font=("Segoe UI", 23, "bold")
    ).pack(anchor="w", pady=8)

    return frame


def header(title, subtitle):

    frame = tk.Frame(content, bg=BG)

    frame.pack(
        fill="x",
        padx=28,
        pady=(22, 15)
    )

    label(
        frame, title, 22, TEXT, True
    ).pack(anchor="w")

    label(
        frame, subtitle, 10, MUTED
    ).pack(anchor="w", pady=5)


def show_page(page):

    pages = {
        "Overview": show_overview,
        "Students": show_students,
        "Class Analytics": show_class_analytics,
        "Rankings": show_rankings
    }

    pages[page]()


# =========================================================
# 7. CHART GENERATOR
# =========================================================

def create_chart(
    parent,
    title,
    labels,
    values,
    chart_type="bar"
):

    frame = tk.Frame(parent, bg=WHITE)

    label(
        frame, title, 13, TEXT, True
    ).pack(anchor="w", padx=12, pady=10)

    fig = Figure(figsize=(5.2, 3.0), dpi=90)
    ax = fig.add_subplot(111)

    if chart_type == "bar":

        bars = ax.bar(
            labels,
            values,
            color="#3B82F6",
            width=0.6
        )

        ax.bar_label(bars, fmt="%.1f", padding=3)
        ax.set_ylim(0, 110)
        ax.set_ylabel("Marks / Percentage")
        ax.tick_params(axis="x", rotation=15)

    elif chart_type == "pie":

        if sum(values) > 0:

            ax.pie(
                values,
                labels=labels,
                autopct="%1.1f%%",
                startangle=90
            )

        else:
            ax.text(
                0.5, 0.5,
                "No data available",
                ha="center",
                va="center"
            )

    elif chart_type == "line":

        ax.plot(
            labels,
            values,
            marker="o",
            color="#2563EB",
            linewidth=2
        )

        ax.set_ylim(0, 110)
        ax.set_ylabel("Percentage")

    fig.tight_layout()

    canvas = FigureCanvasTkAgg(
        fig,
        master=frame
    )

    canvas.draw()

    canvas.get_tk_widget().pack(
        fill="both",
        expand=True,
        padx=5,
        pady=5
    )

    return frame


# =========================================================
# 8. SIDEBAR
# =========================================================

tk.Label(
    sidebar,
    text="STUDENT\nANALYTICS",
    bg=SIDEBAR,
    fg=WHITE,
    font=("Segoe UI", 19, "bold"),
    justify="left"
).pack(anchor="w", padx=23, pady=30)

tk.Label(
    sidebar,
    text="ACADEMIC MANAGEMENT",
    bg=SIDEBAR,
    fg="#93C5FD",
    font=("Segoe UI", 8, "bold")
).pack(anchor="w", padx=23, pady=8)


def sidebar_button(text):

    tk.Button(
        sidebar,
        text="   " + text,
        command=lambda: show_page(text),
        bg=SIDEBAR,
        fg=WHITE,
        activebackground="#1E40AF",
        activeforeground=WHITE,
        font=("Segoe UI", 11),
        relief="flat",
        anchor="w",
        cursor="hand2",
        pady=13
    ).pack(fill="x", padx=10, pady=3)


sidebar_button("Overview")
sidebar_button("Students")
sidebar_button("Class Analytics")
sidebar_button("Rankings")

tk.Frame(
    sidebar,
    bg="#334155",
    height=1
).pack(fill="x", padx=20, pady=25)

tk.Label(
    sidebar,
    text="JSON STORAGE\nVERSION 3.0",
    bg=SIDEBAR,
    fg="#94A3B8",
    font=("Segoe UI", 9),
    justify="left"
).pack(side="bottom", anchor="w", padx=20, pady=20)


# =========================================================
# 9. OVERVIEW DASHBOARD
# =========================================================

def show_overview():

    clear_content()

    header(
        "Academic Overview",
        "Monitor student performance and academic progress."
    )

    stats = get_class_statistics()

    if stats is None:

        count = 0
        average = 0
        passed = 0
        attendance = 0

    else:

        count = stats["count"]
        average = stats["average"]
        passed = stats["passed"]
        attendance = stats["attendance"]

    cards = tk.Frame(content, bg=BG)
    cards.pack(fill="x", padx=20)

    card_data = [
        ("Total Students", count, PRIMARY),
        ("Class Average", f"{average:.2f}%", GREEN),
        ("Students Passed", passed, "#7C3AED"),
        ("Avg Attendance", f"{attendance:.1f}%", "#D97706")
    ]

    for title_text, value, color in card_data:

        card(
            cards, title_text, value, color
        ).pack(
            side="left",
            fill="both",
            expand=True,
            padx=7
        )

    # Search panel

    search_box = tk.Frame(
        content,
        bg=WHITE,
        padx=18,
        pady=15
    )

    search_box.pack(
        fill="x",
        padx=28,
        pady=20
    )

    label(
        search_box,
        "INDIVIDUAL STUDENT ANALYSIS",
        12,
        TEXT,
        True
    ).pack(anchor="w")

    search_row = tk.Frame(search_box, bg=WHITE)
    search_row.pack(fill="x", pady=10)

    search_entry = tk.Entry(
        search_row,
        font=("Segoe UI", 12),
        width=35,
        relief="solid",
        bd=1
    )

    search_entry.pack(
        side="left",
        padx=(0, 10),
        ipady=7
    )

    def find_student():

        query = search_entry.get().strip().lower()

        if not query:

            messagebox.showwarning(
                "Search",
                "Enter a student name or roll number."
            )
            return

        matches = [
            s for s in students
            if query == s["roll"].lower()
            or query in s["name"].lower()
        ]

        if not matches:

            messagebox.showinfo(
                "Not Found",
                "No matching student found."
            )
            return

        if len(matches) > 1:

            messagebox.showinfo(
                "Multiple Matches",
                "Multiple students found. "
                "Please search using the exact roll number."
            )
            return

        show_individual(matches[0])

    button(
        search_row,
        "SEARCH STUDENT",
        find_student
    ).pack(side="left")

    # Charts

    charts = tk.Frame(content, bg=BG)
    charts.pack(
        fill="both",
        expand=True,
        padx=20,
        pady=5
    )

    subject_averages = []

    for subject in SUBJECTS:

        values = [
            s[subject] for s in students
        ]

        subject_averages.append(
            float(np.mean(values)) if values else 0
        )

    passed = stats["passed"] if stats else 0
    failed = stats["failed"] if stats else 0

    chart1 = create_chart(
        charts,
        "Subject-wise Class Average",
        ["English", "Maths", "Science", "Computer", "Social"],
        subject_averages
    )

    chart2 = create_chart(
        charts,
        "Academic Result Distribution",
        ["Passed", "Failed"],
        [passed, failed],
        "pie"
    )

    chart1.pack(
        side="left",
        fill="both",
        expand=True,
        padx=8
    )

    chart2.pack(
        side="left",
        fill="both",
        expand=True,
        padx=8
    )

    # Topper

    if students:

        eligible = [
            s for s in students
            if student_statistics(s)["result"] == "PASS"
        ]

        if eligible:

            topper = max(
                eligible,
                key=lambda s: student_statistics(s)["percentage"]
            )

            topper_percentage = (
                student_statistics(topper)["percentage"]
            )

            tk.Label(
                content,
                text=(
                    f"TOP PERFORMER: {topper['name']} "
                    f"| {topper_percentage:.2f}%"
                ),
                bg="#DCFCE7",
                fg="#166534",
                font=("Segoe UI", 12, "bold"),
                pady=12
            ).pack(fill="x", padx=28, pady=12)


# =========================================================
# 10. STUDENT MANAGEMENT
# =========================================================

def show_students():

    clear_content()

    header(
        "Student Management",
        "Add, edit, search and manage student records."
    )

    body = tk.Frame(content, bg=BG)

    body.pack(
        fill="both",
        expand=True,
        padx=22,
        pady=5
    )

    # Form

    form = tk.Frame(
        body,
        bg=WHITE,
        padx=16,
        pady=15
    )

    form.pack(
        side="left",
        fill="y",
        padx=(0, 12)
    )

    label(
        form, "STUDENT DETAILS", 13, TEXT, True
    ).pack(anchor="w", pady=8)

    fields = [
        "Roll Number",
        "Student Name",
        "Class",
        "Attendance (%)"
    ]

    entries = {}

    for field in fields:

        label(
            form, field, 10, MUTED, True
        ).pack(anchor="w", pady=(7, 3))

        entry = tk.Entry(
            form,
            font=("Segoe UI", 10),
            width=25,
            relief="solid",
            bd=1
        )

        entry.pack(ipady=5)

        entries[field] = entry

    label(
        form,
        "SUBJECT MARKS (OUT OF 100)",
        10,
        TEXT,
        True
    ).pack(anchor="w", pady=12)

    mark_entries = {}

    for subject in SUBJECTS:

        label(
            form, subject, 9, MUTED
        ).pack(anchor="w", pady=(4, 2))

        entry = tk.Entry(
            form,
            font=("Segoe UI", 10),
            width=25,
            relief="solid",
            bd=1
        )

        entry.pack(ipady=4)
        mark_entries[subject] = entry

    # Records panel

    table_panel = tk.Frame(body, bg=WHITE)

    table_panel.pack(
        side="right",
        fill="both",
        expand=True
    )

    label(
        table_panel,
        "REGISTERED STUDENTS",
        14,
        TEXT,
        True
    ).pack(anchor="w", padx=15, pady=15)

    tree = ttk.Treeview(
        table_panel,
        columns=(
            "Roll",
            "Name",
            "Class",
            "Percentage",
            "Grade",
            "Attendance"
        ),
        show="headings"
    )

    for col in tree["columns"]:

        tree.heading(col, text=col)
        tree.column(
            col,
            width=105,
            anchor="center"
        )

    tree.pack(
        fill="both",
        expand=True,
        padx=10,
        pady=10
    )

    # Clear form

    def clear_form():

        for entry in entries.values():
            entry.delete(0, tk.END)

        for entry in mark_entries.values():
            entry.delete(0, tk.END)

        tree.selection_remove(tree.selection())

    # Refresh table

    def refresh():

        tree.delete(*tree.get_children())

        for s in students:

            result = student_statistics(s)

            tree.insert(
                "",
                "end",
                values=(
                    s["roll"],
                    s["name"],
                    s["class_name"],
                    f"{result['percentage']:.2f}%",
                    result["grade"],
                    f"{s['attendance']:.1f}%"
                )
            )

    # Save student

    def save_student():

        roll = entries["Roll Number"].get().strip()
        name = entries["Student Name"].get().strip()
        class_name = entries["Class"].get().strip()

        if not roll or not name or not class_name:

            messagebox.showerror(
                "Missing Details",
                "Please fill all student details."
            )
            return

        try:

            attendance = float(
                entries["Attendance (%)"].get()
            )

            marks = [
                int(mark_entries[s].get())
                for s in SUBJECTS
            ]

            if not 0 <= attendance <= 100:
                raise ValueError

            if any(m < 0 or m > 100 for m in marks):
                raise ValueError

        except ValueError:

            messagebox.showerror(
                "Invalid Input",
                "Attendance must be between 0 and 100.\n"
                "All subject marks must be integers between 0 and 100."
            )
            return

        student = {
            "roll": roll,
            "name": name,
            "class_name": class_name,
            "attendance": attendance
        }

        for subject, mark in zip(SUBJECTS, marks):
            student[subject] = mark

        existing = next(
            (s for s in students if s["roll"].lower() == roll.lower()),
            None
        )

        if existing:

            index = students.index(existing)
            students[index] = student
            action = "updated"

        else:

            students.append(student)
            action = "added"

        save_students()

        messagebox.showinfo(
            "Success",
            f"Student record {action} successfully!"
        )

        clear_form()
        refresh()

    # Select record to edit

    def select_student(event):

        selected = tree.selection()

        if not selected:
            return

        roll = tree.item(
            selected[0], "values"
        )[0]

        student = next(
            (s for s in students if s["roll"] == roll),
            None
        )

        if student is None:
            return

        clear_form()

        values = [
            student["roll"],
            student["name"],
            student["class_name"],
            student["attendance"]
        ]

        for entry, value in zip(
            entries.values(), values
        ):

            entry.insert(0, str(value))

        for subject in SUBJECTS:

            mark_entries[subject].insert(
                0, str(student[subject])
            )

    # Delete record

    def delete_student():

        selected = tree.selection()

        if not selected: