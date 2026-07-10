# Frailty-Forecasting-Clinical-Decision-Support-System
AI-powered Clinical Decision Support System integrating XGBoost, SHAP, Hybrid Retrieval-Augmented Generation (RAG), and Electronic Health Records for predicting Frailty, Hospitalization Risk, and Fall Risk.
📌 Overview

This project presents an Artificial Intelligence-based Clinical Decision Support System (CDSS) for predicting Frailty, Hospitalization Risk, and Fall Risk using Electronic Health Records (EHRs).

The framework combines:

Machine Learning (XGBoost)
Explainable AI (SHAP)
Hybrid Retrieval-Augmented Generation (Hybrid RAG)
Clinical Recommendation Engine
AI Trust Center
Interactive Dashboard

The objective is to support healthcare professionals with accurate, explainable, and evidence-based clinical decision making.

🚀 Key Features

✅ Frailty Prediction

✅ Hospitalization Prediction

✅ Fall Risk Prediction

✅ Explainable AI using SHAP

✅ Personalized Clinical Recommendations

✅ Hybrid Retrieval-Augmented Generation

✅ Evidence-backed Clinical Question Answering

✅ AI Trust Center

✅ Flask Dashboard

✅ External Validation using eICU Dataset

🏗 System Architecture

Replace this with your architecture figure.

Electronic Health Records
          │
          ▼
Data Preprocessing
          │
          ▼
Feature Engineering
          │
          ▼
Outcome Label Engineering
          │
          ▼
XGBoost Prediction Models
          │
          ▼
Explainable AI (SHAP)
          │
          ▼
Clinical Recommendation Engine
          │
          ▼
Hybrid RAG
          │
          ▼
Clinical Dashboard
📊 Workflow
MIMIC-IV
        │
        ▼
Preprocessing
        │
        ▼
Feature Engineering
        │
        ▼
Model Development
        │
        ▼
SHAP
        │
        ▼
Recommendation Engine
        │
        ▼
Hybrid RAG
        │
        ▼
Dashboard
        │
        ▼
External Validation
(eICU)
📂 Dataset
Development Dataset
MIMIC-IV Critical Care Database
External Validation Dataset
eICU Collaborative Research Database

Note: Due to PhysioNet data usage agreements, the original datasets are not included in this repository. Researchers can obtain access through PhysioNet after completing the required credentialing process.

⚙️ Technologies Used
Category	Technology
Programming	Python
Machine Learning	XGBoost
Explainability	SHAP
Backend	Flask, FastAPI
Embeddings	all-MiniLM-L6-v2
Vector Search	FAISS
Lexical Search	BM25
Re-ranking	Cross Encoder
LLM	Microsoft Phi-3
Database	SQLite
Dashboard	HTML, CSS, JavaScript
🤖 Machine Learning Pipeline
Preprocessed Dataset
        │
        ▼
Feature Selection
        │
        ▼
Label Encoding
        │
        ▼
Train-Test Split
        │
        ▼
Standard Scaling
        │
        ▼
XGBoost
        │
        ▼
Prediction
        │
        ▼
Performance Evaluation
        │
        ▼
Feature Importance
        │
        ▼
Model Saving
📚 Hybrid RAG Pipeline
Clinical Guidelines
        │
        ▼
Text Cleaning
        │
        ▼
RecursiveCharacterTextSplitter
        │
        ▼
Sentence Transformer
(all-MiniLM-L6-v2)
        │
        ▼
FAISS + BM25
        │
        ▼
Top-5 Hybrid Retrieval
        │
        ▼
Cross Encoder Re-ranking
        │
        ▼
Top-5 Context
        │
        ▼
Phi-3 LLM
        │
        ▼
Evidence-backed Clinical Response
📈 Results
Internal Validation (MIMIC-IV)
Model	Accuracy
Frailty	88.93%
Hospitalization	80.91%
Fall Risk	87.06%
External Validation (eICU)
Model	Accuracy
Frailty	50.83%
Hospitalization	39.67%
Fall Risk	53.18%
📸 Dashboard

Add screenshots here.

Example:

screenshots/

home.png

prediction.png

shap.png

recommendation.png

rag_chat.png

analytics.png
📂 Repository Structure
Frailty-Forecasting-CDSS/

│── dashboard/

│── preprocessing/

│── feature_engineering/

│── models/

│── explainability/

│── recommendation_engine/

│── rag/

│── evaluation/

│── docs/

│── screenshots/

│── README.md

│── requirements.txt

│── LICENSE
▶️ Installation
git clone https://github.com/YourUsername/Frailty-Forecasting-Clinical-Decision-Support-System.git

cd Frailty-Forecasting-Clinical-Decision-Support-System

pip install -r requirements.txt
▶️ Run
python dashboard/app.py
📖 References

Include the IEEE references from your report.

👩‍💻 Author

Bindhu Madhavi Kona

M.Sc. Artificial Intelligence & Data Science

ANRF PAIR Research Intern

Indian Institute of Technology Hyderabad
