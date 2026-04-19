# Student profile management system

import os
import matplotlib.pyplot as plt
import numpy as np

SUBJECTS = ["Math", "Science", "English", "Nepali", "Computer"]
PASS_MARK = 40  # Students below this average get a performance alert
#File handling functions
def read_file(filename):
    """Read all lines from a file and return as list."""
    try:
        with open(filename, "r") as f:
            return [line.strip() for line in f.readlines() if line.strip()]
    except FileNotFoundError:
        return []
    except IOError as e:
        print(f" [Error] Could not read {filename}: {e}")
        return []


def write_file(filename, lines):
    """Write a list of lines to a file."""
    try:
        with open(filename, "w") as f:
            for line in lines:
                f.write(line + "\n")
    except IOError as e:
        print(f" [Error] Could not write to {filename}: {e}")
#Helper Functions
def get_all_users():
    """Return dict of {id: (name, role)}"""
    users = {}
    for line in read_file("users.txt"):
        parts = line.split(",")
        if len(parts) == 3:
            uid, name, role = parts
            users[uid.strip()] = (name.strip(), role.strip())
    return users


def get_all_passwords():
    """Return dict of {id: password}"""
    passwords = {}
    for line in read_file("passwords.txt"):
        parts = line.split(",")
        if len(parts) == 2:
            passwords[parts[0].strip()] = parts[1].strip()
    return passwords


def get_grades(student_id):
    """Return list of grades for a student, or None."""
    try:
        for line in read_file("grades.txt"):
            parts = line.split(",")
            if parts[0].strip() == student_id:
                return [int(x) for x in parts[1:]]
    except ValueError as e:
        print(f" [Error] Invalid grade data for {student_id}: {e}")
    return None


def get_eca(student_id):
    """Return list of ECA activities for a student."""
    for line in read_file("eca.txt"):
        parts = line.split(",")
        if parts[0].strip() == student_id:
            return [x.strip() for x in parts[1:]]
    return []


def update_line_in_file(filename, key, new_line):
    """Replace the line starting with key in a file."""
    try:
        lines = read_file(filename)
        updated = []
        found = False
        for line in lines:
            if line.split(",")[0].strip() == key:
                updated.append(new_line)
                found = True
            else:
                updated.append(line)
        if not found:
            updated.append(new_line)
        write_file(filename, updated)
    except Exception as e:
        print(f" [Error] Could not update {filename}: {e}")


def delete_line_from_file(filename, key):
    """Delete the line starting with key from a file."""
    try:
        lines = read_file(filename)
        updated = [line for line in lines if line.split(",")[0].strip() != key]
        write_file(filename, updated)
    except Exception as e:
        print(f" [Error] Could not delete from {filename}: {e}")


def print_line():
    print("-" * 50)


def print_header(title):
    print("\n" + "=" * 50)
    print(f" {title}")
    print("=" * 50)
#Base Class which is user
class User:
    def __init__(self, user_id, name, role):
        self.user_id = user_id
        self.name = name
        self.role = role

    def display_profile(self):
        print_header("My Profile")
        print(f" ID   : {self.user_id}")
        print(f" Name : {self.name}")
        print(f" Role : {self.role.capitalize()}")
        print_line()

    def update_name(self):
        print_header("Update Name")
        try:
            new_name = input(" Enter new name: ").strip()
            if new_name:
                users = read_file("users.txt")
                updated = []
                for line in users:
                    parts = line.split(",")
                    if parts[0].strip() == self.user_id:
                        updated.append(f"{self.user_id},{new_name},{self.role}")
                        self.name = new_name
                    else:
                        updated.append(line)
                write_file("users.txt", updated)
                print(f" Name updated to: {self.name}")
            else:
                print(" Name cannot be empty.")
        except Exception as e:
            print(f" [Error] Could not update name: {e}")

    def update_password(self):
        """Allow user to change their own password."""
        print_header("Update Password")
        try:
            current = input(" Enter current password: ").strip()
            passwords = get_all_passwords()
            if passwords.get(self.user_id) != current:
                print(" Incorrect current password.")
                return
            new_pass = input(" Enter new password: ").strip()
            if not new_pass:
                print(" Password cannot be empty.")
                return
            confirm = input(" Confirm new password: ").strip()
            if new_pass != confirm:
                print(" Passwords do not match.")
                return
            update_line_in_file("passwords.txt", self.user_id, f"{self.user_id},{new_pass}")
            print(" Password updated successfully!")
        except Exception as e:
            print(f" [Error] Could not update password: {e}")
