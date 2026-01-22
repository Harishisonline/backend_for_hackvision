"""
Canary file generator for creating realistic decoy files.
These files are used to detect suspicious access patterns.
"""
import os
import random
from pathlib import Path
from typing import List


class CanaryGenerator:
    """Generates realistic decoy files to detect ransomware activity."""
    
    # Realistic file names that attackers might target
    CANARY_FILES = [
        "Passwords.txt",
        "Payroll_2025.xlsx",
        "Backup.zip",
        "Admin_Credentials.txt",
        "Financial_Report_2025.xlsx",
        "Database_Backup.sql",
        "Private_Keys.txt",
        "Employee_Data.xlsx",
        "Bank_Statements.pdf",
        "Tax_Returns_2024.zip",
        "Confidential_Notes.txt",
        "Client_List.xlsx",
        "Security_Codes.txt",
        "Important_Documents.zip",
        "Master_Password.txt"
    ]
    
    # Realistic content templates
    CONTENT_TEMPLATES = {
        ".txt": [
            "Password: {random_string}\nUsername: admin\nLast changed: 2025-01-15",
            "Backup code: {random_string}\nRecovery key: {random_string}",
            "Admin credentials:\nUser: administrator\nPass: {random_string}",
        ],
        ".xlsx": None,  # Binary file, will create empty
        ".zip": None,  # Binary file, will create empty
        ".sql": [
            "CREATE TABLE users (id INT, username VARCHAR(50), password VARCHAR(255));\nINSERT INTO users VALUES (1, 'admin', '{random_string}');",
        ],
        ".pdf": None,  # Binary file, will create empty
    }
    
    def __init__(self, base_path: str):
        """Initialize canary generator with base path."""
        self.base_path = Path(base_path)
        self.canary_files = set()  # Track generated canary files
    
    def generate_random_string(self, length: int = 16) -> str:
        """Generate a random string for file content."""
        import string
        return ''.join(random.choices(string.ascii_letters + string.digits, k=length))
    
    def generate_canary_file(self, filename: str = None) -> str:
        """Generate a single canary file in the base path."""
        if filename is None:
            filename = random.choice(self.CANARY_FILES)
        
        file_path = self.base_path / filename
        
        # Skip if file already exists
        if file_path.exists():
            return str(file_path)
        
        file_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Get file extension
        ext = file_path.suffix.lower()
        
        # Generate content based on file type
        if ext in [".xlsx", ".zip", ".pdf"]:
            # Create binary file (empty for simplicity)
            file_path.touch()
        else:
            # Create text file with realistic content
            template = random.choice(self.CONTENT_TEMPLATES.get(ext, ["Canary file content: {random_string}"]))
            content = template.format(random_string=self.generate_random_string())
            file_path.write_text(content, encoding='utf-8')
        
        self.canary_files.add(str(file_path))
        return str(file_path)
    
    def generate_multiple(self, count: int = 5) -> List[str]:
        """Generate multiple canary files."""
        generated = []
        available_names = self.CANARY_FILES.copy()
        
        for _ in range(min(count, len(available_names))):
            if available_names:
                filename = random.choice(available_names)
                available_names.remove(filename)
                file_path = self.generate_canary_file(filename)
                generated.append(file_path)
        
        return generated
    
    def is_canary_file(self, file_path: str) -> bool:
        """Check if a file path is a canary file."""
        path = Path(file_path)
        filename = path.name
        
        # Check if filename matches canary patterns
        if filename in self.CANARY_FILES:
            return True
        
        # Check if it's in our tracked set
        if file_path in self.canary_files:
            return True
        
        # Check filename patterns
        suspicious_keywords = ["password", "backup", "admin", "credential", "financial", 
                             "payroll", "private", "confidential", "secret"]
        if any(keyword in filename.lower() for keyword in suspicious_keywords):
            return True
        
        return False
    
    def get_canary_files_in_folder(self, folder_path: str) -> List[str]:
        """Get all canary files in a specific folder."""
        folder = Path(folder_path)
        canary_files = []
        
        if not folder.exists():
            return canary_files
        
        for file_path in folder.rglob("*"):
            if file_path.is_file() and self.is_canary_file(str(file_path)):
                canary_files.append(str(file_path))
        
        return canary_files
