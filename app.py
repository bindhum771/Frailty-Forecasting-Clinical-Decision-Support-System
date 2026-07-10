"""Flask frontend for the Frailty Forecasting Clinical Decision Support System."""

from __future__ import annotations

import os
import uuid

import pandas as pd
import requests
from flask import (
    Flask,
    redirect,
    render_template,
    request,
    send_file,
    session,
    url_for,
)

try:
    from .pdf_generator import generate_pdf
except ImportError:
    from pdf_generator import generate_pdf


PROJECT_ROOT = os.path.abspath(
    os.path.join(
        os.path.dirname(__file__),
        os.pardir
    )
)

FRONTEND_DIR = os.path.join(
    PROJECT_ROOT,
    "frontend"
)

TEMPLATE_FOLDER = os.path.join(
    FRONTEND_DIR,
    "templates"
)

STATIC_FOLDER = os.path.join(
    FRONTEND_DIR,
    "static"
)

UPLOAD_FOLDER = os.path.join(
    FRONTEND_DIR,
    "uploads"
)

PREDICTION_API_URL = os.environ.get(
    "PREDICTION_API_URL",
    "http://127.0.0.1:8000",
).rstrip("/")

app = Flask(
    __name__,
    template_folder=TEMPLATE_FOLDER,
    static_folder=STATIC_FOLDER
)

app.secret_key = os.environ.get(
    "FLASK_SECRET_KEY",
    "frailty_forecast_secret",
)

os.makedirs(UPLOAD_FOLDER, exist_ok=True)

app.counterfactuals = []
app.latest_prediction = {}


# ==========================================
# PREDICT
# ==========================================

# ==========================================
# PREDICT
# ==========================================

@app.route("/predict", methods=["POST"])
def predict():

    try:

        patient = {

            "age": float(request.form["age"]),
            "gender": int(request.form["gender"]),
            "diagnosis_count": float(request.form["diagnosis_count"]),
            "procedure_count": float(request.form["procedure_count"]),
            "albumin": float(request.form["albumin"]),
            "creatinine": float(request.form["creatinine"]),
            "glucose": float(request.form["glucose"]),
            "hemoglobin": float(request.form["hemoglobin"]),
            "platelet": float(request.form["platelet"]),
            "wbc": float(request.form["wbc"]),
            "admission_weight": float(request.form["admission_weight"]),
            "braden_mobility": float(request.form["braden_mobility"])

        }

    except Exception as e:

        return render_template(

            "dashboard_home.html",

            error=f"Invalid input : {e}"

        )

    # -----------------------------------
    # Call FastAPI
    # -----------------------------------

    response = requests.post(

        f"{PREDICTION_API_URL}/predict",

        json=patient,

        timeout=180

    )
    print("FASTAPI STATUS:", response.status_code)
    print("FASTAPI BODY:")
    print(response.text[:500])

    if response.status_code != 200:

        return render_template(

            "dashboard_home.html",

            error=response.text

        )

    results = response.json()
    print("JSON SUCCESSFULLY PARSED")

    # -----------------------------------
    # Save ONLY lightweight session
    # -----------------------------------

    session.clear()

    session["prediction_done"] = True

    session["patient"] = patient

    session["frailty"] = results["frailty"]

    session["frailty_confidence"] = results["frailty_confidence"]

    session["hospitalization"] = results["hospitalization"]

    session["hospitalization_confidence"] = results["hospitalization_confidence"]

    session["fall"] = results["fall"]

    session["fall_confidence"] = results["fall_confidence"]

    # -----------------------------------
    # Prediction Probability Distributions
    # -----------------------------------

    session["frailty_probabilities"] = results["frailty_probabilities"]

    session["hospitalization_probabilities"] = results["hospitalization_probabilities"]

    session["fall_probabilities"] = results["fall_probabilities"]

    session["top_risk_drivers"] = [

        {

            "feature": d["feature"],

            "impact": d["impact"],

            "severity": d["severity"]

        }

        for d in results["top_risk_drivers"]

    ]

    # -----------------------------------
    # Store LARGE DATA ONLY IN SERVER
    # -----------------------------------

    app.latest_prediction = results

    app.counterfactuals = results.get(

        "counterfactuals",

        []

    )
    print("ABOUT TO REDIRECT...")

    print("\nSESSION SAVED")

    print(dict(session))

    print("\nRedirecting to Dashboard")

    return redirect(url_for("dashboard"))