#Inherit of class extracted from the user given above
class Student(User):
    def __init__(self, user_id, name):
        super().__init__(user_id, name, "student")

    def view_grades(self):
        print_header("My Grades")
        try:
            grades = get_grades(self.user_id)
            if grades:
                total = 0
                for i, subject in enumerate(SUBJECTS):
                    print(f" {subject:<12}: {grades[i]}")
                    total += grades[i]
                print_line()
                avg = total / len(grades)
                print(f" Average : {avg:.1f}")
                print(f" Total   : {total}")
                if avg < PASS_MARK:
                    print(f"\n WARNING: Your average is below {PASS_MARK}. Please seek help!")
            else:
                print(" No grades found.")
        except Exception as e:
            print(f" [Error] Could not load grades: {e}")
        print_line()

    def view_eca(self):
        print_header("My ECA Activities")
        activities = get_eca(self.user_id)
        if activities:
            for i, act in enumerate(activities, 1):
                print(f" {i}. {act}")
        else:
            print(" No ECA activities found.")
        print_line()

    def plot_my_grades(self):
        """Show a bar chart of this student's grades."""
        print_header("My Grade Chart")
        try:
            grades = get_grades(self.user_id)
            if not grades:
                print(" No grades to plot.")
                return
            colors = ["green" if g >= PASS_MARK else "red" for g in grades]
            plt.figure(figsize=(8, 5))
            bars = plt.bar(SUBJECTS, grades, color=colors, edgecolor="black")
            plt.axhline(y=PASS_MARK, color="orange", linestyle="--",
                        label=f"Pass Mark ({PASS_MARK})")
            plt.ylim(0, 110)
            plt.title(f"Grade Report - {self.name}", fontsize=14, fontweight="bold")
            plt.xlabel("Subjects")
            plt.ylabel("Marks")
            plt.legend()
            for bar, grade in zip(bars, grades):
                plt.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 1,
                         str(grade), ha="center", va="bottom", fontweight="bold")
            plt.tight_layout()
            plt.show()
            print(" Chart displayed!")
        except Exception as e:
            print(f" [Error] Could not plot grades: {e}")

    def student_menu(self):
        while True:
            print_header(f"Student Menu - {self.name}")
            print(" 1. View Profile")
            print(" 2. View Grades")
            print(" 3. View ECA Activities")
            print(" 4. Update My Name")
            print(" 5. Update My Password")
            print(" 6. View My Grade Chart")
            print(" 7. Logout")
            print_line()

            choice = input(" Enter choice: ").strip()

            if choice == "1":
                self.display_profile()
            elif choice == "2":
                self.view_grades()
            elif choice == "3":
                self.view_eca()
            elif choice == "4":
                self.update_name()
            elif choice == "5":
                self.update_password()
            elif choice == "6":
                self.plot_my_grades()
            elif choice == "7":
                print(f"\n Goodbye, {self.name}!")
                break
            else:
                print(" Invalid choice. Try again.")


#Admin class extracted from the user

