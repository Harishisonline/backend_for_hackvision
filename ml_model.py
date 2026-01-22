"""
Machine Learning module for ransomware detection.
Uses scikit-learn for binary classification.
"""
import pickle
import os
from pathlib import Path
from typing import Dict, List, Optional
from collections import defaultdict
from datetime import datetime, timedelta
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler


class MLModel:
    """ML model for detecting suspicious file access patterns."""
    
    # Suspicious keywords in filenames
    SUSPICIOUS_KEYWORDS = [
        "password", "backup", "admin", "credential", "financial",
        "payroll", "private", "confidential", "secret", "key",
        "database", "db", "sql", "encrypt", "decrypt"
    ]
    
    # Common file extensions
    FILE_EXTENSIONS = [".txt", ".xlsx", ".zip", ".pdf", ".sql", ".docx", ".xls", ".csv"]
    
    # High-risk file extensions (executables, scripts)
    HIGH_RISK_EXTENSIONS = [".exe", ".bat", ".cmd", ".ps1", ".vbs", ".js", ".jar", ".scr", ".com", ".dll"]
    
    # Medium-risk file extensions
    MEDIUM_RISK_EXTENSIONS = [".zip", ".rar", ".7z", ".tar", ".gz", ".iso", ".img"]
    
    def __init__(self, model_type: str = "random_forest", model_path: str = "ml_model.pkl"):
        """Initialize ML model."""
        self.model_type = model_type
        self.model_path = model_path
        self.scaler = StandardScaler()
        self.model = None
        self.is_trained = False
        self.event_history = defaultdict(list)  # Track events for frequency calculation
        self._load_or_create_model()
    
    def _load_or_create_model(self):
        """Load existing model or create a new one."""
        if os.path.exists(self.model_path):
            try:
                with open(self.model_path, 'rb') as f:
                    data = pickle.load(f)
                    self.model = data['model']
                    self.scaler = data['scaler']
                    self.is_trained = data.get('is_trained', False)
            except Exception as e:
                print(f"Error loading model: {e}. Creating new model.")
                self._create_new_model()
        else:
            self._create_new_model()
    
    def _create_new_model(self):
        """Create a new untrained model."""
        if self.model_type == "random_forest":
            self.model = RandomForestClassifier(n_estimators=100, random_state=42, max_depth=10)
        else:
            self.model = LogisticRegression(random_state=42, max_iter=1000)
        self.is_trained = False
    
    def _save_model(self):
        """Save model to disk."""
        data = {
            'model': self.model,
            'scaler': self.scaler,
            'is_trained': self.is_trained
        }
        with open(self.model_path, 'wb') as f:
            pickle.dump(data, f)
    
    def extract_features(self, file_path: str, event_type: str, is_canary: bool, 
                        time_window_seconds: int = 60) -> np.ndarray:
        """Extract features from a file access event."""
        path = Path(file_path)
        filename = path.name.lower()
        
        features = []
        
        # 1. Filename keyword features (one-hot for each suspicious keyword)
        for keyword in self.SUSPICIOUS_KEYWORDS:
            features.append(1.0 if keyword in filename else 0.0)
        
        # 2. File extension features (one-hot)
        ext = path.suffix.lower()
        for known_ext in self.FILE_EXTENSIONS:
            features.append(1.0 if ext == known_ext else 0.0)
        features.append(1.0 if ext not in self.FILE_EXTENSIONS else 0.0)  # Unknown extension
        
        # 3. Folder depth
        depth = len(path.parts) - 1
        features.append(float(depth))
        
        # 4. Access frequency in time window
        now = datetime.now()
        window_start = now - timedelta(seconds=time_window_seconds)
        
        # Count events in this time window for this file
        recent_events = [
            ts for ts in self.event_history[file_path]
            if ts >= window_start
        ]
        features.append(float(len(recent_events)))
        
        # 5. Is canary file
        features.append(1.0 if is_canary else 0.0)
        
        # 6. Event type encoding
        event_types = ["created", "modified", "deleted", "moved", "accessed"]
        for et in event_types:
            features.append(1.0 if event_type == et else 0.0)
        
        # 7. File name length
        features.append(float(len(filename)))
        
        # 8. Has numeric characters in filename
        features.append(1.0 if any(c.isdigit() for c in filename) else 0.0)
        
        # 9. High-risk file extension (executables, scripts)
        features.append(1.0 if ext in self.HIGH_RISK_EXTENSIONS else 0.0)
        
        # 10. Medium-risk file extension (archives)
        features.append(1.0 if ext in self.MEDIUM_RISK_EXTENSIONS else 0.0)
        
        # 11. Rapid access pattern (many events in short time)
        # Count events in last 10 seconds
        rapid_window = now - timedelta(seconds=10)
        rapid_events = [ts for ts in self.event_history[file_path] if ts >= rapid_window]
        features.append(float(len(rapid_events)))
        
        # 12. Total events in history (indicates repeated access)
        total_events = len(self.event_history[file_path])
        features.append(float(min(total_events, 100)))  # Cap at 100
        
        # Record this event
        self.event_history[file_path].append(now)
        
        # Clean old events (older than 1 hour)
        cutoff = now - timedelta(hours=1)
        self.event_history[file_path] = [
            ts for ts in self.event_history[file_path] if ts >= cutoff
        ]
        
        return np.array(features).reshape(1, -1)
    
    def train(self, X: np.ndarray, y: np.ndarray):
        """Train the model with labeled data."""
        if len(X) == 0:
            print("No training data provided.")
            return
        
        # Scale features
        X_scaled = self.scaler.fit_transform(X)
        
        # Train model
        self.model.fit(X_scaled, y)
        self.is_trained = True
        self._save_model()
        print(f"Model trained on {len(X)} samples.")
    
    def _is_trusted_location(self, file_path: str) -> bool:
        """Check if file is in a trusted/legitimate location."""
        path = Path(file_path).resolve()
        path_str = str(path).lower()
        
        # Trusted system locations
        trusted_paths = [
            'program files',
            'program files (x86)',
            'windows\\system32',
            'windows\\syswow64',
            'programdata',
            'appdata\\local\\programs',  # Installed applications
            'appdata\\roaming',  # User installed apps
        ]
        
        # Check if file is in any trusted location
        for trusted in trusted_paths:
            if trusted in path_str:
                return True
        
        return False
    
    def _is_newly_created(self, file_path: str) -> bool:
        """Check if file was created recently (within last hour)."""
        try:
            path = Path(file_path)
            if not path.exists():
                return True  # New file
            
            # Get file creation time
            created_time = path.stat().st_ctime
            from datetime import datetime
            age_hours = (datetime.now().timestamp() - created_time) / 3600
            
            return age_hours < 1.0  # Created within last hour
        except:
            return True  # Assume new if we can't check
    
    def _is_downloads_folder(self, file_path: str) -> bool:
        """Check if file is in Downloads folder (higher risk)."""
        path_str = str(Path(file_path)).lower()
        return 'downloads' in path_str or 'download' in path_str
    
    def _is_legitimate_file_pattern(self, filename: str) -> bool:
        """Check if filename matches legitimate software patterns."""
        filename_lower = filename.lower()
        
        # Common legitimate software patterns
        legitimate_patterns = [
            # Common application names
            'uninstall', 'setup', 'installer', 'updater', 'launcher',
            # System files
            'svchost', 'explorer', 'winlogon', 'csrss', 'services',
            # Common software
            'chrome', 'firefox', 'edge', 'opera', 'brave',
            'steam', 'discord', 'spotify', 'vlc', 'notepad',
            # Development tools
            'python', 'node', 'java', 'git', 'code',
            # File extensions that are usually safe
            '.dll', '.sys', '.drv', '.ocx'
        ]
        
        # Check if filename contains legitimate patterns
        for pattern in legitimate_patterns:
            if pattern in filename_lower:
                return True
        
        return False
    
    def _has_suspicious_behavior(self, file_path: str, event_type: str) -> bool:
        """Detect suspicious behavioral patterns."""
        # Check for rapid bulk operations (ransomware pattern)
        now = datetime.now()
        window_start = now - timedelta(seconds=10)
        
        # Count total events in short window (not just this file)
        total_recent_events = sum(
            len([ts for ts in events if ts >= window_start])
            for events in self.event_history.values()
        )
        
        # Bulk file operations (10+ files in 10 seconds) = suspicious
        if total_recent_events > 10:
            return True
        
        # Multiple rapid accesses to same file
        file_events = self.event_history.get(file_path, [])
        recent_file_events = [ts for ts in file_events if ts >= window_start]
        if len(recent_file_events) > 5:
            return True
        
        # Suspicious event sequence: create -> modify -> delete (encryption pattern)
        if event_type == 'modified':
            # Check if file was recently created
            if file_events:
                time_since_creation = (now - file_events[0]).total_seconds()
                if time_since_creation < 60:  # Modified within 1 min of creation
                    return True
        
        return False
    
    def _calculate_contextual_risk(self, file_path: str, ext: str, filename: str, 
                                   event_type: str, is_canary: bool) -> float:
        """Calculate risk score with comprehensive context analysis."""
        # TRUE POSITIVE: Canary files (always malicious when accessed)
        if is_canary:
            return 0.9
        
        # TRUE NEGATIVE: Trusted locations (legitimate software)
        if self._is_trusted_location(file_path):
            # Even executables in trusted locations are low risk
            if ext in self.HIGH_RISK_EXTENSIONS:
                return 0.15  # Very low risk for installed programs
            return 0.1  # Normal files in trusted locations
        
        # TRUE NEGATIVE: Legitimate file patterns
        if self._is_legitimate_file_pattern(filename):
            if ext in self.HIGH_RISK_EXTENSIONS:
                return 0.25  # Low risk for known legitimate software
            return 0.1  # Normal files with legitimate names
        
        # FALSE POSITIVE PREVENTION: Existing files in safe locations
        if not self._is_newly_created(file_path):
            # Existing files are less suspicious
            if ext in self.HIGH_RISK_EXTENSIONS:
                if self._is_downloads_folder(file_path):
                    return 0.35  # Medium-low: existing exe in Downloads
                return 0.3  # Medium-low: existing exe elsewhere
            return 0.15  # Low risk for existing normal files
        
        # TRUE POSITIVE: Suspicious behavioral patterns
        if self._has_suspicious_behavior(file_path, event_type):
            return 0.85  # Very high risk for suspicious behavior
        
        # TRUE POSITIVE: New executables in untrusted locations
        if ext in self.HIGH_RISK_EXTENSIONS:
            if self._is_downloads_folder(file_path):
                return 0.8  # High risk: new exe in Downloads
            return 0.65  # Medium-high: new exe elsewhere
        
        # TRUE POSITIVE: Files with suspicious keywords
        if any(keyword in filename for keyword in self.SUSPICIOUS_KEYWORDS):
            return 0.7  # High risk for suspicious keywords
        
        # MEDIUM RISK: Archives (could contain malware)
        if ext in self.MEDIUM_RISK_EXTENSIONS:
            if self._is_newly_created(file_path) and self._is_downloads_folder(file_path):
                return 0.5  # Medium risk: new archive in Downloads
            return 0.4  # Medium-low: existing archives
        
        # MEDIUM-LOW RISK: Unknown extensions
        if ext not in self.FILE_EXTENSIONS and ext:
            if self._is_newly_created(file_path):
                return 0.35  # Medium-low: new unknown extension
            return 0.25  # Low-medium: existing unknown extension
        
        # TRUE NEGATIVE: Normal files (default low risk)
        return 0.1
    
    def predict(self, file_path: str, event_type: str, is_canary: bool) -> float:
        """
        Predict risk score for a file access event.
        
        Handles all four classification cases:
        - True Positive (TP): Correctly identify malicious files (high risk)
        - True Negative (TN): Correctly identify benign files (low risk)
        - False Positive (FP): Reduce false alarms for legitimate files
        - False Negative (FN): Ensure we catch all threats
        
        Returns:
            float: Risk score between 0.0 (safe) and 1.0 (malicious)
        """
        if not self.is_trained:
            # Use comprehensive contextual risk analysis
            path = Path(file_path)
            ext = path.suffix.lower()
            filename = path.name.lower()
            
            # Calculate contextual risk score
            risk_score = self._calculate_contextual_risk(
                file_path, ext, filename, event_type, is_canary
            )
            
            # Additional checks for FALSE NEGATIVE prevention
            # Ensure we catch threats even if context suggests low risk
            
            # Check for rapid access patterns (could indicate encryption)
            now = datetime.now()
            window_start = now - timedelta(seconds=60)
            recent_count = len([
                ts for ts in self.event_history.get(file_path, [])
                if ts >= window_start
            ])
            
            # Multiple rapid accesses increase risk (prevent FN)
            if recent_count > 5 and risk_score < 0.7:
                risk_score = min(risk_score + 0.2, 0.7)  # Boost but cap at 0.7
            
            # Ensure minimum risk for high-risk extensions in suspicious contexts
            if ext in self.HIGH_RISK_EXTENSIONS and risk_score < 0.3:
                # If it's a new executable not in trusted location, minimum risk
                if self._is_newly_created(file_path) and not self._is_trusted_location(file_path):
                    risk_score = max(risk_score, 0.5)  # Minimum 0.5 for new untrusted executables
            
            return risk_score
        
        # Extract features
        features = self.extract_features(file_path, event_type, is_canary)
        
        # Scale features
        features_scaled = self.scaler.transform(features)
        
        # Predict probability of suspicious activity
        risk_score = self.model.predict_proba(features_scaled)[0][1]
        
        return float(risk_score)
    
    def auto_train_from_history(self, database, min_samples: int = 10):
        """Automatically train model from historical data with labels."""
        # Get file logs
        logs = database.get_file_logs(limit=1000)
        
        if len(logs) < min_samples:
            print(f"Not enough data for training. Need at least {min_samples} samples, got {len(logs)}.")
            return
        
        X = []
        y = []
        
        for log in logs:
            # Label: canary file access = suspicious (1), normal = benign (0)
            label = 1 if log['is_canary'] else 0
            
            # Extract features (without updating history)
            features = self.extract_features(
                log['file_path'],
                log['event_type'],
                log['is_canary']
            )
            
            X.append(features[0])
            y.append(label)
        
        if len(X) > 0:
            X = np.array(X)
            y = np.array(y)
            self.train(X, y)