# ==========================================
# NEW ASSESSMENT
# ==========================================

@app.route("/new-assessment")
def new_assessment():

    session.clear()

    app.latest_prediction = {}

    app.counterfactuals = []

    print("\nPrevious assessment cleared.")

    return redirect(url_for("manual_entry"))

# ==========================================
# DASHBOARD
# ==========================================

@app.route("/")
@app.route("/dashboard")
def dashboard():

    if not session.get("prediction_done", False):

        return render_template(

            "dashboard_home.html"

        )

    patient = session.get("patient")

    results = {

        "frailty": session.get("frailty"),

        "frailty_confidence": session.get("frailty_confidence"),

        "hospitalization": session.get("hospitalization"),

        "hospitalization_confidence": session.get("hospitalization_confidence"),

        "fall": session.get("fall"),

        "fall_confidence": session.get("fall_confidence"),

        "top_risk_drivers": session.get(

            "top_risk_drivers",

            []

        )

    }

    confidence = round(

        (

            results["frailty_confidence"]

            +

            results["hospitalization_confidence"]

            +

            results["fall_confidence"]

        ) / 3,

        1

    )

    return render_template(

        "dashboard_results.html",

        patient=patient,

        results=results,

        confidence=confidence,

        counterfactuals=app.counterfactuals

    )

# ======================================================
# FRAILTY PREDICTION PAGE
# ======================================================

@app.route("/frailty-prediction")
def frailty_prediction():

    if "patient" not in session:

        return redirect(url_for("dashboard"))

    patient = session.get("patient")

    results = {

        "frailty": session.get("frailty"),

        "frailty_confidence": session.get("frailty_confidence"),

        "hospitalization": session.get("hospitalization"),

        "hospitalization_confidence": session.get("hospitalization_confidence"),

        "fall": session.get("fall"),

        "fall_confidence": session.get("fall_confidence"),

        "frailty_probabilities": session.get("frailty_probabilities"),

        "hospitalization_probabilities": session.get("hospitalization_probabilities"),

        "fall_probabilities": session.get("fall_probabilities"),

        "top_risk_drivers": session.get("top_risk_drivers", [])

    }

    counterfactuals = getattr(

        app,

        "counterfactuals",

        []

    )
    print("\n========== FRAILTY PAGE SESSION ==========")
    print(dict(session))
    print("=========================================")
    
    return render_template(

        "frailty_prediction.html",

        patient=patient,

        results=results,

        counterfactuals=counterfactuals

    )

# ==========================================
# MANUAL ENTRY (NEW PATIENT)
# ==========================================

@app.route("/manual-entry")
def manual_entry():

    return render_template(
        "manual_entry.html"
    )
# ==========================================
# INTERVENTION SIMULATOR
# ==========================================


@app.route("/intervention")
def intervention():
    patient = session.get("patient")
    results = getattr(app, "latest_prediction", {})
    counterfactuals = getattr(app, "counterfactuals", [])

    if patient is None:
        return "Please predict a patient first.", 400

    return render_template(
        "intervention_simulator.html",
        patient=patient,
        results=results,
        counterfactuals=counterfactuals,
    )


# ==========================================
# EVIDENCE EXPLORER
# ==========================================


@app.route("/evidence")
def evidence():
    return render_template(
        "evidence_explorer.html",
        patient=session.get("patient"),
        counterfactuals=getattr(
            app,
            "counterfactuals",
            [],
        ),
    )

# ==========================================
# AI TRUST & VALIDATION
# ==========================================

@app.route("/hallucination")
def hallucination():

    results = getattr(app, "latest_prediction", {})

    counterfactuals = getattr(app, "counterfactuals", [])

    confidence = 0

    if results:

        confidence = round(

            (

                results.get("frailty_confidence", 0)

                +

                results.get("hospitalization_confidence", 0)

                +

                results.get("fall_confidence", 0)

            ) / 3,

            1

        )

    return render_template(

        "hallucination.html",

        results=results,

        confidence=confidence,

        counterfactuals=counterfactuals

    )