class Admin(User):
    def __init__(self, user_id, name):
        super().__init__(user_id, name, "admin")

    def view_all_students(self):
        print_header("All Students")
        users = get_all_users()
        found = False
        for uid, (name, role) in users.items():
            if role == "student":
                print(f" ID: {uid} | Name: {name}")
                found = True
        if not found:
            print(" No students found.")
        print_line()

    def add_student(self):
        print_header("Add New Student")
        try:
            users = get_all_users()
            student_id = input(" Enter new student ID (e.g. S004): ").strip()
            if not student_id:
                print(" ID cannot be empty.")
                return
            if student_id in users:
                print(" Error: ID already exists!")
                return

            name = input(" Enter student name: ").strip()
            if not name:
                print(" Name cannot be empty.")
                return

            password = input(" Set password for student: ").strip()
            if not password:
                print(" Password cannot be empty.")
                return

            def safe_append(filename, content):
                """Append content, ensuring it starts on a new line."""
                try:
                    with open(filename, "rb") as f:
                        f.seek(0, 2)  # seek to end
                        size = f.tell()
                        if size > 0:
                            f.seek(-1, 2)
                            last_char = f.read(1)
                        else:
                            last_char = b"\n"
                except FileNotFoundError:
                    last_char = b"\n"
                with open(filename, "a") as f:
                    if last_char != b"\n":
                        f.write("\n")
                    f.write(content + "\n")

            safe_append("users.txt", f"{student_id},{name},student")
            safe_append("passwords.txt", f"{student_id},{password}")
            grades_line = f"{student_id}," + ",".join(["0"] * len(SUBJECTS))
            safe_append("grades.txt", grades_line)
            safe_append("eca.txt", f"{student_id},None")

            print(f" Student '{name}' added successfully!")
        except IOError as e:
            print(f" [Error] Could not save student data: {e}")

    def update_student_grades(self):
        print_header("Update Student Grades")
        self.view_all_students()
        try:
            student_id = input(" Enter student ID to update grades: ").strip()
            users = get_all_users()
            if student_id not in users or users[student_id][1] != "student":
                print(" Student not found.")
                return

            print(f" Updating grades for: {users[student_id][0]}")
            new_grades = []
            for subject in SUBJECTS:
                while True:
                    try:
                        mark = int(input(f" Enter {subject} mark (0-100): "))
                        if 0 <= mark <= 100:
                            new_grades.append(str(mark))
                            break
                        else:
                            print(" Mark must be between 0 and 100.")
                    except ValueError:
                        print(" Please enter a valid number.")

            new_line = f"{student_id}," + ",".join(new_grades)
            update_line_in_file("grades.txt", student_id, new_line)
            print(" Grades updated successfully!")
        except Exception as e:
            print(f" [Error] Could not update grades: {e}")

    def update_student_eca(self):
        print_header("Update Student ECA")
        self.view_all_students()
        try:
            student_id = input(" Enter student ID to update ECA: ").strip()
            users = get_all_users()
            if student_id not in users or users[student_id][1] != "student":
                print(" Student not found.")
                return

            print(f" Current ECA: {get_eca(student_id)}")
            activities = input(" Enter ECA activities (comma separated): ").strip()
            if not activities:
                print(" ECA cannot be empty.")
                return

            new_line = f"{student_id},{activities}"
            update_line_in_file("eca.txt", student_id, new_line)
            print(" ECA updated successfully!")
        except Exception as e:
            print(f" [Error] Could not update ECA: {e}")

    def delete_student(self):
        print_header("Delete Student")
        self.view_all_students()
        try:
            student_id = input(" Enter student ID to delete: ").strip()
            users = get_all_users()
            if student_id not in users or users[student_id][1] != "student":
                print(" Student not found.")
                return

            confirm = input(
                f" Are you sure you want to delete {users[student_id][0]}? (yes/no): ")
            if confirm.lower() == "yes":
                delete_line_from_file("users.txt", student_id)
                delete_line_from_file("passwords.txt", student_id)
                delete_line_from_file("grades.txt", student_id)
                delete_line_from_file("eca.txt", student_id)
                print(" Student deleted successfully.")
            else:
                print(" Deletion cancelled.")
        except Exception as e:
            print(f" [Error] Could not delete student: {e}")

    def view_student_details(self):
        print_header("View Student Details")
        self.view_all_students()
        try:
            student_id = input(" Enter student ID: ").strip()
            users = get_all_users()
            if student_id not in users or users[student_id][1] != "student":
                print(" Student not found.")
                return

            name = users[student_id][0]
            print(f"\n Name : {name}")
            print(f" ID   : {student_id}")

            grades = get_grades(student_id)
            if grades:
                print("\n Grades:")
                total = 0
                for i, subject in enumerate(SUBJECTS):
                    print(f"   {subject:<12}: {grades[i]}")
                    total += grades[i]
                avg = total / len(grades)
                print(f"   Average : {avg:.1f}")
                if avg < PASS_MARK:
                    print(f"   ALERT: Below pass mark ({PASS_MARK})!")

            eca = get_eca(student_id)
            print(f"\n ECA Activities: {', '.join(eca)}")
            print_line()
        except Exception as e:
            print(f" [Error] Could not load student details: {e}")

    def generate_insights(self):
        print_header("Grade Insights")
        try:
            users = get_all_users()
            subject_totals = [0] * len(SUBJECTS)
            student_count = 0
            top_student = None
            top_avg = -1

            for uid, (name, role) in users.items():
                if role == "student":
                    grades = get_grades(uid)
                    if grades:
                        student_count += 1
                        avg = sum(grades) / len(grades)
                        for i in range(len(SUBJECTS)):
                            subject_totals[i] += grades[i]
                        if avg > top_avg:
                            top_avg = avg
                            top_student = name

            if student_count == 0:
                print(" No student data found.")
                return

            print(" Average marks per subject:")
            for i, subject in enumerate(SUBJECTS):
                avg = subject_totals[i] / student_count
                print(f"   {subject:<12}: {avg:.1f}")
            print_line()
            print(f" Top performing student : {top_student} (Avg: {top_avg:.1f})")

            most_active = None
            most_count = 0
            for uid, (name, role) in users.items():
                if role == "student":
                    eca = get_eca(uid)
                    if len(eca) > most_count:
                        most_count = len(eca)
                        most_active = name
            print(f" Most active in ECA     : {most_active} ({most_count} activities)")
            print_line()
        except Exception as e:
            print(f" [Error] Could not generate insights: {e}")
