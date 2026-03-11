import time
import requests

API_URL = "http://127.0.0.1:5000/predict"
FILE_PATH = "threat_feed.txt"

print("CyberSentinel Threat Monitor Started...\n")

processed_lines = set()

while True:

    try:
        with open(FILE_PATH, "r", encoding="utf-8") as f:
            lines = f.readlines()

        for line in lines:

            text = line.strip()

            if not text:
                continue

            if text in processed_lines:
                continue

            try:

                response = requests.post(
                    API_URL,
                    json={"text": text},
                    timeout=10
                )

                result = response.json()

                threat = result.get("threat_type")
                confidence_str = result.get("confidence", "0%")

                # convert "92.34%" → 92.34
                confidence = float(confidence_str.replace("%",""))

                # Only show high confidence predictions
                if confidence >= 70:

                    print("Scanning:", text)
                    print("Threat:", threat)
                    print("Confidence:", confidence_str)
                    print("-----------------------------")

                processed_lines.add(text)

                time.sleep(1)

            except Exception as api_error:
                print("API error:", api_error)

        time.sleep(5)

    except Exception as file_error:
        print("File error:", file_error)
        time.sleep(5)