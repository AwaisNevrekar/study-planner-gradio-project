import os
from study_planner import StudyPlan, ExamPlan, load_plan, plot_plan


def check(test, expected, actual):
    result = "PASS" if expected == actual else "FAIL"
    print(f"{test} | Expected: {expected} | Actual: {actual} | {result}")


def try_add(plan, name, hours_text, difficulty):
    try:
        plan.add_subject(name, hours_text, difficulty)
        return "Added"
    except ValueError as error:
        return str(error)


def try_start(name, days_text):
    try:
        StudyPlan(name, days_text)
        return "Started"
    except ValueError as error:
        return str(error)


def sample_plan():
    plan = ExamPlan("Aisha", "10")
    plan.add_subject("Maths", "20", 5)
    plan.add_subject("Physics", "12", 4)
    plan.add_subject("English", "8", 2)
    return plan


print("NORMAL INPUTS")
plan = sample_plan()
table = plan.calculate_plan()
check("T1 Subjects added", 3, len(plan.subjects))
check("T2 Study order (hardest first)", ["Maths", "Physics", "English"], list(table["Subject"]))
check("T3 Revision hours (20%, 20%, 10%)", [4.0, 2.4, 0.8], list(table["Revision"]))
check("T4 Total hours", 47.2, round(float(table["Total"].sum()), 2))
check("T5 Hours per day for Maths", 2.4, float(table["Per Day"][0]))
check("T6 Workload at 4.72 hours per day", "Balanced", plan.workload(4.72))
fig = plot_plan(table)
check("T7 Chart bars (study + revision)", 6, len(fig.axes[0].patches))
plan.remove_subject(" english ")
check("T8 Remove English", ["Maths", "Physics"], [s["Subject"] for s in plan.subjects])

print("\nBASE CLASS VS SUBCLASS")
base_plan = StudyPlan("Aisha", "10")
base_plan.add_subject("Maths", "20", 5)
check("T9 StudyPlan revision (none)", 0.0, float(base_plan.calculate_plan()["Revision"][0]))
check("T10 ExamPlan revision (20%)", 4.0, float(sample_plan().calculate_plan()["Revision"][0]))

print("\nBOUNDARY INPUTS")
check("T11 Days 1", "Started", try_start("Aisha", "1"))
check("T12 Days 60", "Started", try_start("Aisha", "60"))
check("T13 Hours 100", "Added", try_add(StudyPlan("Aisha", "5"), "Maths", "100", 3))
plan = ExamPlan("Aisha", "5")
plan.add_subject("Chemistry", "10", 4)
plan.add_subject("Biology", "10", 3)
check("T14 Difficulty 4 vs 3 revision", [2.0, 1.0], list(plan.calculate_plan()["Revision"]))
check("T15 Workload at exactly 8 hours", "Heavy", StudyPlan("Aisha", "1").workload(8))
check("T16 Workload at 8.01 hours", "Overloaded - add more days or reduce hours", StudyPlan("Aisha", "1").workload(8.01))

print("\nINVALID INPUTS")
days_error = "Enter days left as a whole number from 1 to 60."
check("T17 Name blank", "Enter the student name.", try_start("   ", "10"))
check("T18 Days 'ten'", days_error, try_start("Aisha", "ten"))
check("T19 Days '7.5'", days_error, try_start("Aisha", "7.5"))
check("T20 Days 0", days_error, try_start("Aisha", "0"))
check("T21 Days 61", days_error, try_start("Aisha", "61"))
plan = StudyPlan("Aisha", "10")
range_error = "Enter study hours greater than 0 and up to 100."
check("T22 Subject blank", "Enter the subject name.", try_add(plan, "  ", "5", 3))
check("T23 Hours 'abc'", "Enter study hours as a number.", try_add(plan, "Maths", "abc", 3))
check("T24 Hours 0", range_error, try_add(plan, "Maths", "0", 3))
check("T25 Hours -3", range_error, try_add(plan, "Maths", "-3", 3))
check("T26 Hours 100.5", range_error, try_add(plan, "Maths", "100.5", 3))
check("T27 Hours 'inf'", range_error, try_add(plan, "Maths", "inf", 3))
check("T28 Difficulty 6", "Choose a difficulty from 1 to 5.", try_add(plan, "Maths", "5", 6))
check("T29 Subjects after invalid inputs", 0, len(plan.subjects))
plan.add_subject("Maths", "5", 3)
check("T30 Duplicate 'maths'", "Maths is already in the plan.", try_add(plan, "maths", "4", 2))
try:
    plan.remove_subject("History")
    result = "Removed"
except ValueError as error:
    result = str(error)
check("T31 Remove missing subject", "History is not in the plan.", result)
try:
    StudyPlan("Aisha", "10").calculate_plan()
    result = "Plan shown"
except ValueError as error:
    result = str(error)
check("T32 Show plan with no subjects", "Add a subject first.", result)

print("\nCORRECTION AND RETRY")
plan = ExamPlan("Aisha", "4")
check("T33 Enter hours 'ten'", "Enter study hours as a number.", try_add(plan, "Maths", "ten", 3))
check("T34 Correct hours to '10'", "Added", try_add(plan, "Maths", "10", 3))
check("T35 Only one subject added", 1, len(plan.subjects))
check("T36 Total after correction (10 + 10%)", 11.0, float(plan.calculate_plan()["Total"][0]))

print("\nSAVE AND LOAD")
test_file = "test_plans.csv"
if os.path.exists(test_file):
    os.remove(test_file)
plan = sample_plan()
plan.save(test_file)
del plan
loaded = load_plan("aisha", test_file)
check("T37 Load after restart (name)", "Aisha", loaded.student_name)
check("T38 Load after restart (days)", 10, loaded.days)
check("T39 Load after restart (subjects)", ["Maths", "Physics", "English"], [s["Subject"] for s in loaded.subjects])
check("T40 Loaded total hours", 47.2, round(float(loaded.calculate_plan()["Total"].sum()), 2))
loaded.remove_subject("English")
loaded.save(test_file)
check("T41 Save again replaces old rows", 2, len(load_plan("Aisha", test_file).subjects))
try:
    load_plan("Omar", test_file)
    result = "Loaded"
except ValueError as error:
    result = str(error)
check("T42 Load unknown student", "No saved plan for Omar.", result)
try:
    StudyPlan("Omar", "5").save(test_file)
    result = "Saved"
except ValueError as error:
    result = str(error)
check("T43 Save empty plan", "Add a subject before saving.", result)
os.remove(test_file)

print("\nSUMMARY")
print(sample_plan().display_summary())
