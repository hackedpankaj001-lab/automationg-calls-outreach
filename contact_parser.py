import json
import os
from typing import List, Dict, Optional
from pathlib import Path

class ContactParser:
    def __init__(self, contacts_dir: str = "contacts"):
        self.contacts_dir = Path(contacts_dir)
        self.verified_dir = self.contacts_dir / "verified"
        self.called_dir = self.contacts_dir / "called"
        self.responses_dir = self.contacts_dir / "responses"
        
        # Ensure directories exist
        self.verified_dir.mkdir(parents=True, exist_ok=True)
        self.called_dir.mkdir(parents=True, exist_ok=True)
        self.responses_dir.mkdir(parents=True, exist_ok=True)
    
    def load_verified_contacts(self) -> List[Dict]:
        """Load all contacts from verified directory"""
        contacts = []
        
        if not self.verified_dir.exists():
            print(f"Verified contacts directory not found: {self.verified_dir}")
            return contacts
        
        for file_path in self.verified_dir.glob("*.json"):
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    file_contacts = json.load(f)
                    
                    # Handle both single contact and list of contacts
                    if isinstance(file_contacts, dict):
                        contacts.append(file_contacts)
                    elif isinstance(file_contacts, list):
                        contacts.extend(file_contacts)
                        
                print(f"Loaded {len(file_contacts) if isinstance(file_contacts, list) else 1} contacts from {file_path}")
                
            except json.JSONDecodeError as e:
                print(f"Error parsing {file_path}: {e}")
            except Exception as e:
                print(f"Error loading {file_path}: {e}")
        
        return contacts
    
    def validate_contact(self, contact: Dict) -> bool:
        """Validate contact has required fields"""
        required_fields = ['name', 'phone', 'company']
        
        for field in required_fields:
            if field not in contact or not contact[field]:
                return False
        
        # Validate phone number format
        phone = contact['phone']
        if not isinstance(phone, str) or len(phone) < 10:
            return False
            
        return True
    
    def get_valid_contacts(self) -> List[Dict]:
        """Get all validated contacts"""
        all_contacts = self.load_verified_contacts()
        valid_contacts = []
        
        for contact in all_contacts:
            if self.validate_contact(contact):
                valid_contacts.append(contact)
            else:
                print(f"Invalid contact: {contact.get('name', 'Unknown')}")
        
        print(f"Found {len(valid_contacts)} valid contacts out of {len(all_contacts)} total")
        return valid_contacts
    
    def move_to_called(self, contact: Dict, call_result: Dict):
        """Move contact to called directory with results"""
        called_file = self.called_dir / f"{contact['name'].replace(' ', '_')}_called.json"
        
        contact_with_result = {
            **contact,
            'call_result': call_result,
            'processed_date': str(Path().cwd())
        }
        
        with open(called_file, 'w', encoding='utf-8') as f:
            json.dump(contact_with_result, f, indent=2, ensure_ascii=False)
    
    def log_response(self, contact: Dict, response_data: Dict):
        """Log call response data"""
        response_file = self.responses_dir / "call_logs.json"
        
        # Load existing logs
        logs = []
        if response_file.exists():
            try:
                with open(response_file, 'r', encoding='utf-8') as f:
                    logs = json.load(f)
            except:
                logs = []
        
        # Add new response
        log_entry = {
            'timestamp': str(Path().cwd()),
            'contact': contact,
            'response': response_data
        }
        logs.append(log_entry)
        
        # Save updated logs
        with open(response_file, 'w', encoding='utf-8') as f:
            json.dump(logs, f, indent=2, ensure_ascii=False)

# Example usage
if __name__ == "__main__":
    parser = ContactParser()
    contacts = parser.get_valid_contacts()
    print(f"Loaded {len(contacts)} valid contacts")
    
    if contacts:
        print("Sample contact:", contacts[0])
