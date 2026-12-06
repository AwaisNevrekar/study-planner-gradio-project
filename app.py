import gradio as gr
import pandas as pd
from study_planner import ExamPlan, load_plan, plot_plan

SAVE_FILE = "saved_plans.csv"
KEEP = gr.update()


def subjects_table(plan):
    if plan is None or not plan.subjects:
        return pd.DataFrame(columns=["Subject", "Hours", "Difficulty"])
    return pd.DataFrame(plan.subjects)


def plan_outputs(plan):
    table = plan.calculate_plan()
    return table, plan.display_summary(), plot_plan(table)


def start_plan(student_name, days_text, plan):
    try:
        new_plan = ExamPlan(student_name, days_text)
    except ValueError as error:
        return plan, f"❌ {error}", subjects_table(plan), KEEP, KEEP, KEEP
    message = f"✅ Plan started for {new_plan.student_name} with {new_plan.days} days left."
    return new_plan, message, subjects_table(new_plan), None, "", None


def add_subject_entry(plan, name, hours_text, difficulty):
    if plan is None:
        return plan, "❌ Start a plan first.", subjects_table(plan), KEEP, KEEP, KEEP
    try:
        plan.add_subject(name, hours_text, difficulty)
    except ValueError as error:
        return plan, f"❌ {error}", subjects_table(plan), KEEP, KEEP, KEEP
    return plan, f"✅ {name.strip().title()} added.", subjects_table(plan), None, "", None


def remove_subject_entry(plan, name):
    if plan is None:
        return plan, "❌ Start a plan first.", subjects_table(plan), KEEP, KEEP, KEEP
    try:
        plan.remove_subject(name)
    except ValueError as error:
        return plan, f"❌ {error}", subjects_table(plan), KEEP, KEEP, KEEP
    return plan, f"✅ {name.strip().title()} removed.", subjects_table(plan), None, "", None


def show_plan(plan):
    if plan is None:
        return "❌ Start a plan first.", KEEP, KEEP, KEEP
    try:
        table, summary, chart = plan_outputs(plan)
    except ValueError as error:
        return f"❌ {error}", KEEP, KEEP, KEEP
    return f"✅ Plan ready for {plan.student_name}.", table, summary, chart


def save_plan(plan):
    if plan is None:
        return "❌ Start a plan first."
    try:
        plan.save(SAVE_FILE)
    except ValueError as error:
        return f"❌ {error}"
    return f"💾 Plan for {plan.student_name} saved to {SAVE_FILE}."


def load_saved_plan(student_name, plan):
    try:
        loaded = load_plan(student_name, SAVE_FILE)
    except ValueError as error:
        return plan, f"❌ {error}", subjects_table(plan), KEEP, KEEP, KEEP
    table, summary, chart = plan_outputs(loaded)
    message = f"📂 Plan for {loaded.student_name} loaded from {SAVE_FILE}."
    return loaded, message, subjects_table(loaded), table, summary, chart


with gr.Blocks(title="Study Planner") as demo:
    gr.Markdown("# 📚 Study Planner\nPlan your exam preparation. Hard subjects come first and get extra revision time.")
    current_plan = gr.State(None)

    with gr.Row():
        with gr.Column(scale=1):
            with gr.Group():
                gr.Markdown("### 1. Student")
                with gr.Row():
                    student_name = gr.Textbox(label="Student name", placeholder="Aisha")
                    days_left = gr.Textbox(label="Days left until exam", placeholder="1 to 60")
                start_button = gr.Button("Start plan", variant="primary")

            with gr.Group():
                gr.Markdown("### 2. Subjects")
                with gr.Row():
                    subject_name = gr.Textbox(label="Subject", placeholder="Maths")
                    study_hours = gr.Textbox(label="Study hours needed", placeholder="20")
                difficulty = gr.Slider(1, 5, value=3, step=1, label="Difficulty (1 easy - 5 hard)")
                with gr.Row():
                    add_button = gr.Button("Add subject", variant="primary")
                    remove_button = gr.Button("Remove subject", variant="stop")

            status = gr.Textbox(label="Status", interactive=False)

            with gr.Group():
                gr.Markdown("### 3. Plan and storage")
                plan_button = gr.Button("Show plan", variant="primary")
                with gr.Row():
                    save_button = gr.Button("💾 Save plan")
                    load_button = gr.Button("📂 Load plan")

            subjects = gr.Dataframe(label="Subjects added", interactive=False)

        with gr.Column(scale=1):
            summary = gr.Markdown("Your plan summary will appear here.")
            chart = gr.Plot(label="Study hours chart")
            plan_table = gr.Dataframe(label="Study plan (hardest first, hours)", interactive=False)

    outputs = [current_plan, status, subjects, plan_table, summary, chart]
    start_button.click(start_plan, [student_name, days_left, current_plan], outputs)
    add_button.click(add_subject_entry, [current_plan, subject_name, study_hours, difficulty], outputs)
    remove_button.click(remove_subject_entry, [current_plan, subject_name], outputs)
    plan_button.click(show_plan, [current_plan], [status, plan_table, summary, chart])
    save_button.click(save_plan, [current_plan], [status])
    load_button.click(load_saved_plan, [student_name, current_plan], outputs)

demo.launch(theme=gr.themes.Soft(primary_hue="indigo"))
