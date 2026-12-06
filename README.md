# Study Planner

DBT7286 Programming and Problem-Solving | CA5 Python Application Project

A Gradio app that helps a student plan exam preparation. The student enters the days left and each subject's study hours and difficulty. The app adds revision time, orders subjects hardest first, works out hours per day, rates the workload and draws a chart. Plans can be saved to a CSV file and loaded again later.

## Files

| File | Purpose |
|---|---|
| `Study_Planner.ipynb` | Runnable notebook: back end, tests and Gradio app |
| `study_planner.py` | Back end: `StudyPlan`, `ExamPlan`, `load_plan()`, `plot_plan()` |
| `app.py` | Gradio interface |
| `test_study_planner.py` | 43 tests: normal, boundary, invalid, retry, save and load |
| `test_log.txt` | Output of the tests |
| `saved_plans.csv` | Sample saved plans (Aisha and Omar) |

## Required packages

```
pip install -r requirements.txt
```

gradio 6 or later, pandas, numpy, matplotlib

## Launch steps

**Google Colab**
1. Upload `Study_Planner.ipynb` to Colab.
2. Run all cells in order (Runtime > Run all).
3. Open the public `gradio.live` link printed by the last cell.

**Local (VS Code or terminal)**
```
pip install -r requirements.txt
python test_study_planner.py
python app.py
```
Then open http://127.0.0.1:7860

## Sample inputs for the demonstration

**Successful task**
1. Student name `Aisha`, days left `10`, click **Start plan**.
2. Add `Maths`, hours `20`, difficulty 5.
3. Add `Physics`, hours `12`, difficulty 4.
4. Add `English`, hours `8`, difficulty 2.
5. Click **Show plan**.

Expected: total 47.20 hours, 4.72 hours per day, workload **Balanced**, start with Maths.

**Corrected input**
1. Add `History` with hours `ten`. Status shows "Enter study hours as a number."
2. Change hours to `10` and click **Add subject** again. History is added once.

**Save and load**
1. Click **Save plan**. The plan is written to `saved_plans.csv`.
2. Stop and restart the app.
3. Type `Aisha` in Student name and click **Load plan**. The same plan and chart appear.
