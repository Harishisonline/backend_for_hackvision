"""
Quick script to set up monitoring for a specific folder.
Usage: python setup_folder.py "C:\\path\\to\\folder"
"""
import sys
import requests
import os

BASE_URL = "http://localhost:8000"


def setup_folder(folder_path: str, generate_canary: bool = True, canary_count: int = 5):
    """Set up monitoring for a specific folder."""
    print("="*60)
    print("Setting up folder monitoring")
    print("="*60)
    
    # Check if server is running
    try:
        response = requests.get(f"{BASE_URL}/health")
        if response.status_code != 200:
            print("[ERROR] Server is not responding correctly")
            return False
    except Exception as e:
        print(f"[ERROR] Cannot connect to server: {e}")
        print("   Please make sure the backend is running:")
        print("   python main.py")
        return False
    
    print("[SUCCESS] Server is running\n")
    
    # Normalize folder path
    folder_path = os.path.abspath(folder_path)
    
    # Check if folder exists
    if not os.path.isdir(folder_path):
        print(f"[ERROR] Folder does not exist: {folder_path}")
        return False
    
    print(f"[INFO] Setting up monitoring for: {folder_path}\n")
    
    # Step 1: Add folder to monitoring
    try:
        response = requests.post(
            f"{BASE_URL}/folders/add",
            json={"folder_path": folder_path}
        )
        
        if response.status_code == 200:
            print("[SUCCESS] Folder added to monitoring")
        elif response.status_code == 400:
            data = response.json()
            if "already being monitored" in data.get("detail", ""):
                print("[INFO] Folder is already being monitored")
            else:
                print(f"[ERROR] {data.get('detail', 'Failed to add folder')}")
                return False
        else:
            print(f"[ERROR] Failed to add folder: {response.status_code}")
            print(f"   Response: {response.json()}")
            return False
    except Exception as e:
        print(f"[ERROR] Failed to add folder: {e}")
        return False
    
    # Step 2: Generate canary files (optional)
    if generate_canary:
        print("\n[INFO] Generating canary files...")
        try:
            response = requests.post(
                f"{BASE_URL}/canary/generate",
                json={"folder_path": folder_path, "count": canary_count}
            )
            
            if response.status_code == 200:
                data = response.json()
                print(f"[SUCCESS] Generated {len(data['files'])} canary files:")
                for file in data['files']:
                    print(f"   - {os.path.basename(file)}")
            else:
                print(f"[WARNING] Could not generate canary files: {response.json()}")
        except Exception as e:
            print(f"[WARNING] Could not generate canary files: {e}")
    
    # Step 3: Show status
    print("\n[INFO] Current system status:")
    try:
        response = requests.get(f"{BASE_URL}/status")
        if response.status_code == 200:
            data = response.json()
            print(f"   Monitored folders: {len(data['monitored_folders'])}")
            print(f"   Monitor running: {data['monitor_running']}")
            print(f"   Total alerts: {data['total_alerts']}")
    except:
        pass
    
    print("\n" + "="*60)
    print("[SUCCESS] Setup complete!")
    print("="*60)
    print("\nThe folder is now being monitored for suspicious activity.")
    print("Any access to canary files will trigger alerts.")
    print(f"\nView alerts: curl {BASE_URL}/alerts")
    print(f"View logs: curl {BASE_URL}/logs")
    print(f"API docs: {BASE_URL}/docs")
    
    return True


def main():
    """Main function."""
    if len(sys.argv) < 2:
        print("Usage: python setup_folder.py <folder_path> [canary_count]")
        print("\nExample:")
        print('  python setup_folder.py "C:\\Users\\ASUS\\Documents"')
        print('  python setup_folder.py "C:\\Users\\ASUS\\Documents" 10')
        print("\nOr specify folder interactively:")
        folder_path = input("Enter folder path to monitor: ").strip().strip('"')
        if not folder_path:
            print("[ERROR] No folder path provided")
            return
    else:
        folder_path = sys.argv[1].strip().strip('"')
    
    canary_count = 5
    if len(sys.argv) >= 3:
        try:
            canary_count = int(sys.argv[2])
        except:
            print(f"[WARNING] Invalid canary count, using default: 5")
    
    setup_folder(folder_path, generate_canary=True, canary_count=canary_count)


if __name__ == "__main__":
    main()
