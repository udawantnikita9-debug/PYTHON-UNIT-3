"""Student Record and Academic Management System - Version 3
A modular, file-based console application for student records, marks,
attendance, and report cards. Run with: python student_management.py
"""

import json
import re
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "student_data"
REPORT_DIR = BASE_DIR / "reports"
DATA_FILE = DATA_DIR / "students.json"


def load_data():
    """Load student records from JSON; return an empty list if none exist."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    if not DATA_FILE.exists():
        return []
    try:
        with DATA_FILE.open("r", encoding="utf-8") as file:
            records = json.load(file)
        if not isinstance(records, list):
            raise ValueError("The student data file must contain a list.")
        return records
    except (json.JSONDecodeError, OSError, ValueError) as error:
        print(f"Could not load student data: {error}")
        return []


def save_data(students):
    """Save all student records to the persistent JSON data file."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    temp_file = DATA_FILE.with_suffix(".tmp")
    try:
        with temp_file.open("w", encoding="utf-8") as file:
            json.dump(students, file, indent=4, ensure_ascii=False)
        temp_file.replace(DATA_FILE)
        print("Student records saved.")
        return True
    except OSError as error:
        print(f"Could not save student data: {error}")
        return False


def find_student(students, roll_number):
    """Return the matching student record, or None if it is not found."""
    target = roll_number.strip().casefold()
    return next((student for student in students
                 if student.get("roll_number", "").casefold() == target), None)


def read_nonempty(prompt):
    """Read a non-empty text value."""
    while True:
        value = input(prompt).strip()
        if value:
            return value
        print("This field cannot be empty.")


def read_marks():
    """Read subject marks until the user enters a blank subject name."""
    marks = {}
    print("Enter subject marks (0-100). Leave the subject blank when finished.")
    while True:
        subject = input("Subject name: ").strip()
        if not subject:
            if marks:
                return marks
            print("Enter at least one subject.")
            continue
        if subject in marks:
            print("That subject has already been entered.")
            continue
        try:
            score = float(input(f"Marks for {subject}: ").strip())
        except ValueError:
            print("Enter marks as a number from 0 to 100.")
            continue
        if not 0 <= score <= 100:
            print("Marks must be between 0 and 100.")
            continue
        marks[subject] = score


def read_attendance():
    """Read attendance counts and ensure attended days do not exceed total."""
    while True:
        try:
            total = int(input("Total class days: ").strip())
            attended = int(input("Days attended: ").strip())
        except ValueError:
            print("Enter whole numbers for attendance.")
            continue
        if total < 0 or attended < 0 or attended > total:
            print("Attendance must be non-negative and attended days cannot exceed total days.")
            continue
        return {"attended": attended, "total": total}


def calculate_average(marks):
    """Calculate the mean of subject marks; return zero for no marks."""
    return sum(marks.values()) / len(marks) if marks else 0.0


def calculate_grade(average):
    """Convert an average percentage into a letter grade."""
    if average >= 90:
        return "A+"
    if average >= 80:
        return "A"
    if average >= 70:
        return "B"
    if average >= 60:
        return "C"
    if average >= 50:
        return "D"
    if average >= 35:
        return "E"
    return "F"


def attendance_percentage(attendance):
    """Calculate attendance percent, safely handling zero total days."""
    total = attendance.get("total", 0)
    return (attendance.get("attended", 0) / total * 100) if total else 0.0


def add_student(students):
    """Register a student and save the updated records."""
    print("\n--- Student Registration ---")
    roll = read_nonempty("Roll number: ")
    if find_student(students, roll):
        print("A student with that roll number already exists.")
        return
    name = read_nonempty("Student name: ")
    class_name = read_nonempty("Class/Program: ")
    marks = read_marks()
    attendance = read_attendance()
    students.append({"roll_number": roll, "name": name, "class_name": class_name,
                     "marks": marks, "attendance": attendance})
    save_data(students)
    print(f"Student {name} registered successfully.")


def search_student(students):
    """Find a student by roll number and display a concise summary."""
    roll = input("Enter roll number to search: ").strip()
    student = find_student(students, roll)
    if not student:
        print("Student record not found.")
        return None
    show_student(student)
    return student


def show_student(student):
    """Display student details, marks, average, grade, and attendance."""
    marks = student.get("marks", {})
    average = calculate_average(marks)
    attendance = student.get("attendance", {"attended": 0, "total": 0})
    print(f"\nRoll number : {student.get('roll_number', 'N/A')}")
    print(f"Name        : {student.get('name', 'N/A')}")
    print(f"Class       : {student.get('class_name', 'N/A')}")
    print("Marks       : " + (", ".join(f"{s}: {v:g}" for s, v in marks.items()) or "None"))
    print(f"Average     : {average:.2f}%")
    print(f"Grade       : {calculate_grade(average)}")
    print(f"Attendance  : {attendance.get('attended', 0)}/{attendance.get('total', 0)} "
          f"({attendance_percentage(attendance):.2f}%)")


