import json, math
from pathlib import Path
import streamlit as st

st.set_page_config(page_title="Heart Disease Risk Screening", page_icon="❤️")
try:
    M = json.loads((Path(__file__).parent / "model.json").read_text())
except (OSError, ValueError):
    st.error("model.json is missing or damaged. Upload it next to app.py.")
    st.stop()
st.title("Heart Disease Risk Screening")
st.warning("Demonstration screening model, not a diagnosis. Nothing you enter is saved by this app's code.")

def pick(label, options):
    return st.selectbox(label, options, index=None, placeholder="Select")

def yn(label):
    return st.radio(label, ["No", "Yes"], index=None, horizontal=True)

def num(label, low, high, step):
    return st.number_input(label, low, high, value=None, step=step, placeholder=f"{low} to {high}")

with st.form("f"):
    a, b = st.columns(2)
    with a:
        age = pick("Age group", M["ages"])
        sex = pick("Sex", ["Female", "Male"])
        race = pick("Race", M["races"])
        bmi = num("BMI", 12.0, 80.0, 0.1)
        gen = pick("General health", M["health"])
        phys = num("Days of poor physical health (last 30)", 0, 30, 1)
        ment = num("Days of poor mental health (last 30)", 0, 30, 1)
        sleep = num("Hours of sleep per day", 1, 24, 1)
        income = pick("Income", M["income"])
        qual = pick("Qualification level", M["qual"])
    with b:
        diab = pick("Diabetic", M["diabetic"])
        answers = [yn(q) for q in (
            "Smoker", "Heavy alcohol drinking", "Ever had a stroke", "Difficulty walking",
            "Physically active", "Asthma", "Kidney disease", "Skin cancer")]
    threshold = st.slider("Flag threshold", 0.05, 0.95, 0.50, 0.01)
    go = st.form_submit_button("Assess risk")

def check():
    """Returns (errors that block scoring, warnings to double-check)."""
    required = [age, sex, race, bmi, gen, phys, ment, sleep, income, qual, diab] + answers
    if any(v is None for v in required):
        return ["Please answer every question (numbers must be within the range shown)."], []
    errors, warnings = [], []
    if sex == "Male" and "pregnancy" in diab:
        errors.append("Diabetes during pregnancy cannot be selected with Male.")
    if bmi < 15 or bmi > 60:
        warnings.append("BMI is very unusual. Check the value.")
    if sleep < 3 or sleep > 16:
        warnings.append("Sleep hours are very unusual. Check the value.")
    if gen == "Excellent" and max(phys, ment) >= 20:
        warnings.append("Excellent health with 20 or more poor health days looks inconsistent.")
    return errors, warnings

errors, warnings = check() if go else ([], [])
for message in errors:
    st.error(message)
for message in warnings:
    st.warning(message)

if go and not errors:
    smoke, alcohol, stroke, walk, active, asthma, kidney, skin = [int(v == "Yes") for v in answers]
    x = {f: 0 for f in M["features"]}
    x.update({"BMI": bmi, "Smoking": smoke, "AlcoholDrinking": alcohol, "Stroke": stroke,
              "PhysicalHealth": phys, "MentalHealth": ment, "DiffWalking": walk,
              "Qualification level": qual, "Income": income, "Sex": int(sex == "Male"),
              "AgeCategory": M["ages"].index(age), "PhysicalActivity": active,
              "GenHealth": M["health"].index(gen), "SleepTime": sleep, "Asthma": asthma,
              "KidneyDisease": kidney, "SkinCancer": skin})
    for col in (f"Race_{race}", f"Diabetic_{diab}"):
        if col in x:
            x[col] = 1
    x["ComorbidityCount"] = stroke + kidney + asthma + skin + walk + int(diab.startswith("Yes"))
    for name, mean, scale in zip(M["num"], M["mean"], M["scale"]):
        x[name] = (x[name] - mean) / scale
    z = M["intercept"] + sum(c * x[f] for f, c in zip(M["features"], M["coef"]))
    score = 1 / (1 + math.exp(-z))
    st.metric("Model risk score (0 to 100)", f"{score * 100:.0f}")
    (st.error if score >= threshold else st.success)(
        "Flagged for follow-up" if score >= threshold else "Not flagged")
    st.caption("The score is not the percentage chance of heart disease: class weighting inflates it.")

r = M["metrics"]
st.caption(f"Model test results. At a fixed threshold of 0.50: recall {r['recall']:.1%}, precision "
           f"{r['precision']:.1%}. These two do not apply to other thresholds. "
           f"ROC-AUC (all thresholds): {r['roc_auc']:.3f}.")
