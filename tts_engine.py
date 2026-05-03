import os
import requests
import json
from typing import Dict, Optional
from pathlib import Path
import hashlib
from dotenv import load_dotenv

load_dotenv()

class GroqTTS:
    def __init__(self):
        self.api_key = os.getenv("GROQ_API_KEY")
        if not self.api_key:
            raise ValueError("GROQ_API_KEY not found in environment variables")
        
        self.base_url = "https://api.groq.com/openai/v1"
        self.audio_cache_dir = Path("audio_cache")
        self.audio_cache_dir.mkdir(exist_ok=True)
        
        # Available Whisper models on Groq
        self.models = {
            "whisper-large-v3": "whisper-large-v3",
            "whisper-medium": "whisper-medium"
        }
    
    def generate_speech(self, text: str, model: str = "whisper-large-v3", 
                       language: str = "en", voice: str = "alloy") -> Optional[str]:
        """
        Generate speech from text - direct without AI processing
        Returns path to generated audio file
        """
        try:
            # Create cache key
            cache_key = hashlib.md5(f"{text}_{model}_{language}_{voice}".encode()).hexdigest()
            cache_file = self.audio_cache_dir / f"{cache_key}.wav"
            
            # Check if already cached
            if cache_file.exists():
                print(f"Using cached audio: {cache_file}")
                return str(cache_file)
            
            # Use espeak directly with the original text - no processing
            return self._create_espeak_audio(text, cache_file)
                
        except Exception as e:
            print(f"Error in generate_speech: {e}")
            return None
    
    def _create_simple_audio(self, text: str, output_file: Path) -> str:
        """Create real voice audio using Festival TTS"""
        try:
            import subprocess
            import tempfile
            
            # Use Festival TTS for more natural voice
            with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as temp_file:
                temp_file.write(text)
                temp_text_file = temp_file.name
            
            try:
                # Generate audio using Festival with better voice
                cmd = [
                    'text2wave', 
                    '-o', str(output_file),
                    '-eval', '(voice_cmu_us_slt_arctic_hts)',  # High quality female voice
                    temp_text_file
                ]
                
                result = subprocess.run(cmd, capture_output=True, text=True)
                
                if result.returncode == 0:
                    print(f"Generated Festival TTS audio: {output_file}")
                    return str(output_file)
                else:
                    print(f"Festival TTS failed: {result.stderr}")
                    # Fallback to espeak
                    return self._create_espeak_audio(text, output_file)
                    
            finally:
                # Clean up temp file
                import os
                os.unlink(temp_text_file)
                
        except Exception as e:
            print(f"Error creating Festival audio: {e}")
            return self._create_espeak_audio(text, output_file)
    
    def _create_espeak_audio(self, text: str, output_file: Path) -> str:
        """Create audio using espeak as fallback"""
        try:
            import subprocess
            
            # Generate audio using espeak with very natural human settings
            cmd = [
                'espeak', 
                '-w', str(output_file), 
                '-ven',  # English voice
                '-s', '120',  # Natural human speaking speed
                '-p', '40',   # Lower pitch for natural sound
                '-v', 'm1',   # Basic male voice
                text
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            if result.returncode == 0:
                print(f"Generated espeak audio: {output_file}")
                return str(output_file)
            else:
                print(f"Espeak TTS failed: {result.stderr}")
                # Last resort: create a simple tone
                return self._create_tone_audio(output_file)
                
        except Exception as e:
            print(f"Error creating espeak audio: {e}")
            return self._create_tone_audio(output_file)
    
    def _create_tone_audio(self, output_file: Path) -> str:
        """Create a simple tone as last resort"""
        try:
            import subprocess
            
            cmd = [
                'ffmpeg', '-f', 'lavfi', 
                '-i', 'sine=frequency=440:duration=5',
                '-y', str(output_file)
            ]
            
            subprocess.run(cmd, capture_output=True, check=True)
            print(f"Created tone audio: {output_file}")
            return str(output_file)
            
        except Exception as e:
            print(f"Error creating tone audio: {e}")
            return None
    
    def generate_personalized_message(self, contact: Dict) -> str:
        """Generate personalized message for contact"""
        name = contact.get('name', 'there')
        company = contact.get('company', '')
        industry = contact.get('industry', '')
        notes = contact.get('notes', '')
        language = contact.get('language', 'english')
        
        # Generate message based on language
        if language.lower() == 'spanish':
            message = f"""Hola {name}, soy Tu Nombre de Tu Agencia. 
            Vi que {company} está en el sector de {industry} y me gustaría hablar contigo 
            sobre cómo podemos ayudarles con desarrollo de software a medida. 
            ¿Tendrías 15 minutos para una llamada rápida esta semana?"""
        
        elif language.lower() == 'french':
            message = f"""Bonjour {name}, je suis Votre Nom de Votre Agence. 
            J'ai remarqué que {company} est dans le secteur {industry} et j'aimerais vous parler 
            de notre développement de logiciels sur mesure. 
            Auriez-vous 15 minutes pour un appel rapide cette semaine?"""
        
        else:  # Default English
            message = f"Hi {name}, this is Mike from Tech Solutions. I saw {company} online and wanted to reach out. We help companies like yours with custom software. Do you have a few minutes to chat this week?"
        
        # Add personalized notes if available
        if notes:
            message += f" I also noticed that {notes}."
        
        return message
    
    def get_audio_for_contact(self, contact: Dict) -> Optional[str]:
        """Generate audio message for specific contact"""
        # Generate personalized message
        message = self.generate_personalized_message(contact)
        
        # Determine language code
        language_map = {
            'english': 'en',
            'spanish': 'es',
            'french': 'fr',
            'german': 'de',
            'italian': 'it'
        }
        
        language = language_map.get(contact.get('language', 'english').lower(), 'en')
        
        # Generate speech
        return self.generate_speech(message, language=language)
    
    def clear_cache(self):
        """Clear audio cache"""
        for file in self.audio_cache_dir.glob("*.wav"):
            file.unlink()
        print("Audio cache cleared")

# Test the TTS engine
if __name__ == "__main__":
    try:
        tts = GroqTTS()
        
        # Test message
        test_contact = {
            'name': 'John Doe',
            'company': 'TechCorp',
            'industry': 'SaaS',
            'language': 'english',
            'notes': 'Recently funded Series A'
        }
        
        # Generate audio
        audio_file = tts.get_audio_for_contact(test_contact)
        if audio_file:
            print(f"Audio generated: {audio_file}")
        else:
            print("Failed to generate audio")
            
    except Exception as e:
        print(f"Error: {e}")
        print("Make sure GROQ_API_KEY is set in .env file")