#Performance Analytics Dashboard
    def performance_alerts(self):
        """Identify students performing below the pass mark with suggestions."""
        print_header(f"Performance Alerts (Below Avg {PASS_MARK})")
        try:
            users = get_all_users()
            alerts_found = False
            for uid, (name, role) in users.items():
                if role == "student":
                    grades = get_grades(uid)
                    if grades:
                        avg = sum(grades) / len(grades)
                        if avg < PASS_MARK:
                            alerts_found = True
                            print(f"\n STUDENT AT RISK: {name} (ID: {uid})")
                            print(f"   Average Score : {avg:.1f} / 100")
                            weak = [SUBJECTS[i] for i, g in enumerate(grades) if g < PASS_MARK]
                            if weak:
                                print(f"   Weak Subjects : {', '.join(weak)}")
                            print(f"   Suggestion    : Arrange extra tutoring in weak subjects.")
            if not alerts_found:
                print("\n All students are performing above the pass mark!")
            print_line()
        except Exception as e:
            print(f" [Error] Could not generate alerts: {e}")

    def plot_grade_trends(self):
        """Grouped bar chart comparing all students across subjects."""
        print_header("Grade Trends Chart")
        try:
            users = get_all_users()
            student_names = []
            all_grades = []

            for uid, (name, role) in users.items():
                if role == "student":
                    grades = get_grades(uid)
                    if grades:
                        student_names.append(name)
                        all_grades.append(grades)

            if not student_names:
                print(" No student grade data found.")
                return

            x = np.arange(len(SUBJECTS))
            width = 0.8 / len(student_names)

            fig, ax = plt.subplots(figsize=(10, 6))
            for i, (name, grades) in enumerate(zip(student_names, all_grades)):
                offset = (i - len(student_names) / 2) * width + width / 2
                ax.bar(x + offset, grades, width, label=name)

            ax.axhline(y=PASS_MARK, color="red", linestyle="--",
                       linewidth=1.5, label=f"Pass Mark ({PASS_MARK})")
            ax.set_xlabel("Subjects")
            ax.set_ylabel("Marks")
            ax.set_title("Grade Trends - All Students", fontsize=14, fontweight="bold")
            ax.set_xticks(x)
            ax.set_xticklabels(SUBJECTS)
            ax.set_ylim(0, 115)
            ax.legend()
            plt.tight_layout()
            plt.show()
            print(" Chart displayed!")
        except Exception as e:
            print(f" [Error] Could not plot grade trends: {e}")

    def plot_eca_vs_grades(self):
        """Scatter plot: number of ECA activities vs average grade."""
        print_header("ECA Impact on Grades")
        try:
            users = get_all_users()
            eca_counts = []
            avg_grades = []
            names = []

            for uid, (name, role) in users.items():
                if role == "student":
                    grades = get_grades(uid)
                    eca = get_eca(uid)
                    if grades:
                        real_eca = [e for e in eca if e.lower() != "none"]
                        eca_counts.append(len(real_eca))
                        avg_grades.append(sum(grades) / len(grades))
                        names.append(name)

            if not names:
                print(" No data available.")
                return

            plt.figure(figsize=(8, 5))
            plt.scatter(eca_counts, avg_grades, color="steelblue",
                        s=100, edgecolors="black", zorder=3)
            for i, name in enumerate(names):
                plt.annotate(name, (eca_counts[i], avg_grades[i]),
                             textcoords="offset points", xytext=(6, 4), fontsize=9)
            plt.axhline(y=PASS_MARK, color="red", linestyle="--",
                        label=f"Pass Mark ({PASS_MARK})")
            plt.xlabel("Number of ECA Activities")
            plt.ylabel("Average Grade")
            plt.title("ECA Involvement vs Academic Performance",
                      fontsize=13, fontweight="bold")
            plt.legend()
            plt.grid(True, linestyle="--", alpha=0.5)
            plt.tight_layout()
            plt.show()
            print(" Chart displayed!")
        except Exception as e:
            print(f" [Error] Could not plot ECA vs grades: {e}")

    def analytics_dashboard(self):
        """Analytics sub-menu for Task 2."""
        while True:
            print_header("Performance Analytics Dashboard")
            print(" 1. Grade Trends Chart (All Students)")
            print(" 2. ECA Impact on Grades (Scatter Plot)")
            print(" 3. Performance Alerts (At-Risk Students)")
            print(" 4. Back to Admin Menu")
            print_line()

            choice = input(" Enter choice: ").strip()
            if choice == "1":
                self.plot_grade_trends()
            elif choice == "2":
                self.plot_eca_vs_grades()
            elif choice == "3":
                self.performance_alerts()
            elif choice == "4":
                break
            else:
                print(" Invalid choice. Try again.")

    def admin_menu(self):
        while True:
            print_header(f"Admin Menu - {self.name}")
            print(" 1.  View All Students")
            print(" 2.  View Student Details")
            print(" 3.  Add New Student")
            print(" 4.  Update Student Grades")
            print(" 5.  Update Student ECA")
            print(" 6.  Delete Student")
            print(" 7.  Generate Insights")
            print(" 8.  Analytics Dashboard")
            print(" 9.  Update My Password")
            print(" 10. Logout")
            print_line()

            choice = input(" Enter choice: ").strip()

            if choice == "1":
                self.view_all_students()
            elif choice == "2":
                self.view_student_details()
            elif choice == "3":
                self.add_student()
            elif choice == "4":
                self.update_student_grades()
            elif choice == "5":
                self.update_student_eca()
            elif choice == "6":
                self.delete_student()
            elif choice == "7":
                self.generate_insights()
            elif choice == "8":
                self.analytics_dashboard()
            elif choice == "9":
                self.update_password()
            elif choice == "10":
                print(f"\n Goodbye, {self.name}!")
                break
            else:
                print(" Invalid choice. Try again.")
