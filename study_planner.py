import math
import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt


class StudyPlan:
    def __init__(self, student_name, days_text):
        student_name = student_name.strip()
        if not student_name:
            raise ValueError("Enter the student name.")
        try:
            days = int(days_text)
        except ValueError:
            raise ValueError("Enter days left as a whole number from 1 to 60.")
        if days < 1 or days > 60:
            raise ValueError("Enter days left as a whole number from 1 to 60.")
        self.student_name = student_name
        self.days = days
        self.subjects = []

    def add_subject(self, name, hours_text, difficulty):
        name = name.strip().title()
        if not name:
            raise ValueError("Enter the subject name.")
        if name in [subject["Subject"] for subject in self.subjects]:
            raise ValueError(f"{name} is already in the plan.")
        try:
            hours = float(hours_text)
        except ValueError:
            raise ValueError("Enter study hours as a number.")
        if not math.isfinite(hours) or hours <= 0 or hours > 100:
            raise ValueError("Enter study hours greater than 0 and up to 100.")
        if difficulty not in (1, 2, 3, 4, 5):
            raise ValueError("Choose a difficulty from 1 to 5.")
        self.subjects.append({"Subject": name, "Hours": hours, "Difficulty": int(difficulty)})

    def remove_subject(self, name):
        name = name.strip().title()
        for subject in self.subjects:
            if subject["Subject"] == name:
                self.subjects.remove(subject)
                return
        raise ValueError(f"{name or 'This subject'} is not in the plan.")

    def revision_hours(self, table):
        return np.zeros(len(table))

    def calculate_plan(self):
        if not self.subjects:
            raise ValueError("Add a subject first.")
        table = pd.DataFrame(self.subjects)
        table["Revision"] = self.revision_hours(table)
        table["Total"] = table["Hours"] + table["Revision"]
        table["Per Day"] = table["Total"] / self.days
        table = table.sort_values(["Difficulty", "Hours"], ascending=False)
        return table.round(2).reset_index(drop=True)

    def workload(self, daily_hours):
        if daily_hours <= 3:
            return "Light"
        if daily_hours <= 6:
            return "Balanced"
        if daily_hours <= 8:
            return "Heavy"
        return "Overloaded - add more days or reduce hours"

    def display_summary(self):
        table = self.calculate_plan()
        total_hours = table["Total"].sum()
        daily_hours = total_hours / self.days
        return (f"**Student:** {self.student_name}\n\n"
                f"Days left: {self.days}\n\n"
                f"Study hours: {table['Hours'].sum():.2f}\n\n"
                f"Revision hours: {table['Revision'].sum():.2f}\n\n"
                f"Total hours: {total_hours:.2f}\n\n"
                f"Hours per day: {daily_hours:.2f}\n\n"
                f"**Workload: {self.workload(daily_hours)}**\n\n"
                f"Start with: {table['Subject'][0]}")

    def save(self, file_path="saved_plans.csv"):
        if not self.subjects:
            raise ValueError("Add a subject before saving.")
        rows = pd.DataFrame(self.subjects)
        rows.insert(0, "Days", self.days)
        rows.insert(0, "Student", self.student_name)
        if os.path.exists(file_path):
            saved = pd.read_csv(file_path)
            saved = saved[saved["Student"].str.lower() != self.student_name.lower()]
            rows = pd.concat([saved, rows])
        rows.to_csv(file_path, index=False)


class ExamPlan(StudyPlan):
    def revision_hours(self, table):
        rate = np.where(table["Difficulty"] >= 4, 0.20, 0.10)
        return table["Hours"] * rate


def load_plan(student_name, file_path="saved_plans.csv"):
    student_name = student_name.strip()
    if not student_name:
        raise ValueError("Enter the student name.")
    if not os.path.exists(file_path):
        raise ValueError("No saved plans found.")
    saved = pd.read_csv(file_path)
    rows = saved[saved["Student"].str.lower() == student_name.lower()]
    if rows.empty:
        raise ValueError(f"No saved plan for {student_name}.")
    plan = ExamPlan(rows["Student"].iloc[0], str(rows["Days"].iloc[0]))
    for _, row in rows.iterrows():
        plan.add_subject(row["Subject"], str(row["Hours"]), int(row["Difficulty"]))
    return plan


def plot_plan(table):
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.bar(table["Subject"], table["Hours"], label="Study")
    ax.bar(table["Subject"], table["Revision"], bottom=table["Hours"], label="Revision")
    ax.set_xlabel("Subject")
    ax.set_ylabel("Hours")
    ax.set_title("Study hours by subject")
    ax.legend()
    fig.tight_layout()
    return fig
