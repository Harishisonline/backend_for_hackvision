"""
Safe ransomware simulation script for testing the system.
This script simulates suspicious file access patterns by touching canary files.
"""
import os
import time
import random
from pathlib import Path
import requests


BASE_URL = "http://localhost:8000"


def check_server():
    """Check if server is running."""
    try:
        response = requests.get(f"{BASE_URL}/health")
        return response.status_code == 200
    except:
        return False


def simulate_attack(folder_path: str, num_operations: int = 10):
    """Simulate ransomware-like behavior by accessing canary files."""
    print(f"\n[ATTACK] Simulating ransomware attack on: {folder_path}")
    print(f"   Performing {num_operations} suspicious operations...\n")
    
    folder = Path(folder_path)
    if not folder.exists():
        print(f"[ERROR] Folder does not exist: {folder_path}")
        return
    
    # Find canary files
    canary_files = []
    suspicious_names = [
        "Passwords.txt", "Payroll_2025.xlsx", "Backup.zip",
        "Admin_Credentials.txt", "Financial_Report_2025.xlsx"
    ]
    
    for file_path in folder.rglob("*"):
        if file_path.is_file():
            filename = file_path.name
            if any(name in filename for name in suspicious_names):
                canary_files.append(file_path)
    
    if not canary_files:
        print("[WARNING] No canary files found. Generating some first...")
        # Try to generate canary files via API
        try:
            response = requests.post(
                f"{BASE_URL}/canary/generate",
                json={"folder_path": folder_path, "count": 5}
            )
            if response.status_code == 200:
                print("[SUCCESS] Generated canary files")
                # Refresh canary files list
                time.sleep(1)
                for file_path in folder.rglob("*"):
                    if file_path.is_file():
                        filename = file_path.name
                        if any(name in filename for name in suspicious_names):
                            canary_files.append(file_path)
        except Exception as e:
            print(f"[ERROR] Failed to generate canary files: {e}")
            return
    
    if not canary_files:
        print("[ERROR] Still no canary files found. Please generate them first.")
        return
    
    # Simulate suspicious operations
    operations = []
    for i in range(num_operations):
        target_file = random.choice(canary_files)
        operation = random.choice(["read", "write", "delete"])
        
        try:
            if operation == "read":
                # Read file
                with open(target_file, 'r', encoding='utf-8', errors='ignore') as f:
                    _ = f.read()
                operations.append(f"[OK] Read: {target_file.name}")
            elif operation == "write":
                # Modify file
                with open(target_file, 'a', encoding='utf-8') as f:
                    f.write("\nModified by attack simulation")
                operations.append(f"[OK] Modified: {target_file.name}")
            elif operation == "delete":
                # Delete file (but restore it)
                content = target_file.read_text(encoding='utf-8', errors='ignore')
                target_file.unlink()
                time.sleep(0.1)
                target_file.write_text(content, encoding='utf-8')
                operations.append(f"[OK] Deleted & restored: {target_file.name}")
        except Exception as e:
            operations.append(f"[FAIL] Failed {operation} on {target_file.name}: {e}")
        
        time.sleep(0.2)  # Small delay between operations
    
    print("\n[INFO] Attack simulation complete!")
    print("\nOperations performed:")
    for op in operations:
        print(f"  {op}")
    
    # Wait a moment for events to be processed
    time.sleep(1)
    
    # Check alerts
    try:
        response = requests.get(f"{BASE_URL}/alerts?limit=10")
        if response.status_code == 200:
            alerts = response.json()["alerts"]
            print(f"\n[ALERTS] Alerts generated: {len(alerts)}")
            for alert in alerts[:5]:  # Show first 5
                print(f"  - {alert['file_name']}: risk={alert['risk_score']:.2f}, type={alert['event_type']}")
    except Exception as e:
        print(f"\n[WARNING] Could not fetch alerts: {e}")


def main():
    """Main function."""
    print("="*60)
    print("Ransomware Attack Simulation Script")
    print("="*60)
    
    # Check if server is running
    if not check_server():
        print("\n[ERROR] Server is not running!")
        print("   Please start the backend first:")
        print("   python main.py")
        return
    
    print("\n[SUCCESS] Server is running")
    
    # Get monitored folders
    try:
        response = requests.get(f"{BASE_URL}/folders")
        if response.status_code == 200:
            folders = response.json()["monitored_folders"]
            if not folders:
                print("\n[WARNING] No folders are being monitored.")
                print("   Please add a folder first using the API:")
                print(f"   curl -X POST {BASE_URL}/folders/add -H 'Content-Type: application/json' -d '{{\"folder_path\": \"C:\\\\Users\\\\YourName\\\\Downloads\"}}'")
                return
            
            print(f"\n[INFO] Monitored folders: {len(folders)}")
            for folder in folders:
                print(f"  - {folder}")
            
            # Simulate attack on first folder
            if folders:
                simulate_attack(folders[0], num_operations=15)
        else:
            print("[ERROR] Failed to get monitored folders")
    except Exception as e:
        print(f"[ERROR] Error: {e}")


if __name__ == "__main__":
    main()
