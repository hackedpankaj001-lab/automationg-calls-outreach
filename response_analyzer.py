import os
import json
import re
from typing import Dict, Optional, List
from pathlib import Path
import requests
from dotenv import load_dotenv

load_dotenv()

class ResponseAnalyzer:
    def __init__(self):
        self.api_key = os.getenv("GROQ_API_KEY")
        if not self.api_key:
            raise ValueError("GROQ_API_KEY not found in environment variables")
        
        self.base_url = "https://api.groq.com/openai/v1"
        
        # Lead qualification keywords
        self.hot_keywords = [
            "interested", "tell me more", "schedule", "demo", "meeting", 
            "call back", "yes", "sounds good", "definitely", "absolutely",
            "want to", "need to", "let's", "when can", "how much"
        ]
        
        self.warm_keywords = [
            "send info", "email me", "website", "information", "materials",
            "brochure", "portfolio", "case studies", "maybe", "possibly",
            "think about it", "not sure", "later"
        ]
        
        self.cold_keywords = [
            "not interested", "remove me", "wrong number", "don't call",
            "stop calling", "no thank you", "not now", "busy", "hang up",
            "not interested", "take me off", "do not call"
        ]
    
    def transcribe_audio(self, audio_file: str) -> Optional[str]:
        """Transcribe audio file using Groq Whisper"""
        try:
            headers = {
                "Authorization": f"Bearer {self.api_key}"
            }
            
            # Read audio file
            with open(audio_file, 'rb') as f:
                files = {'file': (audio_file, f, 'audio/wav')}
                data = {
                    'model': 'whisper-large-v3',
                    'language': 'en',
                    'response_format': 'json'
                }
                
                response = requests.post(
                    f"{self.base_url}/audio/transcriptions",
                    headers=headers,
                    files=files,
                    data=data,
                    timeout=30
                )
            
            if response.status_code == 200:
                result = response.json()
                return result.get('text', '')
            else:
                print(f"Transcription error: {response.status_code} - {response.text}")
                return None
                
        except Exception as e:
            print(f"Error transcribing audio: {e}")
            return None
    
    def analyze_sentiment(self, text: str) -> Dict:
        """Analyze sentiment of response text"""
        try:
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            
            prompt = f"""
            Analyze the sentiment and intent of this customer response:
            
            "{text}"
            
            Provide a JSON response with:
            - sentiment: "positive", "neutral", or "negative"
            - intent: "interested", "information_seeking", "not_interested", or "unclear"
            - confidence: score from 0-1
            - key_phrases: list of important phrases
            """
            
            data = {
                "model": "llama-3.1-8b-instant",
                "messages": [{"role": "user", "content": prompt}],
                "temperature": 0.1,
                "response_format": {"type": "json_object"}
            }
            
            response = requests.post(
                f"{self.base_url}/chat/completions",
                headers=headers,
                json=data,
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                content = json.loads(result['choices'][0]['message']['content'])
                return content
            else:
                print(f"Sentiment analysis error: {response.status_code}")
                return self.fallback_sentiment_analysis(text)
                
        except Exception as e:
            print(f"Error in sentiment analysis: {e}")
            return self.fallback_sentiment_analysis(text)
    
    def fallback_sentiment_analysis(self, text: str) -> Dict:
        """Fallback sentiment analysis using keyword matching"""
        text_lower = text.lower()
        
        # Check hot keywords
        hot_matches = [kw for kw in self.hot_keywords if kw in text_lower]
        if hot_matches:
            return {
                "sentiment": "positive",
                "intent": "interested",
                "confidence": 0.8,
                "key_phrases": hot_matches
            }
        
        # Check cold keywords
        cold_matches = [kw for kw in self.cold_keywords if kw in text_lower]
        if cold_matches:
            return {
                "sentiment": "negative",
                "intent": "not_interested",
                "confidence": 0.9,
                "key_phrases": cold_matches
            }
        
        # Check warm keywords
        warm_matches = [kw for kw in self.warm_keywords if kw in text_lower]
        if warm_matches:
            return {
                "sentiment": "neutral",
                "intent": "information_seeking",
                "confidence": 0.7,
                "key_phrases": warm_matches
            }
        
        # Default analysis
        return {
            "sentiment": "neutral",
            "intent": "unclear",
            "confidence": 0.3,
            "key_phrases": []
        }
    
    def calculate_lead_score(self, sentiment_analysis: Dict) -> int:
        """Calculate lead score based on sentiment analysis"""
        sentiment = sentiment_analysis.get('sentiment', 'neutral')
        intent = sentiment_analysis.get('intent', 'unclear')
        confidence = sentiment_analysis.get('confidence', 0.5)
        
        base_score = 5
        
        # Sentiment adjustments
        if sentiment == 'positive':
            base_score += 3
        elif sentiment == 'negative':
            base_score -= 3
        
        # Intent adjustments
        if intent == 'interested':
            base_score += 3
        elif intent == 'information_seeking':
            base_score += 1
        elif intent == 'not_interested':
            base_score -= 4
        
        # Apply confidence
        final_score = int(base_score * confidence)
        
        # Ensure score is within bounds
        return max(1, min(10, final_score))
    
    def analyze_recording(self, recording_file: str) -> Optional[Dict]:
        """Analyze call recording file"""
        if not recording_file or not Path(recording_file).exists():
            return None
        
        # Transcribe audio
        transcription = self.transcribe_audio(recording_file)
        if not transcription:
            return None
        
        # Analyze the transcribed text
        return self.analyze_response(transcription)
    
    def analyze_response(self, text: str) -> Dict:
        """Analyze response text and return comprehensive analysis"""
        if not text or not text.strip():
            return {
                'text': '',
                'sentiment': 'neutral',
                'intent': 'unclear',
                'confidence': 0.0,
                'score': 1,
                'is_hot_lead': False,
                'key_phrases': []
            }
        
        # Clean text
        cleaned_text = text.strip()
        
        # Analyze sentiment and intent
        sentiment_analysis = self.analyze_sentiment(cleaned_text)
        
        # Calculate lead score
        lead_score = self.calculate_lead_score(sentiment_analysis)
        
        # Determine if hot lead
        is_hot_lead = lead_score >= 8 and sentiment_analysis.get('sentiment') == 'positive'
        
        return {
            'text': cleaned_text,
            'sentiment': sentiment_analysis.get('sentiment', 'neutral'),
            'intent': sentiment_analysis.get('intent', 'unclear'),
            'confidence': sentiment_analysis.get('confidence', 0.0),
            'score': lead_score,
            'is_hot_lead': is_hot_lead,
            'key_phrases': sentiment_analysis.get('key_phrases', []),
            'full_analysis': sentiment_analysis
        }
    
    def get_response_summary(self, analysis: Dict) -> str:
        """Get human-readable summary of response analysis"""
        if not analysis:
            return "No response detected"
        
        score = analysis.get('score', 1)
        intent = analysis.get('intent', 'unclear')
        sentiment = analysis.get('sentiment', 'neutral')
        
        if analysis.get('is_hot_lead', False):
            return f"🔥 HOT LEAD (Score: {score}/10) - {sentiment} {intent}"
        elif score >= 6:
            return f"📈 WARM LEAD (Score: {score}/10) - {sentiment} {intent}"
        elif score >= 4:
            return f"📊 NEUTRAL (Score: {score}/10) - {sentiment} {intent}"
        else:
            return f"❌ COLD LEAD (Score: {score}/10) - {sentiment} {intent}"

# Test the response analyzer
if __name__ == "__main__":
    try:
        analyzer = ResponseAnalyzer()
        
        # Test responses
        test_responses = [
            "Yes, I'm definitely interested in learning more about your services",
            "Can you send me some information to my email?",
            "I'm not interested, please remove me from your list",
            "Maybe, I need to think about it and call you back",
            "Sounds good, when can we schedule a demo?"
        ]
        
        for response in test_responses:
            analysis = analyzer.analyze_response(response)
            summary = analyzer.get_response_summary(analysis)
            print(f"Response: {response}")
            print(f"Analysis: {summary}")
            print(f"Score: {analysis['score']}/10")
            print("-" * 50)
        
    except Exception as e:
        print(f"Error: {e}")
        print("Make sure GROQ_API_KEY is set in .env file")
