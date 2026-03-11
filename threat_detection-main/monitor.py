import feedparser
import torch
import json
from transformers import AutoTokenizer, AutoModelForSequenceClassification

MODEL_PATH = "CyberSentinel_Extension"

print("Loading AI model...")

tokenizer = AutoTokenizer.from_pretrained(MODEL_PATH)
model = AutoModelForSequenceClassification.from_pretrained(MODEL_PATH)

with open("CyberSentinel_Extension/label_map.json") as f:
    label_map = json.load(f)

print("Model Loaded Successfully")


def predict(text):

    inputs = tokenizer(text, return_tensors="pt", truncation=True, padding=True)

    with torch.no_grad():
        outputs = model(**inputs)

    pred = torch.argmax(outputs.logits).item()

    return label_map[str(pred)]


print("\nFetching threat feed...\n")

feed = feedparser.parse(
    "https://feeds.feedburner.com/TheHackersNews"
)

for entry in feed.entries[:10]:

    text = entry.title

    category = predict(text)

    print("Threat:", text)
    print("Prediction:", category)
    print("------------------------")