# ==========================================
# CARE PLAN
# ==========================================


@app.route("/careplan")
def careplan():
    patient = session.get("patient")
    results = getattr(app, "latest_prediction", {})
    counterfactuals = getattr(app, "counterfactuals", [])

    if patient is None:
        return "Please predict a patient first.", 400

    return render_template(
        "care_plan_generator.html",
        patient=patient,
        results=results,
        counterfactuals=counterfactuals,
    )


# ==========================================
# BATCH PREDICTION
# ==========================================


@app.route("/batch-predict", methods=["POST"])
def batch_predict():
    filepath = session.get("uploaded_csv")

    if filepath is None or not os.path.isfile(filepath):
        return "No uploaded CSV found.", 400

    try:
        with open(filepath, "rb") as uploaded_file:
            response = requests.post(
                f"{PREDICTION_API_URL}/batch-predict",
                files={
                    "file": (
                        os.path.basename(filepath),
                        uploaded_file,
                        "text/csv",
                    )
                },
                timeout=300,
            )
    except requests.RequestException as exc:
        return (
            f"Batch prediction service is unavailable: {exc}",
            502,
        )

    if response.status_code != 200:
        return response.text, response.status_code

    output_file = os.path.join(
        UPLOAD_FOLDER,
        "Predicted_Patients.csv",
    )

    with open(output_file, "wb") as output:
        output.write(response.content)

    if os.path.exists(filepath):
        os.remove(filepath)

    session.pop("uploaded_csv", None)

    try:
        dataframe = pd.read_csv(output_file)
        # ==========================================
        # CREATE BATCH PATIENT IDS
        # ==========================================

        if "patient_id" not in dataframe.columns:

            dataframe.insert(

                0,

                "patient_id",

                [f"P{i:04d}" for i in range(1, len(dataframe)+1)]

            )
    except (OSError, pd.errors.ParserError) as exc:
        return f"Unable to read prediction results: {exc}", 500

    required_result_columns = [
        "frailty",
        "hospitalization",
        "fall",
    ]

    missing_columns = [
        column
        for column in required_result_columns
        if column not in dataframe.columns
    ]

    if missing_columns:
        return (
            "Prediction response is missing columns: "
            + ", ".join(missing_columns),
            500,
        )

    frailty_summary = (
        dataframe["frailty"]
        .value_counts()
        .to_dict()
    )

    hospital_summary = (
        dataframe["hospitalization"]
        .value_counts()
        .to_dict()
    )

    fall_summary = (
        dataframe["fall"]
        .value_counts()
        .to_dict()
    )
    
   

    # =====================================================
    # POPULATION INTERVENTION GROUPS
    # =====================================================

    # Nutrition Programme
    # Low albumin OR anaemia OR frail patients

    nutrition_patients = dataframe[

        (dataframe["albumin"] < 3.5)

        |

        (dataframe["hemoglobin"] < 12)

        |

        (dataframe["frailty"].isin(["Frail","Prefrail"]))

    ]


    # Medication Review
    # High hospitalization risk

    hospital_patients = dataframe[

        dataframe["hospitalization"] == "High"

    ]


    # Fall Prevention
    # High fall risk OR poor mobility

    fall_patients = dataframe[

        (dataframe["fall"] == "High")

        |

        (dataframe["braden_mobility"] <= 2)

    ]
    # ==========================================
    # POPULATION STATISTICS
    # ==========================================

    avg_age = round(dataframe["age"].mean(), 1)

    avg_albumin = round(dataframe["albumin"].mean(), 2)

    avg_hemoglobin = round(dataframe["hemoglobin"].mean(), 2)

    avg_glucose = round(dataframe["glucose"].mean(), 2)

    avg_diagnosis = round(dataframe["diagnosis_count"].mean(), 2)

    avg_mobility = round(dataframe["braden_mobility"].mean(), 2)
    
    preview = dataframe.head(20).to_dict(
        orient="records"
    )

    session["predicted_csv"] = output_file
    # ==========================================
    # STORE BATCH DATA
    # ==========================================

    app.batch_dataframe = dataframe
    # ==========================================
    # STORE RESULTS FOR BATCH RESULTS PAGE
    # ==========================================

    app.batch_total = len(dataframe)

    app.frailty_summary = frailty_summary

    app.hospital_summary = hospital_summary

    app.fall_summary = fall_summary

    app.preview = preview

    app.columns = list(dataframe.columns)

    app.avg_age = avg_age

    app.avg_albumin = avg_albumin

    app.avg_hemoglobin = avg_hemoglobin

    app.avg_glucose = avg_glucose

    app.avg_diagnosis = avg_diagnosis

    app.avg_mobility = avg_mobility

    app.nutrition_patients = nutrition_patients.to_dict("records")

    app.hospital_patients = hospital_patients.to_dict("records")

    app.fall_patients = fall_patients.to_dict("records")

    return redirect(url_for("batch_results"))

