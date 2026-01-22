# Ransomware Canary ML Backend

A Windows-targeted Python backend for an ML-powered ransomware early-warning system using FastAPI. This system monitors selected folders, generates decoy (canary) files, and uses machine learning to detect suspicious file access patterns.

## 🎯 Features

- **Selective Folder Monitoring**: Choose which folders to monitor via API
- **File System Monitoring**: Real-time detection of file read, write, rename, and delete events
- **Canary File System**: Automatic generation of realistic decoy files
- **ML-Powered Detection**: Uses scikit-learn (Random Forest) for risk scoring
- **Alert System**: SQLite-based alert storage and retrieval
- **RESTful API**: Complete FastAPI backend with comprehensive endpoints
- **Safe Testing**: Includes simulation script for testing without real threats

## 📋 Requirements

- Python 3.8 or higher
- Windows OS
- Internet connection (for initial package installation)

## 🚀 Setup Instructions

### 1. Create Virtual Environment

```powershell
# Navigate to project directory
cd C:\Users\ASUS\OneDrive\Documents\coding\ransomware-canary-ml

# Create virtual environment
python -m venv venv

# Activate virtual environment
.\venv\Scripts\Activate.ps1
```

### 2. Install Dependencies

```powershell
pip install -r requirements.txt
```

### 3. Run the Backend

```powershell
python main.py
```

The server will start on `http://localhost:8000`

## 📡 API Endpoints

### Health & Status

- `GET /` - Root endpoint with API information
- `GET /health` - Health check
- `GET /status` - System status (monitored folders, alerts count, etc.)

### Folder Management

- `POST /folders/add` - Add a folder to monitoring
  ```json
  {
    "folder_path": "C:\\Users\\YourName\\Downloads"
  }
  ```

- `POST /folders/remove` - Remove a folder from monitoring
  ```json
  {
    "folder_path": "C:\\Users\\YourName\\Downloads"
  }
  ```

- `GET /folders` - List all monitored folders

### Canary Files

- `POST /canary/generate` - Generate canary files in a folder
  ```json
  {
    "folder_path": "C:\\Users\\YourName\\Downloads",
    "count": 5
  }
  ```

### Alerts & Logs

- `GET /alerts?limit=100` - Get recent alerts
- `GET /logs?limit=100` - Get recent file access logs

### ML Model

- `POST /ml/train` - Manually trigger ML model training from history

### Validation (Demo/Defense)

- `GET /validation/metrics` - Validation report (TP/TN/FP/FN-style metrics + canary detection)
- `GET /validation/canary-detection` - Canary detection rate (target: 100%)

## 🧪 Testing with Terminal

### Using curl (PowerShell)

```powershell
# Check health
curl http://localhost:8000/health

# Add a folder to monitor (replace with your path)
$body = @{
    folder_path = "C:\Users\ASUS\Downloads"
} | ConvertTo-Json
Invoke-RestMethod -Uri "http://localhost:8000/folders/add" -Method POST -Body $body -ContentType "application/json"

# List monitored folders
curl http://localhost:8000/folders

# Generate canary files
$body = @{
    folder_path = "C:\Users\ASUS\Downloads"
    count = 5
} | ConvertTo-Json
Invoke-RestMethod -Uri "http://localhost:8000/canary/generate" -Method POST -Body $body -ContentType "application/json"

# View alerts
curl http://localhost:8000/alerts

# View logs
curl http://localhost:8000/logs

# Check status
curl http://localhost:8000/status
```

### Using Python Script

```python
import requests

BASE_URL = "http://localhost:8000"

# Add folder
response = requests.post(
    f"{BASE_URL}/folders/add",
    json={"folder_path": "C:\\Users\\ASUS\\Downloads"}
)
print(response.json())

# Generate canary files
response = requests.post(
    f"{BASE_URL}/canary/generate",
    json={"folder_path": "C:\\Users\\ASUS\\Downloads", "count": 5}
)
print(response.json())

# Get alerts
response = requests.get(f"{BASE_URL}/alerts")
print(response.json())
```

### Using the Simulation Script

The included `simulate_attack.py` script safely simulates ransomware behavior:

```powershell
# Make sure backend is running first
python main.py

# In another terminal, run simulation
python simulate_attack.py
```

This script will:
1. Check if server is running
2. Find monitored folders
3. Locate or generate canary files
4. Simulate suspicious file access patterns
5. Display generated alerts

### Validation Metrics (Optional)

You can generate a local validation report from your current SQLite data:

```powershell
python validation_metrics.py
```

## 📁 Project Structure

```
ransomware-canary-ml/
├── main.py                 # Main entry point
├── routes.py               # FastAPI routes and endpoints
├── monitor.py              # File system monitoring (watchdog)
├── canary_generator.py     # Canary file generation
├── ml_model.py             # ML model and feature extraction
├── database.py             # SQLite database operations
├── simulate_attack.py       # Safe attack simulation script
├── requirements.txt        # Python dependencies
├── README.md               # This file
└── ransomware_canary.db    # SQLite database (created on first run)
```

## 🔍 How It Works

1. **Folder Selection**: User selects folders to monitor via API
2. **File Monitoring**: Watchdog library monitors file system events in selected folders
3. **Canary Files**: System generates realistic decoy files (e.g., `Passwords.txt`, `Payroll_2025.xlsx`)
4. **Feature Extraction**: Each file event is analyzed for:
   - Filename keywords (password, backup, admin, etc.)
   - File extension
   - Folder depth
   - Access frequency
   - Whether it's a canary file
5. **ML Classification**: Random Forest model scores events (0-1 risk score)
6. **Alert Generation**: Events with risk score ≥ 0.7 trigger alerts
7. **Storage**: All events and alerts stored in SQLite database

## 🎓 ML Model

- **Algorithm**: Random Forest Classifier (default) or Logistic Regression
- **Features**: 40+ features extracted from file events
- **Training**: Auto-trains from historical data (canary file access = suspicious)
- **Risk Threshold**: 0.7 (configurable)

## ⚠️ Important Notes

- **Windows Paths**: Use double backslashes (`\\`) or raw strings in JSON
- **Permissions**: Ensure the application has read/write permissions to monitored folders
- **Testing**: The simulation script is safe and only touches canary files
- **Database**: SQLite database is created automatically on first run

## 🔧 Configuration

You can modify these settings in the code:

- **Risk Threshold**: Change `risk_threshold` in `monitor.py` (default: 0.7)
- **ML Model Type**: Change `model_type` in `ml_model.py` ("random_forest" or "logistic_regression")
- **Port**: Change port in `main.py` (default: 8000)

## 📊 API Documentation

Once the server is running, visit:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## 🐛 Troubleshooting

1. **Port already in use**: Change port in `main.py` or stop other services on port 8000
2. **Folder not found**: Ensure folder path is correct and exists
3. **Permission errors**: Run with appropriate permissions or choose accessible folders
4. **ML model not trained**: Model uses heuristics initially; train with `/ml/train` endpoint

## 📝 License

This project is built for hackathon/educational purposes.

## 🚀 Next Steps

- Add frontend integration
- Enhance ML features
- Add email/SMS notifications
- Implement user authentication
- Add more sophisticated canary file types
