# Risk Threshold Configuration Guide

## Understanding Risk Scores

### Risk Score Range: 0.0 to 1.0

- **0.0 - 0.3**: **LOW RISK** - Normal file operations
- **0.3 - 0.5**: **MEDIUM RISK** - Suspicious but not critical
- **0.5 - 0.7**: **HIGH RISK** - Likely suspicious activity
- **0.7 - 1.0**: **CRITICAL RISK** - Very likely malicious

## Current Risk Scoring (After Enhancement)

### Automatic Risk Assignment:

| File Type | Risk Score | Reason |
|-----------|------------|--------|
| Canary files | 0.9 | Decoy files - any access is suspicious |
| Executables (.exe, .bat, .ps1) | 0.7 | Can execute malicious code |
| Archives (.zip, .rar) | 0.4 | Could contain malware |
| Unknown extensions | 0.3 | Unfamiliar file types |
| Files with suspicious keywords | 0.6 | Names suggest sensitive content |
| Rapid access (5+ in 60s) | 0.5 | Bulk operations pattern |
| Normal files | 0.1 | Standard user files |

## Threshold Selection

### Recommended Thresholds:

#### **0.7 (Current - Balanced)**
- **Best for**: General use, balanced security
- **Catches**: Canary files, executables, high-risk patterns
- **Misses**: Some medium-risk files
- **False positives**: Low

#### **0.5 (Sensitive)**
- **Best for**: High-security environments
- **Catches**: Almost all suspicious activity
- **Misses**: Very few threats
- **False positives**: Moderate (more alerts)

#### **0.8 (Strict)**
- **Best for**: Low-alert environments
- **Catches**: Only high-confidence threats
- **Misses**: Medium-risk files
- **False positives**: Very low

#### **0.6 (Moderate)**
- **Best for**: Balanced with more coverage
- **Catches**: Most suspicious activity
- **Misses**: Some low-medium risk
- **False positives**: Low-moderate

## How to Change Threshold

### Method 1: Edit `main.py`
```python
monitor = FileMonitor(
    ml_model=ml_model,
    database=db,
    risk_threshold=0.7  # Change this value
)
```

### Method 2: Add API Endpoint (Future Enhancement)
```python
POST /config/threshold
{
    "threshold": 0.6
}
```

## Real-World Examples

### Scenario 1: User Downloads Game
- File: `game.exe`
- Risk Score: **0.7** (executable)
- Threshold: 0.7
- **Result**: ✅ **ALERT TRIGGERED** (matches threshold)

### Scenario 2: User Downloads Document
- File: `report.pdf`
- Risk Score: **0.1** (normal file)
- Threshold: 0.7
- **Result**: ❌ No alert (below threshold)

### Scenario 3: User Downloads Archive
- File: `backup.zip`
- Risk Score: **0.4** (archive)
- Threshold: 0.7
- **Result**: ❌ No alert (below threshold)
- **With threshold 0.5**: ✅ Alert triggered

### Scenario 4: Ransomware Accesses Canary
- File: `Passwords.txt` (canary)
- Risk Score: **0.9** (canary file)
- Threshold: 0.7
- **Result**: ✅ **ALERT TRIGGERED** (high above threshold)

## Recommendations

1. **Start with 0.7** - Good balance for most use cases
2. **Monitor for 1 week** - See what gets flagged
3. **Adjust based on results**:
   - Too many false positives? → Raise to 0.8
   - Missing threats? → Lower to 0.6
   - Need maximum security? → Lower to 0.5

## Why 0.7 is a Good Default

1. **Catches canary files** (0.9) - Primary detection method
2. **Catches executables** (0.7) - Common attack vector
3. **Avoids alert fatigue** - Not too sensitive
4. **Industry standard** - Common in security systems
5. **Balanced precision/recall** - Good trade-off