#====================Batch Results======================================#
@app.route("/batch-results")
def batch_results():

    return render_template(

        "batch_results.html",

        total=app.batch_total,

        frailty_summary=app.frailty_summary,

        hospital_summary=app.hospital_summary,

        fall_summary=app.fall_summary,

        preview=app.preview,

        columns=app.columns,

        avg_age=app.avg_age,

        avg_albumin=app.avg_albumin,

        avg_hemoglobin=app.avg_hemoglobin,

        avg_glucose=app.avg_glucose,

        avg_diagnosis=app.avg_diagnosis,

        avg_mobility=app.avg_mobility,

        nutrition_patients=app.nutrition_patients,

        hospital_patients=app.hospital_patients,

        fall_patients=app.fall_patients

    )

# ==========================================
# VIEW BATCH PATIENT
# ==========================================

# ==========================================
# VIEW INDIVIDUAL PATIENT FROM BATCH
# ==========================================

@app.route("/batch/view/<patient_id>")
def view_batch_patient(patient_id):

    # ------------------------------------------
    # Check batch prediction exists
    # ------------------------------------------

    if not hasattr(app, "batch_dataframe"):

        return "Please perform batch prediction first.", 400

    dataframe = app.batch_dataframe

    # ------------------------------------------
    # Find selected patient
    # ------------------------------------------

    patient_df = dataframe[

        dataframe["patient_id"] == patient_id

    ]

    if patient_df.empty:

        return "Patient not found.", 404

    row = patient_df.iloc[0]

    # ------------------------------------------
    # Convert row into patient dictionary
    # ------------------------------------------

    patient = {

        "age": float(row["age"]),
        "gender": int(row["gender"]),
        "diagnosis_count": float(row["diagnosis_count"]),
        "procedure_count": float(row["procedure_count"]),
        "albumin": float(row["albumin"]),
        "creatinine": float(row["creatinine"]),
        "glucose": float(row["glucose"]),
        "hemoglobin": float(row["hemoglobin"]),
        "platelet": float(row["platelet"]),
        "wbc": float(row["wbc"]),
        "admission_weight": float(row["admission_weight"]),
        "braden_mobility": float(row["braden_mobility"])

    }

    # ------------------------------------------
    # Call FastAPI prediction API
    # ------------------------------------------

    response = requests.post(

        f"{PREDICTION_API_URL}/predict",

        json=patient,

        timeout=180

    )

    if response.status_code != 200:

        return response.text

    results = response.json()

    # ------------------------------------------
    # Save prediction to session
    # ------------------------------------------

    session.clear()

    session["prediction_done"] = True

    session["patient"] = patient

    session["frailty"] = results["frailty"]

    session["frailty_confidence"] = results["frailty_confidence"]

    session["hospitalization"] = results["hospitalization"]

    session["hospitalization_confidence"] = results["hospitalization_confidence"]

    session["fall"] = results["fall"]

    session["fall_confidence"] = results["fall_confidence"]

    session["frailty_probabilities"] = results["frailty_probabilities"]

    session["hospitalization_probabilities"] = results["hospitalization_probabilities"]

    session["fall_probabilities"] = results["fall_probabilities"]

    session["top_risk_drivers"] = [

        {

            "feature": d["feature"],

            "impact": d["impact"],

            "severity": d["severity"]

        }

        for d in results["top_risk_drivers"]

    ]

    # ------------------------------------------
    # Store large objects
    # ------------------------------------------

    app.latest_prediction = results

    app.counterfactuals = results.get(

        "counterfactuals",

        []

    )

    # ------------------------------------------
    # Go to dashboard
    # ------------------------------------------

    return redirect(url_for("dashboard"))
