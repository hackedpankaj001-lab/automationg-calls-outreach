#!/usr/bin/env python3
"""
SaaS Agency Automated Outreach System
Main entry point for the automated calling system
"""

import os
import sys
import argparse
import signal
from pathlib import Path

# Add current directory to path for imports
sys.path.insert(0, str(Path(__file__).parent))

from call_scheduler import CallScheduler
from contact_parser import ContactParser
from tts_engine import GroqTTS
from voip_caller import VoIPCaller
from response_analyzer import ResponseAnalyzer
from notification_system import NotificationSystem

class OutreachSystem:
    def __init__(self):
        self.scheduler = None
        self.running = False
        
        # Setup signal handlers for graceful shutdown
        signal.signal(signal.SIGINT, self._signal_handler)
        signal.signal(signal.SIGTERM, self._signal_handler)
    
    def _signal_handler(self, signum, frame):
        """Handle shutdown signals"""
        print(f"\nReceived signal {signum}. Shutting down gracefully...")
        self.stop()
        sys.exit(0)
    
    def check_dependencies(self):
        """Check if all dependencies are properly configured"""
        print("🔍 Checking system dependencies...")
        
        # Check environment variables
        required_vars = ['GROQ_API_KEY']
        missing_vars = []
        
        for var in required_vars:
            if not os.getenv(var):
                missing_vars.append(var)
        
        if missing_vars:
            print(f"❌ Missing environment variables: {', '.join(missing_vars)}")
            print("Please set these in your .env file")
            return False
        
        # Check directories
        required_dirs = ['contacts/verified', 'audio_cache', 'logs']
        for dir_path in required_dirs:
            if not Path(dir_path).exists():
                print(f"❌ Missing directory: {dir_path}")
                return False
        
        # Test TTS engine
        try:
            tts = GroqTTS()
            print("✅ Groq TTS engine initialized")
        except Exception as e:
            print(f"❌ TTS engine error: {e}")
            return False
        
        # Test VoIP caller
        try:
            voip = VoIPCaller()
            print("✅ VoIP caller initialized")
        except Exception as e:
            print(f"❌ VoIP caller error: {e}")
            return False
        
        print("✅ All dependencies checked successfully")
        return True
    
    def initialize_system(self):
        """Initialize all system components"""
        print("🚀 Initializing SaaS Agency Outreach System...")
        
        if not self.check_dependencies():
            print("❌ System initialization failed")
            return False
        
        try:
            # Initialize scheduler
            self.scheduler = CallScheduler()
            print("✅ Call scheduler initialized")
            
            # Test notification system
            notification_system = NotificationSystem()
            print("✅ Notification system initialized")
            
            print("🎉 System initialized successfully!")
            return True
            
        except Exception as e:
            print(f"❌ System initialization error: {e}")
            return False
    
    def start_scheduler(self):
        """Start the automated calling scheduler"""
        if not self.scheduler:
            print("❌ System not initialized")
            return
        
        print("📅 Starting automated calling scheduler...")
        self.scheduler.start_scheduler()
        self.running = True
        
        print("⏰ Scheduler is running. Daily calls scheduled for 09:00")
        print("Press Ctrl+C to stop")
        
        try:
            # Keep the main thread alive
            while self.running:
                import time
                time.sleep(1)
        except KeyboardInterrupt:
            self.stop()
    
    def run_immediate(self):
        """Run calling cycle immediately"""
        if not self.scheduler:
            print("❌ System not initialized")
            return
        
        print("⚡ Running immediate calling cycle...")
        self.scheduler.run_immediate()
    
    def show_statistics(self):
        """Display calling statistics"""
        if not self.scheduler:
            print("❌ System not initialized")
            return
        
        stats = self.scheduler.get_statistics()
        
        print("\n📊 Outreach Statistics")
        print("=" * 40)
        print(f"Total Calls: {stats['total_calls']}")
        print(f"Completed Calls: {stats['completed_calls']}")
        print(f"Success Rate: {stats['success_rate']:.1f}%")
        print(f"Hot Leads: {stats['hot_leads']}")
        print(f"Conversion Rate: {stats['conversion_rate']:.1f}%")
        print(f"Scheduler Running: {'Yes' if stats['is_running'] else 'No'}")
        print("=" * 40)
    
    def test_system(self):
        """Test system components"""
        print("🧪 Testing system components...")
        
        # Test contact parser
        try:
            parser = ContactParser()
            contacts = parser.get_valid_contacts()
            print(f"✅ Contact parser: Found {len(contacts)} valid contacts")
        except Exception as e:
            print(f"❌ Contact parser error: {e}")
        
        # Test TTS engine
        try:
            tts = GroqTTS()
            test_contact = {
                'name': 'Test User',
                'company': 'Test Corp',
                'language': 'english'
            }
            audio_file = tts.get_audio_for_contact(test_contact)
            if audio_file:
                print(f"✅ TTS engine: Audio generated successfully")
            else:
                print("❌ TTS engine: Failed to generate audio")
        except Exception as e:
            print(f"❌ TTS engine error: {e}")
        
        # Test response analyzer
        try:
            analyzer = ResponseAnalyzer()
            test_response = "I'm interested in learning more"
            analysis = analyzer.analyze_response(test_response)
            print(f"✅ Response analyzer: Score {analysis['score']}/10")
        except Exception as e:
            print(f"❌ Response analyzer error: {e}")
        
        # Test notification system
        try:
            notification_system = NotificationSystem()
            print("✅ Notification system: Initialized")
        except Exception as e:
            print(f"❌ Notification system error: {e}")
        
        print("🧪 System test completed")
    
    def stop(self):
        """Stop the system"""
        print("🛑 Stopping outreach system...")
        self.running = False
        
        if self.scheduler:
            self.scheduler.stop_scheduler()
        
        print("✅ System stopped")

def main():
    parser = argparse.ArgumentParser(description="SaaS Agency Automated Outreach System")
    parser.add_argument('command', choices=[
        'start', 'run', 'stats', 'test', 'check'
    ], help='Command to execute')
    
    args = parser.parse_args()
    
    system = OutreachSystem()
    
    if args.command == 'check':
        system.check_dependencies()
    elif args.command == 'test':
        system.test_system()
    elif args.command == 'start':
        if system.initialize_system():
            system.start_scheduler()
    elif args.command == 'run':
        if system.initialize_system():
            system.run_immediate()
    elif args.command == 'stats':
        if system.initialize_system():
            system.show_statistics()
    else:
        parser.print_help()

if __name__ == "__main__":
    main()
