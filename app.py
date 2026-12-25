from pathlib import Path

import joblib
import pandas as pd
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field

from feature_extraction import extract_features

app = FastAPI(title="Phishing URL Detector", version="1.0.0")

MODEL_PATH = Path(__file__).with_name("phishing_model.pkl")
model = joblib.load(MODEL_PATH)

FEATURE_ORDER = [
    "url_length",
    "valid_url",
    "at_symbol",
    "sensitive_words_count",
    "path_length",
    "isHttps",
    "nb_dots",
    "nb_hyphens",
    "nb_and",
    "nb_or",
    "nb_www",
    "nb_com",
    "nb_underscore",
]


class URLRequest(BaseModel):
    url: str = Field(min_length=1, max_length=2048)


@app.get("/", response_class=HTMLResponse)
def home():
    return """
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Phishing URL Detector</title>
  <style>
    * { box-sizing: border-box; }
    body {
      margin: 0; min-height: 100vh; display: grid; place-items: center;
      padding: 24px; background: #0e1117; color: #e8edf2;
      font-family: Arial, sans-serif;
    }
    .card {
      width: 100%; max-width: 620px; padding: 36px;
      background: #171d27; border: 1px solid #293445;
      border-radius: 16px; box-shadow: 0 18px 55px #0005;
    }
    h1 { margin: 0 0 10px; text-align: center; color: #61a5c2; }
    .subtitle { text-align: center; color: #aab6c5; margin-bottom: 30px; }
    label { display: block; margin-bottom: 9px; font-weight: bold; }
    input {
      width: 100%; padding: 14px; border-radius: 8px;
      border: 1px solid #46566b; background: #0e1117;
      color: white; font-size: 16px; outline: none;
    }
    input:focus { border-color: #61a5c2; }
    button {
      width: 100%; margin-top: 16px; padding: 13px;
      border: 0; border-radius: 8px; background: #2c7da0;
      color: white; font-size: 16px; font-weight: bold; cursor: pointer;
    }
    button:hover { background: #61a5c2; }
    button:disabled { opacity: .6; cursor: wait; }
    #result {
      display: none; margin-top: 22px; padding: 16px;
      border-radius: 8px; line-height: 1.5; overflow-wrap: anywhere;
    }
    .safe { display: block !important; background: #123b2b; border: 1px solid #26734e; }
    .suspicious { display: block !important; background: #481f25; border: 1px solid #a33c49; }
    .error { display: block !important; background: #49391b; border: 1px solid #a17b2e; }
    .note { margin-top: 20px; color: #8997a8; font-size: 12px; text-align: center; }
  </style>
</head>
<body>
  <main class="card">
    <h1>🔍 Phishing URL Detector</h1>
    <p class="subtitle">Paste a URL below to check whether it may be safe or suspicious.</p>
    <form id="url-form">
      <label for="url">Enter a URL</label>
      <input id="url" type="text" placeholder="https://example.com" maxlength="2048" required>
      <button id="submit" type="submit">Check URL</button>
    </form>
    <div id="result" role="status" aria-live="polite"></div>
    <p class="note">Predictions are model-based estimates, not a guarantee that a website is safe.</p>
  </main>
  <script>
    const form = document.getElementById("url-form");
    const input = document.getElementById("url");
    const button = document.getElementById("submit");
    const result = document.getElementById("result");

    form.addEventListener("submit", async (event) => {
      event.preventDefault();
      result.className = "";
      result.style.display = "block";
      result.textContent = "Analyzing URL...";
      button.disabled = true;
      button.textContent = "Analyzing...";

      try {
        const response = await fetch("/predict", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ url: input.value.trim() })
        });
        const data = await response.json();
        if (!response.ok) throw new Error(data.detail || "Unable to analyze this URL.");

        result.className = data.prediction === "SAFE" ? "safe" : "suspicious";
        result.textContent = data.prediction === "SAFE"
          ? "✅ SAFE — Legitimate confidence: " + data.confidence.toFixed(1) + "%"
          : "⚠️ SUSPICIOUS — Phishing risk: " + data.confidence.toFixed(1) + "%";
      } catch (error) {
        result.className = "error";
        result.textContent = error.message || "Something went wrong. Please try again.";
      } finally {
        button.disabled = false;
        button.textContent = "Check URL";
      }
    });
  </script>
</body>
</html>
"""


@app.post("/predict")
def predict_url(request: URLRequest):
    url = request.url.strip()
    if not url:
        raise HTTPException(status_code=400, detail="Please enter a URL.")

    if "://" not in url:
        url = "https://" + url

    try:
        features = extract_features(url)
        input_df = pd.DataFrame([features])[FEATURE_ORDER]
        prediction = int(model.predict(input_df)[0])
        probabilities = model.predict_proba(input_df)[0]
        class_index = list(model.classes_).index(prediction)
        confidence = float(probabilities[class_index]) * 100
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail="The URL could not be analyzed.") from exc

    return {
        "prediction": "SUSPICIOUS" if prediction == 0 else "SAFE",
        "confidence": confidence,
    }


@app.get("/health")
def health():
    return {"status": "ok"}
