## API Endpoints and Response Formats

### 1. `GET /`

**Description**: Root info and endpoint list.

**Response:**

```json
{
  "message": "Ransomware Canary ML Backend",
  "version": "1.0.0",
  "endpoints": [
    "/health",
    "/folders",
    "/folders/add",
    "/folders/remove",
    "/canary/generate",
    "/alerts",
    "/logs",
    "/status"
  ]
}
```

---

### 2. `GET /health`

**Description**: Health check.

**Response:**

```json
{
  "status": "healthy"
}
```

---

### 3. `POST /folders/add`

**Description**: Add a folder to monitoring.

**Request body:**

```json
{
  "folder_path": "C:\\Users\\ASUS\\Downloads"
}
```

**Success (200):**

```json
{
  "message": "Started monitoring folder: C:\\Users\\ASUS\\Downloads",
  "folder_path": "C:\\Users\\ASUS\\Downloads"
}
```

**Error (400, folder invalid or already monitored):**

```json
{
  "detail": "Folder does not exist: C:\\Users\\ASUS\\Downloads"
}
```

or

```json
{
  "detail": "Folder is already being monitored"
}
```

**Error (500, monitor failure):**

```json
{
  "detail": "Failed to start monitoring folder"
}
```

---

### 4. `POST /folders/remove`

**Description**: Remove a folder from monitoring.

**Request body:**

```json
{
  "folder_path": "C:\\Users\\ASUS\\Downloads"
}
```

**Success (200):**

```json
{
  "message": "Stopped monitoring folder: C:\\Users\\ASUS\\Downloads",
  "folder_path": "C:\\Users\\ASUS\\Downloads"
}
```

**Error (404):**

```json
{
  "detail": "Folder is not being monitored"
}
```

---

### 5. `GET /folders`

**Description**: List all monitored folders.

**Response:**

```json
{
  "monitored_folders": [
    "C:\\Users\\ASUS\\Documents\\TestMonitor",
    "C:\\Users\\ASUS\\Downloads"
  ],
  "count": 2
}
```

---

### 6. `POST /canary/generate`

**Description**: Generate canary files in a monitored folder.

**Request body:**

```json
{
  "folder_path": "C:\\Users\\ASUS\\Downloads",
  "count": 5
}
``>

**Success (200):**

```json
{
  "message": "Generated 3 canary files",
  "folder_path": "C:\\Users\\ASUS\\Downloads",
  "files": [
    "C:\\Users\\ASUS\\Downloads\\Passwords.txt",
    "C:\\Users\\ASUS\\Downloads\\Payroll_2025.xlsx",
    "C:\\Users\\ASUS\\Downloads\\Backup.zip"
  ]
}
```

**Error (400, folder invalid or not monitored):**

```json
{
  "detail": "Folder does not exist: C:\\Users\\ASUS\\Downloads"
}
```

or

```json
{
  "detail": "Folder must be monitored before generating canary files"
}
```

---

### 7. `GET /alerts`

**Description**: Get recent alerts.

**Query params:**

- `limit` (int, default `100`)

**Response:**

```json
{
  "alerts": [
    {
      "id": 4,
      "file_name": "Admin_Credentials.txt",
      "folder_path": "C:\\Users\\ASUS\\Downloads",
      "risk_score": 0.9,
      "event_type": "modified",
      "timestamp": "2026-01-22T13:22:35.932666",
      "is_canary": 1
    }
  ],
  "count": 4
}
```

---

### 8. `GET /logs`

**Description**: Get recent file access logs.

**Query params:**

- `limit` (int, default `100`)

**Response:**

```json
{
  "logs": [
    {
      "id": 4,
      "file_path": "C:\\Users\\ASUS\\Downloads\\Admin_Credentials.txt",
      "event_type": "modified",
      "timestamp": "2026-01-22T13:22:35.928590",
      "is_canary": 1,
      "risk_score": 0.9
    }
  ],
  "count": 4
}
```

---

### 9. `GET /status`

**Description**: Overall system status.

**Response:**

```json
{
  "status": "running",
  "monitored_folders": [
    "C:\\Users\\ASUS\\Documents\\TestMonitor",
    "C:\\Users\\ASUS\\Downloads"
  ],
  "total_alerts": 50,
  "monitor_running": true
}
```

---

### 10. `POST /ml/train`

**Description**: Trigger ML model training from historical data.

**Request body**: none.

**Success (200):**

```json
{
  "message": "Model training completed"
}
```

**Error (500):**

```json
{
  "detail": "Training failed: <error message>"
}
```

---

### 11. `GET /validation/metrics`

**Description**: Full validation/accuracy report.

**Response:**

```json
{
  "report_timestamp": "2026-01-22T14:44:42.433540",
  "classification_metrics": {
    "time_window_hours": 24,
    "total_events": 76,
    "true_positives": 69,
    "true_negatives": 7,
    "false_positives": 0,
    "false_negatives": 0,
    "tp_rate": 90.79,
    "tn_rate": 9.21,
    "fp_rate": 0.0,
    "fn_rate": 0.0,
    "accuracy": 100.0,
    "precision": 100.0,
    "recall": 100.0,
    "f1_score": 100.0
  },
  "canary_detection": {
    "canary_file_accesses": 69,
    "canary_alerts_generated": 69,
    "detection_rate": 100.0,
    "target": 100.0
  },
  "false_positive_analysis": {
    "total_alerts": 69,
    "low_risk_alerts": 0,
    "medium_risk_alerts": 0,
    "high_risk_alerts": 69,
    "executable_alerts": 0,
    "canary_alerts": 69,
    "non_canary_alerts": 0
  },
  "behavioral_detection": {
    "total_events_logged": 76,
    "high_risk_events": 69,
    "events_by_type": {
      "created": 19,
      "modified": 29,
      "deleted": 7
    },
    "alerts_generated": 69,
    "alert_rate": 90.79
  },
  "summary": {
    "overall_accuracy": 100.0,
    "canary_detection_rate": 100.0,
    "precision": 100.0,
    "recall": 100.0,
    "f1_score": 100.0
  }
}
```

---

### 12. `GET /validation/canary-detection`

**Description**: Canary file detection rate only.

**Response:**

```json
{
  "canary_file_accesses": 69,
  "canary_alerts_generated": 69,
  "detection_rate": 100.0,
  "target": 100.0
}
```

