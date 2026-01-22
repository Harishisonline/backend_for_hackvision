"""
File system monitoring module using watchdog.
Monitors selected folders for file system events.
"""
import os
from pathlib import Path
from typing import Set, Optional
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler, FileSystemEvent
import threading


class FileMonitorHandler(FileSystemEventHandler):
    """Handler for file system events."""
    
    def __init__(self, callback, canary_generator, ml_model, database, risk_threshold: float = 0.7):
        """Initialize event handler."""
        self.callback = callback
        self.canary_generator = canary_generator
        self.ml_model = ml_model
        self.database = database
        self.risk_threshold = risk_threshold
    
    def on_any_event(self, event: FileSystemEvent):
        """Handle any file system event."""
        if event.is_directory:
            return
        
        # Map watchdog event types to our event types
        event_type_map = {
            'created': 'created',
            'modified': 'modified',
            'deleted': 'deleted',
            'moved': 'moved'
        }
        
        event_type = event_type_map.get(event.event_type, 'accessed')
        file_path = event.src_path
        
        # Check if file is a canary file
        is_canary = self.canary_generator.is_canary_file(file_path)
        
        # Get risk score from ML model
        risk_score = self.ml_model.predict(file_path, event_type, is_canary)
        
        # Log the event
        self.database.log_file_event(file_path, event_type, is_canary, risk_score)
        
        # If risk score exceeds threshold, create alert
        if risk_score >= self.risk_threshold:
            folder_path = str(Path(file_path).parent)
            file_name = Path(file_path).name
            self.database.add_alert(
                file_name=file_name,
                folder_path=folder_path,
                risk_score=risk_score,
                event_type=event_type,
                is_canary=is_canary
            )
            
            # Call callback if provided
            if self.callback:
                self.callback({
                    'file_name': file_name,
                    'folder_path': folder_path,
                    'risk_score': risk_score,
                    'event_type': event_type,
                    'is_canary': is_canary
                })


class FileMonitor:
    """File system monitor that watches selected folders."""
    
    def __init__(self, ml_model, database, risk_threshold: float = 0.7):
        """Initialize file monitor."""
        self.observer = Observer()
        self.monitored_folders: Set[str] = set()
        self.handlers = {}
        self.canary_generators = {}  # Per-folder canary generators
        self.ml_model = ml_model
        self.database = database
        self.risk_threshold = risk_threshold
        self.alert_callback = None
        self._lock = threading.Lock()
    
    def set_alert_callback(self, callback):
        """Set callback function for alerts."""
        self.alert_callback = callback
    
    def add_folder(self, folder_path: str, canary_generator=None) -> bool:
        """Add a folder to monitoring."""
        folder_path = os.path.abspath(folder_path)
        
        if not os.path.isdir(folder_path):
            return False
        
        with self._lock:
            if folder_path in self.monitored_folders:
                return False  # Already monitoring
            
            # Create canary generator for this folder if not provided
            if canary_generator is None:
                from canary_generator import CanaryGenerator
                canary_generator = CanaryGenerator(folder_path)
            
            self.canary_generators[folder_path] = canary_generator
            
            # Create event handler
            handler = FileMonitorHandler(
                self.alert_callback,
                canary_generator,
                self.ml_model,
                self.database,
                self.risk_threshold
            )
            
            # Schedule observer
            self.observer.schedule(handler, folder_path, recursive=True)
            self.handlers[folder_path] = handler
            self.monitored_folders.add(folder_path)
            
            # Start observer if not already running
            if not self.observer.is_alive():
                self.observer.start()
            
            return True
    
    def remove_folder(self, folder_path: str) -> bool:
        """Remove a folder from monitoring."""
        folder_path = os.path.abspath(folder_path)
        
        with self._lock:
            if folder_path not in self.monitored_folders:
                return False
            
            # Unschedule observer
            if folder_path in self.handlers:
                self.observer.unschedule(self.handlers[folder_path])
                del self.handlers[folder_path]
            
            # Remove canary generator
            if folder_path in self.canary_generators:
                del self.canary_generators[folder_path]
            
            self.monitored_folders.remove(folder_path)
            return True
    
    def get_monitored_folders(self) -> list:
        """Get list of currently monitored folders."""
        with self._lock:
            return list(self.monitored_folders)
    
    def start(self):
        """Start the file monitor."""
        if not self.observer.is_alive():
            self.observer.start()
    
    def stop(self):
        """Stop the file monitor."""
        if self.observer.is_alive():
            self.observer.stop()
            self.observer.join()
    
    def is_running(self) -> bool:
        """Check if monitor is running."""
        return self.observer.is_alive()
