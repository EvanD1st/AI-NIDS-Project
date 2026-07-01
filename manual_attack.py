import requests
import json
import pandas as pd

API_URL = "http://127.0.0.1:8000/predict"

print("Finding a malicious packet in the dataset...")
df = pd.read_csv("saved_models/sample_traffic.csv")

# Find the first row that is NOT normal traffic
malicious_row = df[df['label'] != 'normal.'].iloc[0]

# Print out what attack we found
attack_type = malicious_row['label']
print(f"Found attack: {attack_type}")

# Remove the label column since the API only accepts the raw network features
features_dict = malicious_row.drop('label').to_dict()

# Prepare the payload
payload = {
    "features": features_dict
}

print("\nSending HTTP POST request to API...")
print(json.dumps(payload, indent=2))

try:
    response = requests.post(API_URL, json=payload)
    if response.status_code == 200:
        print("\n--- SYSTEM RESPONSE ---")
        print(f"Detection Result: {response.json()['prediction']}")
        if response.json()['prediction'] == 'Malicious':
            print("SUCCESS: The Intrusion was detected by the AI!")
    else:
        print(f"API Error: {response.status_code} - {response.text}")
except requests.exceptions.ConnectionError:
    print("Failed to connect. Make sure the FastAPI backend is running via start.ps1!")
