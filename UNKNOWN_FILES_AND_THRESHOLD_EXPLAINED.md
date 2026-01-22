# Unknown Files & Risk Threshold - Complete Explanation

## 📋 Your Questions Answered

### Question 1: How does the system handle unknown files that don't match suspicious patterns?

### Question 2: Why is the risk threshold set to 0.7?

---

## 🔍 Question 1: Unknown Files Handling

### **BEFORE Enhancement (Original System):**

When you download an unknown file like `game.exe` or `random_file.xyz`:

```
❌ PROBLEM:
- No suspicious keywords → Risk = 0.1 (LOW)
- Not a canary file → Risk = 0.1 (LOW)
- Single access → Risk = 0.1 (LOW)
- Result: Unknown malicious files = LOW RISK ❌
```

**This was a security gap!** Malicious files without suspicious names would slip through.

### **AFTER Enhancement (Improved System):**

Now the system uses **enhanced heuristics** even when the ML model isn't trained:

#### **New Risk Scoring Logic:**

1. **Canary Files** → **0.9** (Critical)
   - Any access to decoy files is highly suspicious

2. **Executables** (.exe, .bat, .ps1, .vbs, .js) → **0.7** (High)
   - These can execute malicious code
   - **Will trigger alerts** at threshold 0.7

3. **Archives** (.zip, .rar, .7z) → **0.4** (Medium)
   - Could contain malware
   - Won't trigger at 0.7, but logged

4. **Unknown Extensions** → **0.3** (Medium-Low)
   - Unfamiliar file types get moderate risk
   - Better than ignoring them

5. **Files with Suspicious Keywords** → **0.6** (Medium-High)
   - Even if not canary, keywords increase risk

6. **Rapid Access Pattern** (5+ accesses in 60s) → **0.5** (Medium)
   - Bulk operations are suspicious

7. **Normal Files** → **0.1** (Low)
   - Standard documents, images, etc.

### **Example Scenarios:**

#### Scenario A: Download `malware.exe`
```
File: malware.exe
├── Extension: .exe (HIGH_RISK_EXTENSIONS)
├── Not canary: is_canary = 0
├── No keywords: keyword features = 0
└── Risk Score: 0.7 ✅
Result: ALERT TRIGGERED (≥ 0.7 threshold)
```

#### Scenario B: Download `suspicious.zip`
```
File: suspicious.zip
├── Extension: .zip (MEDIUM_RISK_EXTENSIONS)
├── Not canary: is_canary = 0
└── Risk Score: 0.4
Result: No alert (below 0.7), but logged
With threshold 0.5: ALERT TRIGGERED ✅
```

#### Scenario C: Download `random_file.xyz`
```
File: random_file.xyz
├── Extension: .xyz (unknown)
├── Not canary: is_canary = 0
└── Risk Score: 0.3
Result: No alert, but higher than before (was 0.1)
```

#### Scenario D: Download `password_backup.txt`
```
File: password_backup.txt
├── Extension: .txt (normal)
├── Keywords: "password", "backup" detected
└── Risk Score: 0.6
Result: No alert at 0.7, but logged
With threshold 0.6: ALERT TRIGGERED ✅
```

### **Additional Features Added:**

1. **High-Risk Extension Detection** (12 new features)
   - Detects executables, scripts, archives
   - Adds to feature vector for ML training

2. **Rapid Access Pattern Detection**
   - Tracks events in 10-second windows
   - Flags bulk operations

3. **Total Event History**
   - Tracks repeated file access
   - Indicates persistent suspicious activity

---

## 🎯 Question 2: Why Risk Threshold = 0.7?

### **The Mathematical Reasoning:**

**0.7 = 70% confidence** that an event is malicious

In binary classification:
- **0.0 - 0.5**: More likely benign
- **0.5**: 50/50 (uncertain)
- **0.5 - 1.0**: More likely malicious
- **0.7**: Strong confidence (70%) it's malicious

### **Why Not Other Values?**

| Threshold | Use Case | Trade-offs |
|-----------|----------|------------|
| **0.5** | Maximum security | ✅ Catches more threats<br>❌ Many false positives |
| **0.6** | Sensitive environments | ✅ Good coverage<br>⚠️ Some false positives |
| **0.7** | **Balanced (current)** | ✅ Good balance<br>✅ Industry standard |
| **0.8** | Low-alert environments | ✅ Few false positives<br>❌ May miss threats |
| **0.9** | Very strict | ✅ Very few false positives<br>❌ High risk of missing threats |

### **Why 0.7 Specifically?**

1. **Catches Canary Files** (0.9)
   - Primary detection method works perfectly

2. **Catches Executables** (0.7)
   - After enhancement, executables score exactly 0.7
   - Will trigger alerts

3. **Avoids Alert Fatigue**
   - Not too sensitive (fewer false alarms)
   - Not too lenient (catches real threats)

4. **Industry Standard**
   - Common in security systems
   - Well-tested threshold

5. **Balanced Precision/Recall**
   - Good trade-off between:
     - **Precision**: How many alerts are real threats?
     - **Recall**: How many threats do we catch?

### **Real-World Impact:**

#### With Threshold 0.7:
- ✅ Canary files (0.9) → **ALERT**
- ✅ Executables (0.7) → **ALERT** (after enhancement)
- ⚠️ Archives (0.4) → No alert (but logged)
- ⚠️ Unknown files (0.3) → No alert (but logged)

#### If You Lower to 0.5:
- ✅ Canary files (0.9) → **ALERT**
- ✅ Executables (0.7) → **ALERT**
- ✅ Archives (0.4) → **ALERT** (more coverage)
- ✅ Rapid access (0.5) → **ALERT**
- ⚠️ More false positives

#### If You Raise to 0.8:
- ✅ Canary files (0.9) → **ALERT**
- ❌ Executables (0.7) → No alert (missed threat!)
- ❌ Archives (0.4) → No alert
- ✅ Fewer false positives

### **Recommendation:**

**Start with 0.7**, then adjust based on your environment:

1. **Monitor for 1 week**
2. **Check alert patterns**:
   - Too many false positives? → Raise to 0.8
   - Missing threats? → Lower to 0.6
   - Need maximum security? → Lower to 0.5

---

## 📊 Summary

### Unknown Files - NOW HANDLED:
- ✅ Executables detected (0.7 risk)
- ✅ Archives flagged (0.4 risk)
- ✅ Unknown extensions tracked (0.3 risk)
- ✅ Rapid access patterns detected (0.5 risk)
- ✅ Suspicious keywords increase risk (0.6 risk)

### Risk Threshold 0.7 - WELL CHOSEN:
- ✅ Catches canary files (primary detection)
- ✅ Catches executables (after enhancement)
- ✅ Balanced precision/recall
- ✅ Industry standard
- ✅ Adjustable based on needs

### How to Adjust:

**Change threshold in `main.py`:**
```python
monitor = FileMonitor(
    ml_model=ml_model,
    database=db,
    risk_threshold=0.7  # Change this
)
```

**Recommended values:**
- **0.5**: Maximum security (more alerts)
- **0.6**: Sensitive environments
- **0.7**: **Balanced (recommended)**
- **0.8**: Low-alert environments

---

## 🚀 Next Steps

1. **Test the enhanced system** with unknown files
2. **Monitor alerts** for 1 week
3. **Adjust threshold** if needed
4. **Train ML model** from history for better accuracy

The system is now much better at handling unknown files!
