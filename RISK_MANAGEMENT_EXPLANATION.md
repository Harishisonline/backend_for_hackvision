# Risk Management Explanation

## Question 1: How Does the System Handle Unknown Files?

### Current Behavior

When you download an unknown file that doesn't match suspicious keywords:

#### **If Model is NOT Trained (Current State):**
```
Unknown file (e.g., "game.exe", "document.pdf", "random_file.xyz")
├── No suspicious keywords → All keyword features = 0
├── Not a canary file → is_canary = 0
├── Single access → Access frequency = 1
└── Result: Risk Score = 0.1 (LOW RISK) ❌
```

**Problem**: The system uses a simple heuristic:
- Canary files = 0.9 (high risk)
- Everything else = 0.1 (low risk)

This means **unknown malicious files will be classified as LOW RISK** if they don't match patterns!

#### **If Model IS Trained:**
The ML model considers multiple features:
1. **Suspicious keywords** (15 features) - All 0 for unknown files
2. **File extension** (9 features) - Unknown extension = 1
3. **Folder depth** - Depends on location
4. **Access frequency** - How many times accessed recently
5. **Is canary** - 0 for unknown files
6. **Event type** - created, modified, deleted, etc.
7. **Filename length** - Longer names might be suspicious
8. **Has numbers** - Filenames with numbers

**Better, but still has limitations**:
- If the model was only trained on canary vs normal files, it might not recognize truly malicious patterns
- Unknown extensions might be flagged, but not strongly
- Single file access might not trigger alerts

### The Gap

**Current limitations:**
1. ❌ Unknown malicious files without suspicious names → Low risk
2. ❌ Single file access → Low risk (even if malicious)
3. ❌ No behavioral analysis (e.g., rapid file creation, encryption patterns)
4. ❌ No file content analysis (only filename/extension)

### How to Improve

I'll enhance the system to better handle unknown files by adding:
1. **Behavioral patterns** (rapid file access, bulk operations)
2. **File type analysis** (executables, scripts)
3. **Access pattern analysis** (time-based, frequency-based)
4. **Context-aware scoring** (location, user behavior)

---

## Question 2: Why Risk Threshold = 0.7?

### The Reasoning

**0.7 (70% confidence)** is a common threshold in binary classification, but here's why:

#### **Statistical Reasoning:**
- **0.0 - 0.3**: Very low confidence (likely benign)
- **0.3 - 0.7**: Uncertain (needs monitoring)
- **0.7 - 1.0**: High confidence (likely malicious)

#### **Balance Between:**
- **False Positives (FP)**: Alerting on safe files
  - Lower threshold (e.g., 0.5) → More false alarms
  - Higher threshold (e.g., 0.9) → Fewer false alarms
  
- **False Negatives (FN)**: Missing real threats
  - Lower threshold → Catch more threats (but more false alarms)
  - Higher threshold → Miss some threats (but fewer false alarms)

#### **Why 0.7 Specifically?**

1. **Standard Practice**: 70% is commonly used in security systems
2. **Canary Files**: Our canary files score 0.9, so 0.7 catches them easily
3. **Balance**: Not too sensitive (avoid alert fatigue), not too lenient (catch threats)
4. **ML Confidence**: In binary classification, 0.7 means "more likely malicious than benign"

### Threshold Selection Guide

| Threshold | Use Case | Pros | Cons |
|-----------|----------|------|------|
| **0.5** | High-security environments | Catches more threats | Many false positives |
| **0.7** | **Balanced (current)** | Good balance | May miss subtle threats |
| **0.8** | Low-alert environments | Fewer false alarms | May miss some threats |
| **0.9** | Very strict | Very few false alarms | High risk of missing threats |

### Adjusting the Threshold

You can change it in `monitor.py`:
```python
monitor = FileMonitor(
    ml_model=ml_model,
    database=db,
    risk_threshold=0.7  # Change this value
)
```

**Recommendations:**
- **Start with 0.7** (current)
- **Lower to 0.6** if you want more alerts
- **Raise to 0.8** if you're getting too many false positives
- **Use 0.5** for maximum security (but expect more alerts)

---

## Recommendations for Unknown Files

### Immediate Improvements Needed:

1. **Add behavioral features**:
   - Rapid file creation (many files in short time)
   - Bulk file access patterns
   - Unusual file extensions in monitored folders
   - Files created in suspicious locations

2. **Enhance risk scoring**:
   - Unknown extensions → Higher base risk
   - Executable files (.exe, .bat, .ps1) → Higher risk
   - Files from downloads → Medium risk
   - Rapid access patterns → Higher risk

3. **Context-aware detection**:
   - Time of access (off-hours = suspicious)
   - User behavior patterns
   - File size anomalies
   - Encryption indicators

Would you like me to implement these improvements?
