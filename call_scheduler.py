import time
import schedule
import threading
from typing import List, Dict, Callable
from datetime import datetime, timedelta
import json
from pathlib import Path

from contact_parser import ContactParser
from tts_engine import GroqTTS
from voip_caller import VoIPCaller
from response_analyzer import ResponseAnalyzer
from notification_system import NotificationSystem

class CallScheduler:
    def __init__(self):
        self.contact_parser = ContactParser()
        self.tts_engine = GroqTTS()
        self.voip_caller = VoIPCaller()
        self.response_analyzer = ResponseAnalyzer()
        self.notification_system = NotificationSystem()
        
        # Configuration
        self.calls_per_hour = 10  # Rate limiting
        self.call_interval = 360  # seconds between calls (6 minutes)
        self.working_hours = {
            'start': 9,  # 9 AM
            'end': 18    # 6 PM
        }
        
        # State tracking
        self.is_running = False
        self.call_count = 0
        self.last_call_time = 0
        
        # Results tracking
        self.results_file = Path("logs/call_results.json")
        self.results_file.parent.mkdir(exist_ok=True)
        
    def is_working_hours(self) -> bool:
        """Check if current time is within working hours"""
        now = datetime.now()
        current_hour = now.hour
        current_day = now.weekday()  # 0=Monday, 6=Sunday
        
        # Check if weekday
        if current_day >= 5:  # Saturday, Sunday
            return False
        
        # Check if within working hours
        return self.working_hours['start'] <= current_hour < self.working_hours['end']
    
    def can_make_call(self) -> bool:
        """Check if we can make a call based on rate limiting"""
        if not self.is_working_hours():
            return False
        
        current_time = time.time()
        time_since_last_call = current_time - self.last_call_time
        
        if time_since_last_call < self.call_interval:
            return False
        
        return True
    
    def process_single_contact(self, contact: Dict) -> Dict:
        """Process a single contact through the entire pipeline"""
        result = {
            'contact': contact,
            'timestamp': datetime.now().isoformat(),
            'status': 'started',
            'audio_generated': False,
            'call_completed': False,
            'response_analyzed': False,
            'lead_score': None,
            'error': None
        }
        
        try:
            # Step 1: Generate audio
            print(f"Generating audio for {contact['name']}...")
            audio_file = self.tts_engine.get_audio_for_contact(contact)
            
            if not audio_file:
                result['error'] = 'Failed to generate audio'
                result['status'] = 'audio_failed'
                return result
            
            result['audio_generated'] = True
            result['audio_file'] = audio_file
            
            # Step 2: Make call
            print(f"Calling {contact['name']} at {contact['phone']}...")
            call_result = self.voip_caller.make_call(
                contact, 
                audio_file,
                response_callback=self.response_analyzer.analyze_recording
            )
            
            result['call_result'] = call_result
            result['call_completed'] = True
            
            # Step 3: Analyze response
            if call_result.get('response'):
                analysis = self.response_analyzer.analyze_response(call_result['response'])
                result['response_analysis'] = analysis
                result['response_analyzed'] = True
                result['lead_score'] = analysis.get('score', 0)
                
                # Step 4: Send notification if hot lead
                if analysis.get('is_hot_lead', False):
                    self.notification_system.send_hot_lead_alert(contact, analysis)
            
            # Step 5: Move contact to called
            self.contact_parser.move_to_called(contact, call_result)
            
            result['status'] = 'completed'
            self.call_count += 1
            self.last_call_time = time.time()
            
            print(f"Successfully processed {contact['name']} (Lead score: {result['lead_score']})")
            
        except Exception as e:
            result['error'] = str(e)
            result['status'] = 'failed'
            print(f"Failed to process {contact['name']}: {e}")
        
        # Save result
        self.save_result(result)
        
        return result
    
    def save_result(self, result: Dict):
        """Save call result to file"""
        results = []
        
        # Load existing results
        if self.results_file.exists():
            try:
                with open(self.results_file, 'r') as f:
                    results = json.load(f)
            except:
                results = []
        
        # Add new result
        results.append(result)
        
        # Save updated results
        with open(self.results_file, 'w') as f:
            json.dump(results, f, indent=2)
    
    def run_calling_cycle(self):
        """Run one cycle of calling all available contacts"""
        print("Starting calling cycle...")
        
        # Get valid contacts
        contacts = self.contact_parser.get_valid_contacts()
        
        if not contacts:
            print("No contacts found to call")
            return
        
        print(f"Found {len(contacts)} contacts to process")
        
        processed_count = 0
        for contact in contacts:
            if not self.is_running:
                print("Scheduler stopped")
                break
            
            # Wait until we can make a call
            while not self.can_make_call() and self.is_running:
                time.sleep(60)  # Check every minute
            
            if not self.is_running:
                break
            
            # Process contact
            result = self.process_single_contact(contact)
            processed_count += 1
            
            # Log progress
            print(f"Progress: {processed_count}/{len(contacts)} contacts processed")
        
        print(f"Calling cycle completed. Processed {processed_count} contacts.")
    
    def start_scheduler(self):
        """Start the automated calling scheduler"""
        self.is_running = True
        print("Call scheduler started")
        
        # Schedule daily calling cycle
        schedule.every().day.at("09:00").do(self.run_calling_cycle)
        
        # Run scheduler in background thread
        def run_scheduler():
            while self.is_running:
                schedule.run_pending()
                time.sleep(60)  # Check every minute
        
        scheduler_thread = threading.Thread(target=run_scheduler, daemon=True)
        scheduler_thread.start()
        
        print("Scheduler running. Daily calling cycle scheduled for 09:00")
    
    def stop_scheduler(self):
        """Stop the calling scheduler"""
        self.is_running = False
        print("Call scheduler stopped")
    
    def run_immediate(self):
        """Run calling cycle immediately"""
        print("Starting immediate calling cycle...")
        self.run_calling_cycle()
    
    def get_statistics(self) -> Dict:
        """Get calling statistics"""
        results = []
        
        if self.results_file.exists():
            try:
                with open(self.results_file, 'r') as f:
                    results = json.load(f)
            except:
                results = []
        
        total_calls = len(results)
        completed_calls = len([r for r in results if r['status'] == 'completed'])
        hot_leads = len([r for r in results if r.get('lead_score', 0) >= 8])
        
        return {
            'total_calls': total_calls,
            'completed_calls': completed_calls,
            'success_rate': (completed_calls / total_calls * 100) if total_calls > 0 else 0,
            'hot_leads': hot_leads,
            'conversion_rate': (hot_leads / total_calls * 100) if total_calls > 0 else 0,
            'is_running': self.is_running
        }

# Test the scheduler
if __name__ == "__main__":
    try:
        scheduler = CallScheduler()
        
        # Get statistics
        stats = scheduler.get_statistics()
        print("Current statistics:", stats)
        
        # Run immediate cycle (commented out to avoid actual calls)
        # scheduler.run_immediate()
        
        print("Call scheduler initialized successfully")
        
    except Exception as e:
        print(f"Error: {e}")
        print("Make sure all components are properly configured")
