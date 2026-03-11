import requests

url = "http://127.0.0.1:5000/predict"

data = {
    "text": "Fake banking login page stealing passwords"
}

response = requests.post(url, json=data)

print(response.json())