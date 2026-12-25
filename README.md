# 🔍 Phishing URL Detector

A machine learning-based web application that analyzes URLs and classifies them as **Safe** or **Suspicious** using a trained Random Forest model.

## 🚀 Live Demo

**Try the application here:** [Phishing URL Detector](https://url-detector-joddpoqn1-hardik-rajput.vercel.app)

You can open the link in your browser and check a URL without installing anything.

## Overview

Phishing attacks use deceptive links to trick people into visiting malicious websites or sharing sensitive information. This project uses machine learning to identify URL patterns that may be associated with phishing.

## Features

- Analyze a URL and classify it as **Safe** or **Suspicious**
- Extract 13 URL-related features for prediction
- Display a prediction confidence score
- Simple web interface
- FastAPI backend deployed on Vercel
- Separate Streamlit version retained in `streamlit_app.py`

## How It Works

1. Enter a URL in the web interface.
2. The application extracts 13 features from the URL, such as URL length, HTTPS usage, special characters, and domain patterns.
3. The extracted features are passed to a trained Random Forest classifier.
4. The model returns a **Safe** or **Suspicious** prediction with a confidence score.

The result is an estimate from a machine learning model, not a guarantee that a website is safe. Avoid entering sensitive information on websites you do not trust.

## Tech Stack

- **Python** — core programming language
- **FastAPI** — web application backend
- **scikit-learn** — Random Forest model
- **pandas** — model input handling
- **Requests** — URL connectivity checks
- **Vercel** — deployment and hosting
- **Streamlit** — alternative interface in `streamlit_app.py`

## Model Performance

- **Accuracy:** 91.6% on the project's held-out test data

Actual performance may vary on URLs that were not represented in the training data.

## Run Locally

### 1. Clone the repository

```bash
git clone https://github.com/HardikRajput07/URL-Detector.git
cd URL-Detector
```

### 2. Create and activate a virtual environment

**Windows:**

```bash
python -m venv venv
venv\Scripts\activate
```

**macOS / Linux:**

```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Start the FastAPI application

```bash
uvicorn app:app --reload
```

Open [http://127.0.0.1:8000](http://127.0.0.1:8000) in your browser.

Useful API endpoints:

- `/` — web interface
- `/docs` — interactive API documentation
- `/health` — application health check

## Project Files

- `app.py` — FastAPI application and web interface
- `streamlit_app.py` — alternative Streamlit interface
- `feature_extraction.py` — extracts URL features
- `phishing_model.pkl` — trained machine learning model
- `train_model.py` — model training script
- `data.csv` — dataset
- `requirements.txt` — Python dependencies

## Future Improvements

- Expand the training dataset to improve generalization
- Add browser extension support
- Explore additional URL and domain-related signals

## Authors

- Hardik Rajput
- Vyom Panchal
