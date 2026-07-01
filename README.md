# NIDS Sentinel - Final Year Project

This project contains the Machine Learning API, Traffic Simulator, and React Dashboard for the AI-based Network Intrusion Detection System.

## Prerequisites
Before you run this project, make sure you have the following installed on your laptop:
1. **Python 3.10+** (Make sure to check the box "Add Python to PATH" during installation)
2. **Node.js** (Download the LTS version from nodejs.org)

---

## First-Time Setup Instructions

Open a PowerShell terminal and navigate to this exact folder. Then follow these two steps:

### 1. Set up the Python Backend
Run these commands to create a virtual environment and install the required AI and API libraries:
```powershell
# Create a virtual environment named 'venv'
python -m venv venv

# Activate the virtual environment
.\venv\Scripts\activate

# Install all the required python packages
pip install -r requirements.txt
```

### 2. Set up the Node.js Frontend Dashboard
Keep the terminal open, and run these commands to install the dashboard's packages:
```powershell
cd dashboard
npm install
cd ..
```

---

## How to Run the Demonstration

Once the setup above is complete, you never have to do it again! 
To start the project for your presentation, simply open PowerShell in this folder and run:

```powershell
powershell -ExecutionPolicy Bypass -File .\start.ps1
```

This will automatically launch three windows:
1. **The FastAPI Server** (Hosts the AI model)
2. **The Traffic Simulator** (Sends fake traffic to the API)
3. **The React Dashboard** (Will automatically open `http://localhost:5173` in your browser)

### Manual Attack Test
If you want to manually prove the system detects an attack (without waiting for the random simulator), you can open a new terminal window while the system is running and execute:
```powershell
.\venv\Scripts\python.exe manual_attack.py
```
This will send a malicious 'Neptune' network packet, and you will see the dashboard instantly catch it!
