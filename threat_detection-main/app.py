from flask import Flask, request, jsonify
from flask_cors import CORS
import torch
import json
import os
import sqlite3
from transformers import AutoTokenizer, AutoModelForSequenceClassification

# ======================
# Flask Setup
# ======================

app = Flask(__name__)
CORS(app)

# ======================
# Model Path
# ======================

MODEL_PATH = "distilbert-base-uncased-finetuned-sst-2-english"

print("Loading AI model...")

try:
    tokenizer = AutoTokenizer.from_pretrained(MODEL_PATH)
    model = AutoModelForSequenceClassification.from_pretrained(MODEL_PATH)
    model.eval()
    print("Model Loaded Successfully")
except Exception as e:
    print(f"Warning: Could not load model: {e}")
    print("Using fallback model...")
    tokenizer = AutoTokenizer.from_pretrained("distilbert-base-uncased")
    model = AutoModelForSequenceClassification.from_pretrained("distilbert-base-uncased-finetuned-sst-2-english")
    model.eval()
    print("Fallback Model Loaded")

# ======================
# Load Label Map
# ======================

label_map_path = os.path.join(MODEL_PATH, "label_map.json")
if os.path.exists(label_map_path):
    with open(label_map_path) as f:
        label_map = json.load(f)
    label_map = {int(k): v for k, v in label_map.items()}
else:
    # Default label map for sentiment analysis
    label_map = {0: "Safe", 1: "Threat"}

# ======================
# Database Setup
# ======================

def init_db():

    conn = sqlite3.connect("threat_log.db")
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS threats (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        text TEXT,
        category TEXT,
        confidence REAL
    )
    """)

    conn.commit()
    conn.close()


init_db()

# ======================
# Prediction API
# ======================

@app.route("/predict", methods=["POST"])
def predict():

    try:

        data = request.json
        text = data.get("text")

        if not text:
            return jsonify({
                "status": "error",
                "message": "No text provided"
            })

        inputs = tokenizer(
            text,
            return_tensors="pt",
            truncation=True,
            padding=True,
            max_length=512
        )

        with torch.no_grad():
            outputs = model(**inputs)

        logits = outputs.logits
        probabilities = torch.softmax(logits, dim=1)

        confidence, predicted_class = torch.max(probabilities, dim=1)

        predicted_class = predicted_class.item()
        confidence = confidence.item()

        threat_type = label_map[predicted_class]

        # ======================
        # Store in database
        # ======================

        conn = sqlite3.connect("threat_log.db")
        cursor = conn.cursor()

        cursor.execute(
            "INSERT INTO threats (text, category, confidence) VALUES (?, ?, ?)",
            (text, threat_type, confidence)
        )

        conn.commit()
        conn.close()

        return jsonify({
            "status": "success",
            "threat_type": threat_type,
            "confidence": f"{round(confidence * 100, 2)}%"
        })

    except Exception as e:

        return jsonify({
            "status": "error",
            "message": str(e)
        })

# ======================
# Dashboard API
# ======================
@app.route("/threats", methods=["GET"])
def threats():

    conn = sqlite3.connect("threat_log.db")
    cursor = conn.cursor()

    rows = cursor.execute("""
        SELECT text, category, confidence
        FROM threats
        WHERE confidence >= 0.70
        ORDER BY id DESC
        LIMIT 20
    """).fetchall()

    conn.close()

    result = []

    for r in rows:
        result.append({
            "text": r[0],
            "threat": r[1],
            "confidence": f"{round(r[2] * 100, 2)}%"
        })

    return jsonify(result)


# ======================
# Run Server
# ======================

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)