def update_student(students):
    """Update a student's profile, marks, or attendance."""
    student = search_student(students)
    if not student:
        return
    print("1. Name   2. Class/Program   3. Marks   4. Attendance")
    choice = input("Choose information to update: ").strip()
    if choice == "1":
        student["name"] = read_nonempty("New name: ")
    elif choice == "2":
        student["class_name"] = read_nonempty("New class/program: ")
    elif choice == "3":
        student["marks"] = read_marks()
    elif choice == "4":
        student["attendance"] = read_attendance()
    else:
        print("Invalid update choice.")
        return
    save_data(students)
    print("Student record updated.")


def delete_student(students):
    """Delete a student record after confirmation."""
    roll = input("Enter roll number to delete: ").strip()
    student = find_student(students, roll)
    if not student:
        print("Student record not found.")
        return
    confirm = input(f"Delete {student['name']} ({student['roll_number']})? (y/n): ").strip().lower()
    if confirm == "y":
        students.remove(student)
        save_data(students)
        print("Student record deleted.")
    else:
        print("Deletion cancelled.")


def generate_report(student):
    """Create a readable report card string for a student."""
    marks = student.get("marks", {})
    average = calculate_average(marks)
    attendance = student.get("attendance", {"attended": 0, "total": 0})
    best = max(marks, key=marks.get) if marks else "N/A"
    lowest = min(marks, key=marks.get) if marks else "N/A"
    lines = [
        "STUDENT ACADEMIC REPORT", "=" * 30,
        f"Roll number: {student.get('roll_number', 'N/A')}",
        f"Name: {student.get('name', 'N/A')}",
        f"Class/Program: {student.get('class_name', 'N/A')}", "", "SUBJECT MARKS", "-" * 30,
    ]
    lines.extend(f"{subject}: {score:g}/100" for subject, score in sorted(marks.items()))
    lines.extend([
        "", f"Average: {average:.2f}%", f"Grade: {calculate_grade(average)}",
        f"Highest subject: {best}", f"Lowest subject: {lowest}",
        f"Attendance: {attendance.get('attended', 0)}/{attendance.get('total', 0)} "
        f"({attendance_percentage(attendance):.2f}%)",
    ])
    return "\n".join(lines)


def write_report_card(student):
    """Save one student's report card as a text file in the reports folder."""
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    safe_roll = re.sub(r"[^A-Za-z0-9_-]", "_", student.get("roll_number", "student"))
    report_file = REPORT_DIR / f"report_{safe_roll}.txt"
    try:
        report_file.write_text(generate_report(student), encoding="utf-8")
        print(f"Report card saved to: {report_file}")
    except OSError as error:
        print(f"Could not save report card: {error}")


def generate_all_reports(students):
    """Write report cards for all students."""
    if not students:
        print("No student records are available.")
        return
    for student in students:
        write_report_card(student)


def list_students(students):
    """List all student names, roll numbers, averages, and grades."""
    if not students:
        print("No student records are available.")
        return
    print(f"\n{'Roll Number':<18}{'Name':<26}{'Average':<12}{'Grade':<8}")
    print("-" * 64)
    for student in sorted(students, key=lambda item: item.get("name", "").casefold()):
        average = calculate_average(student.get("marks", {}))
        print(f"{student.get('roll_number', ''):<18}{student.get('name', ''):<26}"
              f"{average:>7.2f}%{'':<4}{calculate_grade(average):<8}")


def display_menu():
    """Display the application menu."""
    print("\n===== STUDENT RECORD AND ACADEMIC MANAGEMENT SYSTEM =====")
    print("1. Register student       2. Search student")
    print("3. Update student         4. Delete student")
    print("5. List all students      6. Generate one report card")
    print("7. Generate all reports   8. Save records")
    print("9. Exit")


def main():
    """Load saved records and run the menu-driven application."""
    students = load_data()
    print(f"Loaded {len(students)} student record(s).")
    actions = {
        "1": lambda: add_student(students),
        "2": lambda: search_student(students),
        "3": lambda: update_student(students),
        "4": lambda: delete_student(students),
        "5": lambda: list_students(students),
        "7": lambda: generate_all_reports(students),
        "8": lambda: save_data(students),
    }
    while True:
        display_menu()
        choice = input("Enter your choice (1-9): ").strip()
        if choice == "6":
            student = search_student(students)
            if student:
                print("\n" + generate_report(student))
                write_report_card(student)
        elif choice == "9":
            save_data(students)
            print("Goodbye. Your records are saved.")
            break
        elif choice in actions:
            actions[choice]()
        else:
            print("Invalid menu choice. Enter a number from 1 to 9.")


if __name__ == "__main__":
    main()