#login system
def login():
    print_header("STUDENT PROFILE MANAGEMENT SYSTEM")
    print(" Welcome! Please log in.")
    print_line()

    attempts = 0
    max_attempts = 3

    while attempts < max_attempts:
        try:
            user_id = input(" Username/ID : ").strip()
            password = input(" Password    : ").strip()

            users = get_all_users()
            passwords = get_all_passwords()

            if user_id in users and passwords.get(user_id) == password:
                name, role = users[user_id]
                print(f"\n Login successful! Welcome, {name}.")
                if role == "admin":
                    return Admin(user_id, name)
                else:
                    return Student(user_id, name)
            else:
                attempts += 1
                remaining = max_attempts - attempts
                print(f" Incorrect username or password. {remaining} attempt(s) remaining.")
        except Exception as e:
            print(f" [Error] Login error: {e}")
            attempts += 1

    print("\n Too many failed attempts. Exiting.")
    return None
#Main program

def main():
    os.chdir(os.path.dirname(os.path.abspath(__file__)))

    while True:
        user = login()
        if user is None:
            break

        if isinstance(user, Admin):
            user.admin_menu()
        elif isinstance(user, Student):
            user.student_menu()

        again = input("\n Login again? (yes/no): ").strip().lower()
        if again != "yes":
            print("\n Thank you for using the system. Goodbye!")
            break


if __name__ == "__main__":
    main()