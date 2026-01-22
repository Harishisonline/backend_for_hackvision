"""
Main entry point for the Ransomware Canary ML Backend.
"""
import uvicorn
from database import Database
from canary_generator import CanaryGenerator
from ml_model import MLModel
from monitor import FileMonitor
from routes import app, initialize_components
import atexit


# Global instances
db = None
monitor = None
ml_model = None
canary_generators = {}


def cleanup():
    """Cleanup on exit."""
    global monitor, db
    if monitor:
        monitor.stop()
    if db:
        db.close()


def main():
    """Initialize and start the FastAPI server."""
    global db, monitor, ml_model, canary_generators
    
    # Initialize database
    db = Database("ransomware_canary.db")
    print("✓ Database initialized")
    
    # Initialize ML model
    ml_model = MLModel(model_type="random_forest")
    print("✓ ML model initialized")
    
    # Initialize file monitor
    monitor = FileMonitor(
        ml_model=ml_model,
        database=db,
        risk_threshold=0.7
    )
    
    # Restore monitored folders from database
    monitored_folders = db.get_monitored_folders()
    for folder_path in monitored_folders:
        try:
            # Create canary generator for this folder
            gen = CanaryGenerator(folder_path)
            monitor.add_folder(folder_path, canary_generator=gen)
            canary_generators[folder_path] = gen
            print(f"✓ Restored monitoring for: {folder_path}")
        except Exception as e:
            print(f"✗ Failed to restore monitoring for {folder_path}: {e}")
    
    # Start monitor
    monitor.start()
    print("✓ File monitor started")
    
    # Initialize routes with components
    initialize_components(db, monitor, ml_model)
    
    # Register cleanup
    atexit.register(cleanup)
    
    print("\n" + "="*50)
    print("Ransomware Canary ML Backend")
    print("="*50)
    print("Server running on http://localhost:8000")
    print("API docs available at http://localhost:8000/docs")
    print("="*50 + "\n")
    
    # Run server
    uvicorn.run(app, host="0.0.0.0", port=8000, log_level="info")


if __name__ == "__main__":
    main()
