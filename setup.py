#!/usr/bin/env python3
"""
Setup script for SaaS Agency Automated Outreach System
"""

import os
import sys
import subprocess
from pathlib import Path

def run_command(command, description):
    """Run a command and handle errors"""
    print(f"🔧 {description}...")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✅ {description} completed")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} failed: {e}")
        return False

def install_dependencies():
    """Install Python dependencies"""
    print("📦 Installing Python dependencies...")
    
    # Upgrade pip
    run_command("python3 -m pip install --upgrade pip", "Upgrading pip")
    
    # Install requirements
    if Path("requirements.txt").exists():
        run_command("python3 -m pip install -r requirements.txt", "Installing requirements")
    else:
        print("❌ requirements.txt not found")
        return False
    
    return True

def setup_asterisk():
    """Setup Asterisk VoIP system"""
    print("📞 Setting up Asterisk VoIP system...")
    
    # Check if running as root for Asterisk installation
    if os.geteuid() != 0:
        print("⚠️  Note: Asterisk installation requires sudo privileges")
        print("   You may be prompted for your password")
    
    # Install Asterisk
    if not run_command("sudo apt update", "Updating package list"):
        return False
    
    if not run_command("sudo apt install -y asterisk", "Installing Asterisk"):
        return False
    
    # Start and enable Asterisk
    run_command("sudo systemctl start asterisk", "Starting Asterisk")
    run_command("sudo systemctl enable asterisk", "Enabling Asterisk")
    
    # Create asterisk user if needed
    run_command("sudo asterisk -rx 'sip set debug off'", "Configuring Asterisk")
    
    return True

def create_directories():
    """Create necessary directories"""
    print("📁 Creating directories...")
    
    directories = [
        "contacts/verified",
        "contacts/called", 
        "contacts/responses",
        "audio_cache",
        "logs",
        "config"
    ]
    
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)
        print(f"✅ Created {directory}")
    
    return True

def setup_environment():
    """Setup environment configuration"""
    print("⚙️  Setting up environment configuration...")
    
    env_file = Path(".env")
    env_example = Path("config/.env.example")
    
    if not env_file.exists() and env_example.exists():
        # Copy example to .env
        with open(env_example, 'r') as f:
            env_content = f.read()
        
        with open(env_file, 'w') as f:
            f.write(env_content)
        
        print(f"✅ Created .env file from example")
        print("⚠️  Please edit .env file with your actual API keys and settings")
    elif env_file.exists():
        print("✅ .env file already exists")
    else:
        print("❌ No .env.example file found")
        return False
    
    return True

def create_sample_contacts():
    """Create sample contact files"""
    print("👥 Creating sample contact files...")
    
    sample_contacts = [
        {
            "name": "John Smith",
            "company": "TechStart Inc",
            "phone": "+1234567890",
            "email": "john@techstart.com",
            "industry": "SaaS",
            "revenue": "$2M+",
            "notes": "Recently funded Series A",
            "language": "english"
        },
        {
            "name": "Sarah Johnson",
            "company": "Digital Solutions",
            "phone": "+1234567891",
            "email": "sarah@digitalsolutions.com",
            "industry": "E-commerce",
            "revenue": "$5M+",
            "notes": "Looking for website redesign",
            "language": "english"
        }
    ]
    
    import json
    contacts_file = Path("contacts/verified/sample_contacts.json")
    
    with open(contacts_file, 'w') as f:
        json.dump(sample_contacts, f, indent=2)
    
    print(f"✅ Created sample contacts: {contacts_file}")
    return True

def setup_permissions():
    """Setup file permissions"""
    print("🔒 Setting up permissions...")
    
    # Make scripts executable
    scripts = ["main.py", "setup.py"]
    for script in scripts:
        if Path(script).exists():
            run_command(f"chmod +x {script}", f"Making {script} executable")
    
    # Set audio cache permissions
    run_command("chmod -R 755 audio_cache", "Setting audio cache permissions")
    
    return True

def main():
    """Main setup function"""
    print("🚀 SaaS Agency Outreach System Setup")
    print("=" * 50)
    
    # Check Python version
    if sys.version_info < (3, 8):
        print("❌ Python 3.8 or higher is required")
        sys.exit(1)
    
    print(f"✅ Python version: {sys.version}")
    
    # Run setup steps
    steps = [
        ("Creating directories", create_directories),
        ("Installing dependencies", install_dependencies),
        ("Setting up environment", setup_environment),
        ("Creating sample contacts", create_sample_contacts),
        ("Setting up permissions", setup_permissions),
        ("Setting up Asterisk", setup_asterisk)
    ]
    
    failed_steps = []
    
    for step_name, step_func in steps:
        print(f"\n🔧 {step_name}...")
        if not step_func():
            failed_steps.append(step_name)
    
    # Summary
    print("\n" + "=" * 50)
    if failed_steps:
        print(f"❌ Setup completed with {len(failed_steps)} failed steps:")
        for step in failed_steps:
            print(f"   - {step}")
        print("\nPlease resolve the failed steps manually")
    else:
        print("🎉 Setup completed successfully!")
        print("\nNext steps:")
        print("1. Edit .env file with your API keys")
        print("2. Add your contacts to contacts/verified/")
        print("3. Run: python3 main.py test")
        print("4. Run: python3 main.py start")
    
    print("\nFor help, run: python3 main.py --help")

if __name__ == "__main__":
    main()