# =====================================================
# INTERVENTION PATIENTS
# =====================================================

@app.route("/intervention/<group>")
def intervention_patients(group):

    dataframe = getattr(app, "batch_dataframe", None)

    if dataframe is None:

        return redirect(url_for("dashboard"))

    if group == "nutrition":

        patients = dataframe[

            (dataframe["albumin"] < 3.5)

            |

            (dataframe["hemoglobin"] < 12)

            |

            (dataframe["frailty"].isin(["Frail","Prefrail"]))

        ]

        title = "Nutrition Programme"

    elif group == "hospital":

        patients = dataframe[

            dataframe["hospitalization"]=="High"

        ]

        title = "Medication Review"

    elif group == "fall":

        patients = dataframe[

            (dataframe["fall"]=="High")

            |

            (dataframe["braden_mobility"]<=2)

        ]

        title = "Fall Prevention"

    else:

        patients = dataframe

        title = "Patients"

    if patients is not None and not patients.empty:
        columns = patients.columns.tolist()
        patients = patients.to_dict(orient="records")
    else:
        columns = []
        patients = []

    return render_template(
        "intervention_patients.html",
        patients=patients,
        columns=columns,
        title=title,
    )
# ==========================================
# CHART TEST
# ==========================================


@app.route("/chart-test")
def chart_test():
    return render_template("chart_test.html")


# ==========================================
# DOWNLOAD BATCH RESULTS
# ==========================================


@app.route("/download-results")
def download_results():
    filepath = session.get("predicted_csv")

    if filepath is None or not os.path.isfile(filepath):
        return "No prediction results are available.", 404

    return send_file(
        filepath,
        as_attachment=True,
        download_name="Predicted_Patients.csv",
        mimetype="text/csv",
    )


# ==========================================
# COHORT EXPLORER
# ==========================================


@app.route("/cohort")
def cohort():
    filepath = session.get("predicted_csv")

    if filepath is None or not os.path.isfile(filepath):
        return "Please run Batch Prediction first.", 400

    try:
        dataframe = pd.read_csv(filepath)
    except (OSError, pd.errors.ParserError) as exc:
        return f"Unable to read cohort data: {exc}", 500

    required_columns = [
        "age",
        "gender",
        "albumin",
        "glucose",
        "hemoglobin",
        "admission_weight",
        "frailty",
        "hospitalization",
        "fall",
    ]

    missing_columns = [
        column
        for column in required_columns
        if column not in dataframe.columns
    ]

    if missing_columns:
        return (
            "Cohort data is missing columns: "
            + ", ".join(missing_columns),
            400,
        )

    total = len(dataframe)
    avg_age = round(dataframe["age"].mean(), 1)
    avg_albumin = round(dataframe["albumin"].mean(), 2)
    avg_glucose = round(dataframe["glucose"].mean(), 1)
    avg_hemoglobin = round(
        dataframe["hemoglobin"].mean(),
        2,
    )
    avg_weight = round(
        dataframe["admission_weight"].mean(),
        1,
    )

    gender = (
        dataframe["gender"]
        .value_counts()
        .to_dict()
    )

    frailty = (
        dataframe["frailty"]
        .value_counts()
        .to_dict()
    )

    hospital = (
        dataframe["hospitalization"]
        .value_counts()
        .to_dict()
    )

    fall = (
        dataframe["fall"]
        .value_counts()
        .to_dict()
    )

    high_risk = dataframe[
        (dataframe["frailty"] == "High")
        | (dataframe["hospitalization"] == "High")
        | (dataframe["fall"] == "High")
    ]

    preview = high_risk.head(20).to_dict(
        orient="records"
    )

    return render_template(
        "cohort_explorer.html",
        total=total,
        avg_age=avg_age,
        avg_albumin=avg_albumin,
        avg_glucose=avg_glucose,
        avg_hemoglobin=avg_hemoglobin,
        avg_weight=avg_weight,
        gender=gender,
        frailty=frailty,
        hospital=hospital,
        fall=fall,
        preview=preview,
        columns=list(high_risk.columns),
    )


