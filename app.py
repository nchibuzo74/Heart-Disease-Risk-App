import json, math
from pathlib import Path
import streamlit as st

M = json.loads((Path(__file__).parent / "model.json").read_text())
st.set_page_config(page_title="Heart Disease Risk Screening", page_icon="❤️")
st.title("Heart Disease Risk Screening")
st.warning("Demonstration screening model, not a diagnosis. Nothing you enter is saved by this app's code.")

yn = lambda label: int(st.radio(label, ["No", "Yes"], horizontal=True) == "Yes")
with st.form("f"):
    a, b = st.columns(2)
    with a:
        age = st.selectbox("Age group", M["ages"])
        sex = st.selectbox("Sex", ["Female", "Male"])
        race = st.selectbox("Race", M["races"])
        bmi = st.number_input("BMI", 10.0, 80.0, 25.0)
        gen = st.selectbox("General health", M["health"], index=2)
        phys = st.slider("Days of poor physical health (last 30)", 0, 30, 0)
        ment = st.slider("Days of poor mental health (last 30)", 0, 30, 0)
        sleep = st.slider("Hours of sleep per day", 1, 24, 7)
        income = st.selectbox("Income", M["income"])
        qual = st.selectbox("Qualification level", M["qual"])
    with b:
        diab = st.selectbox("Diabetic", M["diabetic"])
        smoke, alcohol = yn("Smoker"), yn("Heavy alcohol drinking")
        stroke, walk = yn("Ever had a stroke"), yn("Difficulty walking")
        active, asthma = yn("Physically active"), yn("Asthma")
        kidney, skin = yn("Kidney disease"), yn("Skin cancer")
    threshold = st.slider("Flag threshold", 0.05, 0.95, 0.50, 0.01)
    go = st.form_submit_button("Assess risk")

if go:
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
st.caption(f"Test results at threshold 0.50: recall {r['recall']:.1%}, precision "
           f"{r['precision']:.1%}, ROC-AUC {r['roc_auc']:.3f}.")
