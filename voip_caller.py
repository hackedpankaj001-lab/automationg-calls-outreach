import os
import subprocess
import time
from typing import Dict, Optional, Callable
from pathlib import Path
import json
from dotenv import load_dotenv

load_dotenv()

class VoIPCaller:
    def __init__(self):
        self.asterisk_host = os.getenv("ASTERISK_HOST", "localhost")
        self.asterisk_port = os.getenv("ASTERISK_PORT", "5038")
        self.asterisk_user = os.getenv("ASTERISK_USER", "admin")
        self.asterisk_secret = os.getenv("ASTERISK_SECRET", "")
        
        # Call configuration
        self.max_call_duration = 60  # seconds
        self.retry_attempts = 3
        self.retry_delay = 30  # seconds
        
        # Ensure asterisk is available
        self.check_asterisk_installation()
    
    def check_asterisk_installation(self):
        """Check if Asterisk is installed and running"""
        try:
            # Check if asterisk command exists
            result = subprocess.run(['which', 'asterisk'], 
                                  capture_output=True, text=True)
            
            if result.returncode != 0:
                print("Asterisk not found. Installing...")
                self.install_asterisk()
            
            # Check if asterisk is running
            result = subprocess.run(['asterisk', '-rx', 'core show version'], 
                                  capture_output=True, text=True)
            
            if result.returncode != 0:
                print("Starting Asterisk...")
                self.start_asterisk()
            else:
                print("Asterisk is running")
                
        except Exception as e:
            print(f"Error checking Asterisk: {e}")
    
    def install_asterisk(self):
        """Install Asterisk on Linux"""
        try:
            print("Installing Asterisk...")
            subprocess.run(['sudo', 'apt', 'update'], check=True)
            subprocess.run(['sudo', 'apt', 'install', '-y', 'asterisk'], check=True)
            print("Asterisk installed successfully")
        except subprocess.CalledProcessError as e:
            print(f"Failed to install Asterisk: {e}")
            raise
    
    def start_asterisk(self):
        """Start Asterisk service"""
        try:
            subprocess.run(['sudo', 'systemctl', 'start', 'asterisk'], check=True)
            subprocess.run(['sudo', 'systemctl', 'enable', 'asterisk'], check=True)
            time.sleep(2)  # Give it time to start
            print("Asterisk started successfully")
        except subprocess.CalledProcessError as e:
            print(f"Failed to start Asterisk: {e}")
            raise
    
    def create_call_file(self, contact: Dict, audio_file: str) -> str:
        """Create Asterisk call file for outbound call"""
        call_dir = Path("/var/spool/asterisk/outgoing")
        call_dir.mkdir(parents=True, exist_ok=True)
        
        # Generate unique call filename
        timestamp = int(time.time())
        call_filename = f"call_{contact['name'].replace(' ', '_')}_{timestamp}.call"
        call_file_path = call_dir / call_filename
        
        # Create call file content
        call_content = f"""Channel: Local/{contact['phone']}@outbound-context
MaxRetries: {self.retry_attempts}
RetryTime: {self.retry_delay}
WaitTime: {self.max_call_duration}
Application: Playback
Data: {audio_file}
Archive: yes
"""
        
        # Write call file
        with open(call_file_path, 'w') as f:
            f.write(call_content)
        
        return str(call_file_path)
    
    def make_call(self, contact: Dict, audio_file: str, 
                  response_callback: Optional[Callable] = None) -> Dict:
        """Make outbound call to contact"""
        call_result = {
            'contact': contact,
            'status': 'initiated',
            'timestamp': time.time(),
            'duration': 0,
            'response': None,
            'error': None
        }
        
        try:
            print(f"Calling {contact['name']} at {contact['phone']}...")
            
            # Create call file
            call_file = self.create_call_file(contact, audio_file)
            print(f"Call file created: {call_file}")
            
            # Monitor call progress
            start_time = time.time()
            
            # Wait for call completion or timeout
            timeout = self.max_call_duration + 30  # Extra time for setup
            while time.time() - start_time < timeout:
                # Check if call file was processed (moved to archive)
                if not Path(call_file).exists():
                    call_result['status'] = 'completed'
                    break
                
                time.sleep(2)
            
            call_result['duration'] = time.time() - start_time
            
            if call_result['status'] == 'initiated':
                call_result['status'] = 'timeout'
                call_result['error'] = 'Call timeout'
            
            # Get call recording if available
            recording_file = self.get_call_recording(contact)
            if recording_file and response_callback:
                call_result['response'] = response_callback(recording_file)
            
            print(f"Call to {contact['name']} completed with status: {call_result['status']}")
            
        except Exception as e:
            call_result['status'] = 'failed'
            call_result['error'] = str(e)
            print(f"Call failed: {e}")
        
        return call_result
    
    def get_call_recording(self, contact: Dict) -> Optional[str]:
        """Get call recording file if available"""
        recordings_dir = Path("/var/spool/asterisk/monitor")
        if not recordings_dir.exists():
            return None
        
        # Look for recent recording for this contact
        timestamp_pattern = str(int(time.time()))[:8]  # YYYYMMDD
        
        for recording_file in recordings_dir.glob(f"*{contact['phone']}*{timestamp_pattern}*"):
            if recording_file.suffix in ['.wav', '.mp3']:
                return str(recording_file)
        
        return None
    
    def setup_dialplan(self):
        """Setup basic Asterisk dialplan for outbound calls"""
        extensions_conf = """
[outbound-context]
exten => _X.,1,NoOp(Outbound call to ${EXTEN})
exten => _X.,n,Dial(SIP/${EXTEN}@your-sip-provider,60)
exten => _X.,n,Hangup()

[default]
exten => s,1,NoOp(Default context)
exten => s,n,Hangup()
"""
        
        try:
            with open('/etc/asterisk/extensions.conf', 'a') as f:
                f.write(extensions_conf)
            
            # Reload dialplan
            subprocess.run(['asterisk', '-rx', 'dialplan reload'], check=True)
            print("Dialplan configured successfully")
            
        except Exception as e:
            print(f"Failed to setup dialplan: {e}")
    
    def test_call(self, test_number: str = "1234567890"):
        """Test call functionality"""
        test_contact = {
            'name': 'Test User',
            'phone': test_number,
            'company': 'Test Corp'
        }
        
        test_audio = "audio_cache/test_audio.wav"
        
        # Create test audio file if not exists
        if not Path(test_audio).exists():
            Path("audio_cache").mkdir(exist_ok=True)
            subprocess.run(['ffmpeg', '-f', 'lavfi', '-i', 'sine=frequency=440:duration=5', 
                          test_audio], capture_output=True)
        
        result = self.make_call(test_contact, test_audio)
        return result

# Test the VoIP caller
if __name__ == "__main__":
    try:
        caller = VoIPCaller()
        
        # Setup dialplan
        caller.setup_dialplan()
        
        # Test call (commented out to avoid actual calls)
        # result = caller.test_call()
        # print("Test call result:", result)
        
        print("VoIP Caller initialized successfully")
        
    except Exception as e:
        print(f"Error: {e}")
        print("Make sure Asterisk is properly configured")
