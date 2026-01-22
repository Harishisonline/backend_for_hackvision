# Quick Start Guide

## 🚀 Get Started in 3 Steps

### Step 1: Setup Environment
```powershell
# Create and activate virtual environment
python -m venv venv
.\venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt
```

### Step 2: Start the Backend
```powershell
python main.py
```

You should see:
```
✓ Database initialized
✓ ML model initialized
✓ File monitor started
Server running on http://localhost:8000
```

### Step 3: Test the API

**Option A: Use the test script**
```powershell
# In a new terminal (keep backend running)
python test_api.py
```

**Option B: Use curl/PowerShell**
```powershell
# Add a folder to monitor
$body = @{ folder_path = "C:\Users\ASUS\Downloads" } | ConvertTo-Json
Invoke-RestMethod -Uri "http://localhost:8000/folders/add" -Method POST -Body $body -ContentType "application/json"

# Generate canary files
$body = @{ folder_path = "C:\Users\ASUS\Downloads"; count = 5 } | ConvertTo-Json
Invoke-RestMethod -Uri "http://localhost:8000/canary/generate" -Method POST -Body $body -ContentType "application/json"

# Check alerts
Invoke-RestMethod -Uri "http://localhost:8000/alerts"
```

**Option C: Simulate an attack**
```powershell
# Make sure backend is running, then:
python simulate_attack.py
```

## 📊 View Results

- **API Docs**: http://localhost:8000/docs
- **Status**: http://localhost:8000/status
- **Alerts**: http://localhost:8000/alerts
- **Logs**: http://localhost:8000/logs
- **Validation Metrics (API)**: http://localhost:8000/validation/metrics
- **Canary Detection Rate**: http://localhost:8000/validation/canary-detection

## 🎯 Common Workflow

1. **Start backend**: `python main.py`
2. **Add folder to monitor**: Use `/folders/add` endpoint
3. **Generate canary files**: Use `/canary/generate` endpoint
4. **Trigger events**: Access files in monitored folder or run `simulate_attack.py`
5. **Check alerts**: Use `/alerts` endpoint to see detected threats

## ⚠️ Troubleshooting

- **Port 8000 in use**: Change port in `main.py`
- **Folder not found**: Use absolute paths with double backslashes
- **No alerts**: Canary files need to be accessed to trigger alerts
