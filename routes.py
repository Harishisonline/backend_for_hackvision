"""
FastAPI routes for the ransomware canary ML backend.
"""
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional, Dict
from pathlib import Path
import os
from database import Database
from canary_generator import CanaryGenerator
from ml_model import MLModel
from monitor import FileMonitor


# Pydantic models for request/response
class FolderRequest(BaseModel):
    folder_path: str


class CanaryRequest(BaseModel):
    folder_path: str
    count: Optional[int] = 5


class AlertResponse(BaseModel):
    id: int
    file_name: str
    folder_path: str
    risk_score: float
    event_type: str
    timestamp: str
    is_canary: bool


class LogResponse(BaseModel):
    id: int
    file_path: str
    event_type: str
    timestamp: str
    is_canary: bool
    risk_score: Optional[float]


class StatusResponse(BaseModel):
    status: str
    monitored_folders: List[str]
    total_alerts: int
    monitor_running: bool


# Global instances (will be initialized in main.py or startup event)
app = FastAPI(title="Ransomware Canary ML Backend", version="1.0.0")
db: Optional[Database] = None
monitor: Optional[FileMonitor] = None
ml_model: Optional[MLModel] = None


def initialize_components(database: Database, file_monitor: FileMonitor, model: MLModel):
    """Initialize global components."""
    global db, monitor, ml_model
    db = database
    monitor = file_monitor
    ml_model = model


@app.on_event("startup")
async def startup_event():
    """Initialize components on startup if not already initialized."""
    global db, monitor, ml_model
    if db is None or monitor is None or ml_model is None:
        # Initialize components
        from canary_generator import CanaryGenerator
        db = Database("ransomware_canary.db")
        ml_model = MLModel(model_type="random_forest")
        monitor = FileMonitor(
            ml_model=ml_model,
            database=db,
            risk_threshold=0.7
        )
        
        # Restore monitored folders
        monitored_folders = db.get_monitored_folders()
        for folder_path in monitored_folders:
            try:
                gen = CanaryGenerator(folder_path)
                monitor.add_folder(folder_path, canary_generator=gen)
            except Exception as e:
                print(f"Failed to restore monitoring for {folder_path}: {e}")
        
        monitor.start()
        print("Components initialized on startup")


@app.get("/")
async def root():
    """Root endpoint."""
    return {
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


@app.get("/health")
async def health():
    """Health check endpoint."""
    return {"status": "healthy"}


@app.post("/folders/add")
async def add_monitored_folder(request: FolderRequest):
    """Add a folder to monitoring."""
    if not db or not monitor:
        raise HTTPException(status_code=500, detail="System not initialized")
    
    folder_path = os.path.abspath(request.folder_path)
    
    if not os.path.isdir(folder_path):
        raise HTTPException(status_code=400, detail=f"Folder does not exist: {folder_path}")
    
    # Add to database
    if not db.add_monitored_folder(folder_path):
        raise HTTPException(status_code=400, detail="Folder is already being monitored")
    
    # Create canary generator for this folder
    canary_gen = CanaryGenerator(folder_path)
    
    # Add to monitor
    if not monitor.add_folder(folder_path, canary_generator=canary_gen):
        # Rollback database
        db.remove_monitored_folder(folder_path)
        raise HTTPException(status_code=500, detail="Failed to start monitoring folder")
    
    return {
        "message": f"Started monitoring folder: {folder_path}",
        "folder_path": folder_path
    }


@app.post("/folders/remove")
async def remove_monitored_folder(request: FolderRequest):
    """Remove a folder from monitoring."""
    if not db or not monitor:
        raise HTTPException(status_code=500, detail="System not initialized")
    
    folder_path = os.path.abspath(request.folder_path)
    
    # Remove from monitor
    if not monitor.remove_folder(folder_path):
        raise HTTPException(status_code=404, detail="Folder is not being monitored")
    
    # Remove from database
    db.remove_monitored_folder(folder_path)
    
    return {
        "message": f"Stopped monitoring folder: {folder_path}",
        "folder_path": folder_path
    }


@app.get("/folders")
async def list_monitored_folders():
    """List all monitored folders."""
    if not db:
        raise HTTPException(status_code=500, detail="System not initialized")
    
    folders = db.get_monitored_folders()
    return {
        "monitored_folders": folders,
        "count": len(folders)
    }


@app.post("/canary/generate")
async def generate_canary_files(request: CanaryRequest):
    """Generate canary files in a folder."""
    if not db:
        raise HTTPException(status_code=500, detail="System not initialized")
    
    folder_path = os.path.abspath(request.folder_path)
    
    if not os.path.isdir(folder_path):
        raise HTTPException(status_code=400, detail=f"Folder does not exist: {folder_path}")
    
    # Check if folder is monitored
    monitored_folders = db.get_monitored_folders()
    if folder_path not in monitored_folders:
        raise HTTPException(
            status_code=400,
            detail="Folder must be monitored before generating canary files"
        )
    
    # Generate canary files
    generator = CanaryGenerator(folder_path)
    generated = generator.generate_multiple(request.count)
    
    return {
        "message": f"Generated {len(generated)} canary files",
        "folder_path": folder_path,
        "files": generated
    }


@app.get("/alerts")
async def get_alerts(limit: int = 100):
    """Get recent alerts."""
    if not db:
        raise HTTPException(status_code=500, detail="System not initialized")
    
    alerts = db.get_alerts(limit=limit)
    return {
        "alerts": alerts,
        "count": len(alerts)
    }


@app.get("/logs")
async def get_logs(limit: int = 100):
    """Get recent file access logs."""
    if not db:
        raise HTTPException(status_code=500, detail="System not initialized")
    
    logs = db.get_file_logs(limit=limit)
    return {
        "logs": logs,
        "count": len(logs)
    }


@app.get("/status")
async def get_status():
    """Get system status."""
    if not db or not monitor:
        raise HTTPException(status_code=500, detail="System not initialized")
    
    folders = db.get_monitored_folders()
    alerts = db.get_alerts(limit=1)
    total_alerts = len(db.get_alerts(limit=10000))  # Get count
    
    return StatusResponse(
        status="running",
        monitored_folders=folders,
        total_alerts=total_alerts,
        monitor_running=monitor.is_running()
    )


@app.post("/ml/train")
async def train_model():
    """Manually trigger ML model training from history."""
    if not db or not ml_model:
        raise HTTPException(status_code=500, detail="System not initialized")
    
    try:
        ml_model.auto_train_from_history(db)
        return {"message": "Model training completed"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Training failed: {str(e)}")


@app.get("/validation/metrics")
async def get_validation_metrics():
    """Get validation and accuracy metrics."""
    if not db:
        raise HTTPException(status_code=500, detail="System not initialized")
    
    try:
        from validation_metrics import ValidationMetrics
        metrics = ValidationMetrics(db)
        report = metrics.generate_validation_report()
        return report
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate metrics: {str(e)}")


@app.get("/validation/canary-detection")
async def get_canary_detection_rate():
    """Get canary file detection rate (should be 100%)."""
    if not db:
        raise HTTPException(status_code=500, detail="System not initialized")
    
    try:
        from validation_metrics import ValidationMetrics
        metrics = ValidationMetrics(db)
        return metrics.get_canary_detection_rate()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get canary detection rate: {str(e)}")
