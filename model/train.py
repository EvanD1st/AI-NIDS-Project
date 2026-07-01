import os
import joblib
import pandas as pd
from sklearn.datasets import fetch_kddcup99
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.metrics import classification_report, accuracy_score

def prepare_data():
    print("Fetching KDD Cup 99 dataset (10%)...")
    # Fetch 10% of the dataset to keep training fast for the demo
    dataset = fetch_kddcup99(subset='SA', percent10=True, as_frame=True)
    df = dataset.frame
    
    # KDD Cup 99 labels
    # Decode bytes to string if needed
    for col in df.select_dtypes([object]).columns:
        if type(df[col].iloc[0]) is bytes:
            df[col] = df[col].apply(lambda x: x.decode('utf-8'))

    print(f"Dataset shape: {df.shape}")

    # Features and labels
    X = df.drop('labels', axis=1)
    y = df['labels']

    # Convert specific attack types to binary: 'normal.' vs 'malicious'
    # In KDD99, normal traffic is labeled as 'normal.'
    y_binary = y.apply(lambda x: 0 if x == 'normal.' else 1)

    # Identify categorical columns
    categorical_cols = ['protocol_type', 'service', 'flag']
    
    # We will use LabelEncoder for simplicity, but we must save them to use during inference
    encoders = {}
    for col in categorical_cols:
        le = LabelEncoder()
        # Add a default 'unknown' class to handle unseen categories during inference
        le.fit(list(X[col].astype(str).unique()) + ['unknown'])
        X[col] = le.transform(X[col].astype(str))
        encoders[col] = le

    # Split the dataset
    X_train, X_test, y_train, y_test = train_test_split(X, y_binary, test_size=0.2, random_state=42)

    # Get raw test data for simulator
    _, X_test_raw, _, y_test_raw_labels = train_test_split(df.drop('labels', axis=1), y, test_size=0.2, random_state=42)

    # Scale the numerical features
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)

    # Store actual attack names in the raw test set
    X_test_raw['label'] = y_test_raw_labels

    return X_train_scaled, X_test_scaled, y_train, y_test, encoders, scaler, X_test_raw

def train_model():
    os.makedirs('saved_models', exist_ok=True)

    X_train, X_test, y_train, y_test, encoders, scaler, X_test_raw = prepare_data()

    print("Training Random Forest Classifier...")
    # Use max_depth to keep the model relatively small and fast
    rf_model = RandomForestClassifier(n_estimators=50, max_depth=10, random_state=42, n_jobs=-1)
    rf_model.fit(X_train, y_train)

    print("Evaluating model...")
    y_pred = rf_model.predict(X_test)
    print(f"Accuracy: {accuracy_score(y_test, y_pred):.4f}")
    print("\nClassification Report:")
    print(classification_report(y_test, y_pred, target_names=['Normal', 'Malicious']))

    print("Saving model and preprocessors...")
    joblib.dump(rf_model, 'saved_models/rf_model.joblib')
    joblib.dump(encoders, 'saved_models/encoders.joblib')
    joblib.dump(scaler, 'saved_models/scaler.joblib')
    
    # Save a small sample of raw data for the simulator to use
    X_test_raw.to_csv('saved_models/sample_traffic.csv', index=False)
    print("Saved sample traffic for simulation.")
    print("Training complete.")

if __name__ == "__main__":
    train_model()
