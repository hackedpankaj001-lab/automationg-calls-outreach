# SaaS Agency Automated Outreach System

A 100% free automated calling system for SaaS/website development agencies to acquire clients using AI voice calls.

## 🚀 Features

- **Automated Calling**: Calls verified contacts using your device as server
- **AI Voice Synthesis**: Multi-language TTS using Groq Whisper models
- **Response Analysis**: AI-powered lead qualification and sentiment analysis
- **Hot Lead Alerts**: Immediate notifications for interested prospects
- **Free VoIP**: Uses Asterisk for free phone-to-phone calling
- **Contact Management**: JSON-based contact file system
- **Analytics**: Call tracking and performance metrics

## 📋 System Requirements

- Linux (Ubuntu/Debian recommended)
- Python 3.8+
- Asterisk PBX
- Groq API key
- Microphone/Speakers (for call recording)

## 🛠️ Installation

### 1. Clone and Setup
```bash
git clone <repository>
cd "Automationg Calls Out reach"
python3 setup.py
```

### 2. Configure Environment
```bash
cp config/.env.example .env
# Edit .env with your API keys
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Setup Asterisk
```bash
sudo apt install asterisk
sudo systemctl start asterisk
sudo systemctl enable asterisk
```

## ⚙️ Configuration

### Environment Variables (.env)
```env
GROQ_API_KEY=your_groq_api_key_here
ASTERISK_HOST=localhost
ASTERISK_PORT=5038
ASTERISK_USER=admin
ASTERISK_SECRET=your_asterisk_secret
DB_PATH=logs/call_database.db

# Optional: Email notifications
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your_email@gmail.com
SMTP_PASSWORD=your_app_password
NOTIFICATION_EMAIL=alerts@youragency.com
```

### Contact Format
Create JSON files in `contacts/verified/`:

```json
[
  {
    "name": "John Doe",
    "company": "TechCorp",
    "phone": "+1234567890",
    "email": "john@techcorp.com",
    "industry": "SaaS",
    "revenue": "$5M+",
    "notes": "Recently funded Series A",
    "language": "english"
  }
]
```

## 🎯 Usage

### Commands
```bash
# Check system dependencies
python3 main.py check

# Test system components
python3 main.py test

# Run calling cycle immediately
python3 main.py run

# Start automated scheduler
python3 main.py start

# View statistics
python3 main.py stats
```

### Workflow
1. **Add Contacts**: Place verified contacts in `contacts/verified/`
2. **Configure**: Set up API keys and email in `.env`
3. **Test**: Run `python3 main.py test` to verify setup
4. **Start**: Run `python3 main.py start` for automated calls
5. **Monitor**: Check email for hot lead alerts

## 📊 Lead Scoring

- **Hot Leads (8-10)**: Immediate follow-up required
- **Warm Leads (6-7)**: Add to nurture sequence  
- **Cold Leads (1-5)**: Low priority follow-up

## 🏗️ Architecture

```
├── contacts/
│   ├── verified/     # New contacts to call
│   ├── called/       # Processed contacts
│   └── responses/    # Call response logs
├── audio_cache/      # Generated audio files
├── logs/           # System logs and results
└── config/         # Configuration files
```

## 🔧 Components

- **Contact Parser**: Loads and validates contact files
- **TTS Engine**: Generates voice messages using Groq Whisper
- **VoIP Caller**: Manages Asterisk-based calling
- **Response Analyzer**: AI-powered sentiment and intent analysis
- **Notification System**: Email alerts for hot leads
- **Scheduler**: Automated calling with rate limiting

## 📞 Calling Schedule

- **Working Hours**: 9 AM - 6 PM, Monday-Friday
- **Rate Limiting**: 10 calls per hour
- **Retry Logic**: 3 attempts per contact
- **Call Duration**: Maximum 60 seconds

## 🎨 Supported Languages

- English (default)
- Spanish
- French
- German
- Italian

## 📈 Analytics

Track performance metrics:
- Total calls made
- Success rate
- Hot lead conversion
- Best calling times
- Response patterns

## 🚨 Notifications

### Hot Lead Alerts
Immediate email notifications for:
- Score 8+ leads
- Positive sentiment
- "Interested" intent

### Daily Summary
End-of-day reports including:
- Call statistics
- Lead breakdown
- Performance metrics
- Recommendations

## 🔒 Security

- Local file storage (no cloud dependencies)
- Encrypted API communications
- Secure credential management
- Call recording privacy

## 🛠️ Troubleshooting

### Common Issues

**Asterisk not starting**
```bash
sudo systemctl status asterisk
sudo asterisk -cvvv  # Debug mode
```

**No audio output**
```bash
# Check audio permissions
sudo usermod -a -G audio $USER
# Restart system
```

**Groq API errors**
- Verify API key in `.env`
- Check internet connection
- Monitor API usage limits

### Logs
- System logs: `logs/`
- Call results: `logs/call_results.json`
- Notifications: `logs/notifications.json`

## 🤝 Contributing

1. Fork the repository
2. Create feature branch
3. Make changes
4. Test thoroughly
5. Submit pull request

## 📄 License

MIT License - feel free to use and modify

## 🆘 Support

For issues and questions:
1. Check troubleshooting section
2. Review system logs
3. Verify configuration
4. Test individual components

---

**Built with ❤️ for SaaS agencies looking to scale their client acquisition**
