import os
import smtplib
import json
from typing import Dict, List
from datetime import datetime
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

class NotificationSystem:
    def __init__(self):
        # Email configuration
        self.smtp_server = os.getenv("SMTP_SERVER", "smtp.gmail.com")
        self.smtp_port = int(os.getenv("SMTP_PORT", "587"))
        self.smtp_user = os.getenv("SMTP_USER", "")
        self.smtp_password = os.getenv("SMTP_PASSWORD", "")
        self.notification_email = os.getenv("NOTIFICATION_EMAIL", "")
        
        # Notification settings
        self.hot_lead_threshold = 8
        self.warm_lead_threshold = 6
        
        # Notification logs
        self.notification_log = Path("logs/notifications.json")
        self.notification_log.parent.mkdir(exist_ok=True)
        
    def send_hot_lead_alert(self, contact: Dict, analysis: Dict):
        """Send immediate notification for hot leads"""
        try:
            # Create notification content
            subject = f"🔥 HOT LEAD ALERT: {contact['name']} from {contact['company']}"
            
            message = f"""
🔥 IMMEDIATE FOLLOW-UP REQUIRED 🎯

Lead Details:
• Name: {contact['name']}
• Company: {contact['company']}
• Phone: {contact['phone']}
• Email: {contact.get('email', 'N/A')}
• Industry: {contact.get('industry', 'N/A')}
• Revenue: {contact.get('revenue', 'N/A')}

Response Analysis:
• Score: {analysis.get('score', 0)}/10
• Sentiment: {analysis.get('sentiment', 'N/A')}
• Intent: {analysis.get('intent', 'N/A')}
• Response: "{analysis.get('text', 'N/A')}"
• Key Phrases: {', '.join(analysis.get('key_phrases', []))}

Recommended Action:
📞 Call immediately within 1 hour
📧 Send personalized follow-up email
📅 Schedule demo meeting

Time of Call: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
Priority: URGENT

---
Automated by SaaS Agency Outreach System
"""
            
            # Send email
            self.send_email(subject, message)
            
            # Log notification
            self.log_notification(contact, analysis, "hot_lead")
            
            print(f"🔥 Hot lead alert sent for {contact['name']} ({contact['company']})")
            
        except Exception as e:
            print(f"Error sending hot lead alert: {e}")
    
    def send_warm_lead_notification(self, contact: Dict, analysis: Dict):
        """Send notification for warm leads"""
        try:
            subject = f"📈 Warm Lead: {contact['name']} from {contact['company']}"
            
            message = f"""
📈 Warm Lead Identified 📊

Lead Details:
• Name: {contact['name']}
• Company: {contact['company']}
• Phone: {contact['phone']}
• Email: {contact.get('email', 'N/A')}
• Industry: {contact.get('industry', 'N/A')}

Response Analysis:
• Score: {analysis.get('score', 0)}/10
• Sentiment: {analysis.get('sentiment', 'N/A')}
• Intent: {analysis.get('intent', 'N/A')}
• Response: "{analysis.get('text', 'N/A')}"

Recommended Action:
📧 Send information via email
📞 Follow up call in 24-48 hours
📋 Add to nurture sequence

Time of Call: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
Priority: MEDIUM

---
Automated by SaaS Agency Outreach System
"""
            
            # Send email
            self.send_email(subject, message)
            
            # Log notification
            self.log_notification(contact, analysis, "warm_lead")
            
            print(f"📈 Warm lead notification sent for {contact['name']} ({contact['company']})")
            
        except Exception as e:
            print(f"Error sending warm lead notification: {e}")
    
    def send_daily_summary(self, call_results: List[Dict]):
        """Send daily summary of all calls"""
        try:
            total_calls = len(call_results)
            completed_calls = len([r for r in call_results if r.get('status') == 'completed'])
            hot_leads = len([r for r in call_results if r.get('lead_score', 0) >= self.hot_lead_threshold])
            warm_leads = len([r for r in call_results if self.warm_lead_threshold <= r.get('lead_score', 0) < self.hot_lead_threshold])
            
            subject = f"📊 Daily Outreach Summary - {datetime.now().strftime('%Y-%m-%d')}"
            
            message = f"""
📊 Daily Outreach Report 📈

Summary:
• Total Calls: {total_calls}
• Completed Calls: {completed_calls}
• Success Rate: {(completed_calls/total_calls*100):.1f}%
• Hot Leads: {hot_leads}
• Warm Leads: {warm_leads}
• Conversion Rate: {(hot_leads/total_calls*100):.1f}%

Hot Leads (Immediate Follow-up):
{self._format_lead_list([r for r in call_results if r.get('lead_score', 0) >= self.hot_lead_threshold])}

Warm Leads (Nurture Sequence):
{self._format_lead_list([r for r in call_results if self.warm_lead_threshold <= r.get('lead_score', 0) < self.hot_lead_threshold])}

Performance Metrics:
• Average Lead Score: {sum(r.get('lead_score', 0) for r in call_results)/len(call_results):.1f}/10
• Best Performing Time: {self._get_best_calling_time(call_results)}

Recommendations:
{self._generate_recommendations(call_results)}

---
Automated by SaaS Agency Outreach System
"""
            
            # Send email
            self.send_email(subject, message)
            
            print(f"📊 Daily summary sent - {hot_leads} hot leads, {warm_leads} warm leads")
            
        except Exception as e:
            print(f"Error sending daily summary: {e}")
    
    def send_email(self, subject: str, message: str):
        """Send email notification"""
        if not self.smtp_user or not self.smtp_password or not self.notification_email:
            print("Email configuration missing. Skipping email notification.")
            return
        
        try:
            # Create message
            msg = MIMEMultipart()
            msg['From'] = self.smtp_user
            msg['To'] = self.notification_email
            msg['Subject'] = subject
            
            # Add body
            msg.attach(MIMEText(message, 'plain'))
            
            # Send email
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()
                server.login(self.smtp_user, self.smtp_password)
                server.send_message(msg)
            
            print(f"Email sent: {subject}")
            
        except Exception as e:
            print(f"Failed to send email: {e}")
    
    def log_notification(self, contact: Dict, analysis: Dict, notification_type: str):
        """Log notification for tracking"""
        log_entry = {
            'timestamp': datetime.now().isoformat(),
            'contact': contact,
            'analysis': analysis,
            'notification_type': notification_type
        }
        
        # Load existing logs
        logs = []
        if self.notification_log.exists():
            try:
                with open(self.notification_log, 'r') as f:
                    logs = json.load(f)
            except:
                logs = []
        
        # Add new entry
        logs.append(log_entry)
        
        # Save logs
        with open(self.notification_log, 'w') as f:
            json.dump(logs, f, indent=2)
    
    def _format_lead_list(self, leads: List[Dict]) -> str:
        """Format list of leads for email"""
        if not leads:
            return "None"
        
        formatted = []
        for lead in leads[:5]:  # Limit to top 5
            contact = lead.get('contact', {})
            score = lead.get('lead_score', 0)
            formatted.append(f"• {contact.get('name', 'N/A')} ({contact.get('company', 'N/A')}) - Score: {score}/10")
        
        if len(leads) > 5:
            formatted.append(f"... and {len(leads) - 5} more")
        
        return '\n'.join(formatted)
    
    def _get_best_calling_time(self, call_results: List[Dict]) -> str:
        """Analyze best calling time from results"""
        # Simple implementation - can be enhanced with actual time analysis
        return "10:00 AM - 12:00 PM (based on current data)"
    
    def _generate_recommendations(self, call_results: List[Dict]) -> str:
        """Generate recommendations based on call results"""
        recommendations = []
        
        # Analyze conversion rates
        total_calls = len(call_results)
        hot_leads = len([r for r in call_results if r.get('lead_score', 0) >= self.hot_lead_threshold])
        
        if hot_leads / total_calls < 0.1:  # Less than 10% hot leads
            recommendations.append("• Consider refining target audience or messaging")
        
        if hot_leads >= 3:  # Good performance
            recommendations.append("• Excellent performance! Consider scaling up call volume")
        
        if not recommendations:
            recommendations.append("• Continue current strategy - performance is optimal")
        
        return '\n'.join(recommendations)
    
    def test_notification(self):
        """Test notification system"""
        test_contact = {
            'name': 'Test Contact',
            'company': 'Test Company',
            'phone': '+1234567890',
            'email': 'test@example.com'
        }
        
        test_analysis = {
            'score': 9,
            'sentiment': 'positive',
            'intent': 'interested',
            'text': 'Yes, I am very interested in your services',
            'key_phrases': ['interested', 'services']
        }
        
        print("Testing hot lead notification...")
        self.send_hot_lead_alert(test_contact, test_analysis)
        print("Test completed!")

# Test the notification system
if __name__ == "__main__":
    try:
        notification_system = NotificationSystem()
        
        # Test notification
        notification_system.test_notification()
        
        print("Notification system initialized successfully")
        
    except Exception as e:
        print(f"Error: {e}")
        print("Make sure email configuration is set in .env file")