# ==========================================
# TRUST AND CALIBRATION
# ==========================================


@app.route("/trust")
def trust():
    results = getattr(app, "latest_prediction", {})

    if not results:
        return "Please predict a patient first.", 400

    return render_template(
        "trust_calibration.html",
        results=results,
    )


# ==========================================
# DOWNLOAD CLINICAL REPORT
# ==========================================


@app.route("/download-report")
def download_report():
    patient = session.get("patient")
    results = getattr(app, "latest_prediction", {})
    counterfactuals = getattr(app, "counterfactuals", [])

    if patient is None:
        return "No patient information is available.", 404

    if not results:
        return "No prediction results are available.", 404

    try:
        pdf_path = generate_pdf(
            patient,
            results,
            counterfactuals,
        )
    except Exception as exc:
        app.logger.exception(
            "Clinical PDF generation failed."
        )
        return f"Unable to generate clinical report: {exc}", 500

    if not pdf_path or not os.path.isfile(pdf_path):
        return "Clinical report could not be created.", 500

    return send_file(
        pdf_path,
        as_attachment=True,
        download_name="Frailty_Clinical_Report.pdf",
        mimetype="application/pdf",
    )


# ==========================================
# UPLOAD EHR
# ==========================================


@app.route("/upload-ehr", methods=["GET", "POST"])
def upload_ehr():
    if request.method == "GET":
        return render_template("upload_ehr.html")

    uploaded_file = request.files.get("ehr_file")

    if uploaded_file is None or not uploaded_file.filename:
        return "No file uploaded.", 400

    if not uploaded_file.filename.lower().endswith(".csv"):
        return "Please upload a CSV file.", 400

    filename = f"{uuid.uuid4()}.csv"

    filepath = os.path.join(
        UPLOAD_FOLDER,
        filename,
    )

    uploaded_file.save(filepath)
    session["uploaded_csv"] = filepath

    try:
        dataframe = pd.read_csv(filepath)
    except (OSError, pd.errors.ParserError) as exc:
        if os.path.exists(filepath):
            os.remove(filepath)

        session.pop("uploaded_csv", None)

        return f"Unable to read uploaded CSV: {exc}", 400

    preview = dataframe.head(15).to_dict(
        orient="records"
    )

    uploaded_columns = list(dataframe.columns)

    required_features = [
        "age",
        "gender",
        "diagnosis_count",
        "procedure_count",
        "albumin",
        "creatinine",
        "glucose",
        "hemoglobin",
        "platelet",
        "wbc",
        "admission_weight",
        "braden_mobility",
    ]

    mapped_columns = {}
    missing_features = []

    normalized_columns = {
        column.lower()
        .replace("_", "")
        .replace(" ", ""): column
        for column in uploaded_columns
    }

    for feature in required_features:
        normalized_feature = (
            feature.lower()
            .replace("_", "")
            .replace(" ", "")
        )

        found = normalized_columns.get(
            normalized_feature
        )

        if found is None:
            found = next(
                (
                    original_column
                    for normalized_column, original_column
                    in normalized_columns.items()
                    if normalized_feature
                    in normalized_column
                ),
                None,
            )

        if found:
            mapped_columns[feature] = found
        else:
            missing_features.append(feature)

    quality = round(
        len(mapped_columns)
        / len(required_features)
        * 100,
        1,
    )

    return render_template(
        "preview_ehr.html",
        preview=preview,
        columns=uploaded_columns,
        mapped_columns=mapped_columns,
        missing_features=missing_features,
        quality=quality,
        total_rows=len(dataframe),
    )


# ==========================================
# MAIN
# ==========================================


if __name__ == "__main__":
    app.run(
        host=os.environ.get(
            "FLASK_HOST",
            "127.0.0.1",
        ),
        port=int(
            os.environ.get(
                "FLASK_PORT",
                "5000",
            )
        ),
        debug=os.environ.get(
            "FLASK_DEBUG",
            "1",
        )
        == "1",
    )