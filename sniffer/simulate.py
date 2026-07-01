import time
import json
import requests
import pandas as pd
import random

API_URL = "http://127.0.0.1:8000/predict"
DATA_FILE = "saved_models/sample_traffic.csv"

def simulate_traffic():
    print(f"Loading sample traffic from {DATA_FILE}...")
    try:
        df = pd.read_csv(DATA_FILE)
    except FileNotFoundError:
        print("Error: sample_traffic.csv not found. Please run training script first.")
        return

    # We don't want to send the label to the API
    features_df = df.drop('label', axis=1)

    print("Starting simulation... Press Ctrl+C to stop.")
    try:
        # Loop over a random sample of rows forever
        while True:
            # Pick a random row
            row_idx = random.randint(0, len(features_df) - 1)
            row = features_df.iloc[row_idx]
            
            # Convert row to dictionary
            packet_dict = row.to_dict()

            payload = {
                "features": packet_dict
            }

            try:
                response = requests.post(API_URL, json=payload)
                if response.status_code == 200:
                    result = response.json()
                    print(f"Sent packet {row_idx} -> Prediction: {result['prediction']}")
                else:
                    print(f"API Error: {response.status_code} - {response.text}")
            except requests.exceptions.ConnectionError:
                print("Failed to connect to API. Is the server running?")
                time.sleep(2)
            
            # Wait a short amount of time before sending the next packet (simulate network flow)
            # Sleep between 0.1 and 1 second
            time.sleep(random.uniform(0.1, 1.0))
            
    except KeyboardInterrupt:
        print("\nSimulation stopped.")

if __name__ == "__main__":
    simulate_traffic()
