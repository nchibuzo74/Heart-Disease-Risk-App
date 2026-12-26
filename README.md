# Heart Disease Risk Screening

**Live app:** https://heart-disease-risk-app-7maus94r9gjmlretngrkga.streamlit.app/

> For demonstration only. This is not a medical diagnosis and has not been clinically validated.

## 1. Business problem

An organisation wants to offer a healthy-living allowance but cannot give it to every employee. This project explores whether predicted heart disease risk can help identify who may benefit most.

## 2. Data

- 319,795 records and 21 columns of survey-style health, lifestyle and demographic answers
- Target: `HeartDisease` (Yes/No), about 8.6% positive
- The dataset is not included in this repository.

## 3. Method

1. **Data quality:** checked missing values, duplicates and value ranges. `PatientID` repeats, so it was dropped.
2. **Exploration:** class balance, distributions, skewness and correlations.
3. **Preprocessing:**
   - Yes/No answers and sex encoded as 0/1
   - Age group and general health ordinal-encoded
   - Race and diabetic status one-hot encoded
   - `ComorbidityCount` engineered from stroke, kidney disease, asthma, skin cancer, difficulty walking and diabetes
4. **Split:** stratified 80/20. The scaler was fitted on training data only.
5. **Models compared:** baseline logistic regression, class-balanced logistic regression, SMOTE, SMOTE with class weights, and a tuned random forest.
6. **Final model:** class-balanced logistic regression, chosen for ROC-AUC, recall and interpretability.

## 4. Results (test set, threshold 0.50)

| Metric | Value |
|---|---|
| Recall | 77.4% |
| Precision | 22.3% |
| ROC-AUC (all thresholds) | 0.837 |
| AUC-PR (all thresholds) | 0.349 |

The model finds about 3 in 4 cases, but most people it flags do not have heart disease. The final model was selected using test set ROC-AUC, so these figures may be slightly optimistic.

## 5. App features

- Required answers, range limits and input checks
- Risk score from 0 to 100 with an adjustable flag threshold
- Red (flagged) or green (not flagged) progress bar
- Rule-based explanation, recommendation and meaning of the result

The score is **not** a percentage chance of disease, because class weighting inflates it.

## 6. Files

| File | Purpose |
|---|---|
| `app.py` | Streamlit app |
| `model.json` | Model coefficients and scaling values |
| `requirements.txt` | Python dependencies |
| `train.py` (optional) | Rebuilds `model.json` from the dataset |

## 7. Run locally

```bash
pip install -r requirements.txt
streamlit run app.py
```

To retrain (needs the dataset):

```bash
pip install pandas scikit-learn openpyxl
python train.py "path/to/dataset.xlsx"
```

## 8. Deployment

The app is hosted on Streamlit Community Cloud, with `app.py` as the main file. To update it, commit the changed files to the repository, then reboot the app if the change does not appear.

## 9. Limitations and responsible use

- No blood pressure, cholesterol, family history or medication data
- Not calibrated or validated on the organisation's employees
- Uses sensitive attributes such as race, sex, income and health. Review fairness, consent and data protection before any real allowance decision.
- The advice text has not been reviewed by a clinician.

## 10. Next steps

Calibrate the scores, validate on a separate dataset, test fairness across groups and get clinical review.

---

Created by **Chibuzo Nwankwo**
