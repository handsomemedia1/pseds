<<<<<<< HEAD
# PSEDS - Predictive Social Engineering Defense System

An intelligent cybersecurity system that predicts and prevents social engineering attacks by analyzing behavioral patterns, psychological vulnerabilities, and contextual anomalies using zero-knowledge proofs for privacy-preserving authentication.

## 🎯 Overview

PSEDS combines **behavioral psychology** with **advanced cybersecurity** to detect social engineering attempts before they succeed. Unlike traditional phishing detection systems, PSEDS:

- ✨ **Predicts attacks** rather than reacting to them
- 🎯 **Reduces false positives** through personalized behavioral baselines
- 🔒 **Preserves privacy** using zero-knowledge proof verification
- 🧠 **Analyzes psychological state** to identify vulnerability windows
- 🔌 **Integrates seamlessly** with Python ML and PowerShell monitoring

## 🌐 Live Demo

Access the live demo instance at: [https://pseds-demo.onrender.com](https://pseds-demo.onrender.com)

### Testing the Demo

Test the system using these example API calls:

1. **Check System Health**
```bash
curl https://pseds-demo.onrender.com/health
```

2. **Test Risk Assessment**
```bash
curl -X POST https://pseds-demo.onrender.com/evaluate \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "test_user",
    "action": "file_access",
    "current_behavior": {
        "time": "13:45",
        "location": "remote",
        "device": "laptop"
    },
    "context": {
        "psychological_state": {
            "stress_level": "medium",
            "alertness": "high"
        }
    }
  }'
```

### Demo Limitations
- 100 requests per minute per IP
- Reduced computational resources
- Test data only - do not use real sensitive data

## 🚀 Quick Start

### Prerequisites

- **Python 3.8+**
- **PowerShell 5.1+** (for Windows monitoring features)
- **Windows OS** (for full PowerShell monitoring) or **Linux/Mac** (API only)

### Installation

1. **Clone or download this repository**

2. **Install Python dependencies**
```bash
cd C:\Users\lenovo\OneDrive\Desktop\PSEDS
pip install -r requirements.txt
```

3. **Set up environment variables**
```bash
# Copy the example environment file
copy .env.example .env

# Edit .env with your configuration
notepad .env
```

4. **Run PSEDS**
```bash
python run_pseds.py
```

## 📁 Project Structure

```
PSEDS/
│
├── 📄 README.md                  # This file
├── 📄 requirements.txt           # Python dependencies
├── 📄 run_pseds.py              # Master orchestration script
├── 📄 .env.example              # Environment template
├── 📄 .gitignore                # Git ignore rules
│
├── 📂 config/
│   └── 📄 config.json           # System configuration
│
├── 📂 src/
│   ├── 📂 python/
│   │   ├── 📄 __init__.py
│   │   ├── 📄 behavioral_baseline.py    # Behavioral baseline engine
│   │   ├── 📄 risk_scorer.py            # Risk scoring system
│   │   ├── 📄 zk_proof.py               # Zero-knowledge proofs
│   │   └── 📄 api_server.py             # Flask API server
│   │
│   └── 📂 powershell/
│       ├── 📄 Monitor-UserBehavior.ps1      # User behavior monitoring
│       └── 📄 Analyze-SecurityContext.ps1   # Security context analysis
│
└── 📂 data/                     # Generated data (gitignored)
    ├── 📂 baselines/            # User behavioral baselines
    ├── 📂 logs/                 # System logs
    └── 📂 models/               # ML models
```

## 🔧 Configuration

### Environment Variables (.env)

```bash
# Flask API Configuration
FLASK_HOST=127.0.0.1
FLASK_PORT=5000
FLASK_DEBUG=False

# Risk Scoring Thresholds
RISK_THRESHOLD_LOW=30
RISK_THRESHOLD_MEDIUM=60
RISK_THRESHOLD_HIGH=85

# Data Directory
DATA_DIR=./data
```

### System Configuration (config.json)

The `config/config.json` file contains detailed system settings for:
- Behavioral baseline learning parameters
- Risk scoring weights and thresholds
- Zero-knowledge proof configuration
- Monitoring intervals and security events
- Alert channels and logging

## 📖 Usage

### Starting the System

The easiest way to run PSEDS is using the master orchestration script:

```bash
python run_pseds.py
```

This will start:
- ✅ Flask API Server (port 5000)
- ✅ PowerShell Behavior Monitor (Windows only)
- ✅ Security Context Analyzer (Windows only)

### Manual Component Startup

You can also run components individually:

**API Server:**
```bash
cd src/python
python api_server.py
```

**PowerShell Monitor (Windows):**
```powershell
cd src\powershell
.\Monitor-UserBehavior.ps1 -IntervalSeconds 5
```

**Security Analyzer (Windows):**
```powershell
cd src\powershell
.\Analyze-SecurityContext.ps1 -IntervalSeconds 10
```

## 🌐 API Endpoints

### Health & Status
- `GET /health` - Health check
- `GET /status` - System status and statistics

### Behavioral Baseline
- `POST /baseline/create` - Create new user baseline
- `POST /baseline/update` - Update existing baseline
- `GET /baseline/<user_id>` - Get user baseline
- `POST /baseline/deviation` - Calculate deviation

### Risk Scoring
- `POST /risk/assess` - Perform risk assessment
- `GET /risk/history` - Get risk history
- `GET /risk/trends` - Analyze risk trends

### Zero-Knowledge Proofs
- `POST /zk/challenge/generate` - Generate ZK challenge
- `POST /zk/challenge/verify` - Verify ZK proof
- `GET /zk/challenge/<id>/status` - Check challenge status
- `DELETE /zk/challenge/<id>/revoke` - Revoke challenge
- `GET /zk/history` - Verification history

### Integrated Workflow
- `POST /evaluate` - Comprehensive action evaluation

## 📊 Risk Levels

PSEDS uses a 0-100 risk scoring system:

| Score Range | Risk Level | Action |
|-------------|------------|--------|
| 0-30 | **LOW** | Silent monitoring |
| 31-60 | **MEDIUM** | Passive verification prompt |
| 61-85 | **HIGH** | Active verification required |
| 86-100 | **CRITICAL** | Action freeze + security alert |

## 🔐 Zero-Knowledge Proof Verification

PSEDS uses ZK proofs for privacy-preserving authentication:

1. **Identity Verification** - Verify user without exposing personal data
2. **Intent Confirmation** - Confirm user intent for sensitive actions
3. **Authority Chain** - Validate authority without revealing hierarchy

### Example: Generate Challenge
```python
import requests

response = requests.post('http://localhost:5000/zk/challenge/generate', json={
    "user_id": "user_001",
    "challenge_type": "identity_verification",
    "difficulty": "medium"
})

challenge = response.json()['challenge']
print(f"Challenge ID: {challenge['challenge_id']}")
```

### Example: Verify Response
```python
response = requests.post('http://localhost:5000/zk/challenge/verify', json={
    "challenge_id": "abc123...",
    "response": "user_answer"
})

result = response.json()
print(f"Verification: {'SUCCESS' if result['success'] else 'FAILED'}")
```

## 🧪 Testing Components

You can test individual components:

**Behavioral Baseline:**
```bash
cd src/python
python behavioral_baseline.py
```

**Risk Scorer:**
```bash
cd src/python
python risk_scorer.py
```

**ZK Proof System:**
```bash
cd src/python
python zk_proof.py
```

## 🛠️ Development

### Installing Dev Dependencies
```bash
pip install -r requirements-dev.txt
```

### Running Tests
```bash
pytest tests/
```

### Code Formatting
```bash
black src/
```

### Type Checking
```bash
mypy src/
```

## 📋 System Requirements

**Minimum:**
- Python 3.8+
- 4GB RAM
- 1GB disk space

**Recommended:**
- Python 3.10+
- 8GB RAM
- Windows 10/11 (for full PowerShell features)
- PowerShell 5.1+

## 🐛 Troubleshooting

### "Module not found" errors
```bash
# Ensure you're in the correct directory
cd C:\Users\lenovo\OneDrive\Desktop\PSEDS

# Reinstall dependencies
pip install -r requirements.txt
```

### PowerShell execution policy error
```powershell
# Run PowerShell as Administrator
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### API server won't start
- Check if port 5000 is already in use
- Verify Flask is installed: `pip list | findstr Flask`
- Check logs in `data/logs/api.log`

## 🤝 Contributing

Contributions are welcome! Please follow these steps:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License.

## 🙏 Acknowledgments

- Built with Flask, scikit-learn, pandas, and py-ecc
- Inspired by behavioral psychology research
- Zero-knowledge proof implementations

## 📞 Support

For issues, questions, or feature requests:
- Open an issue on GitHub
- Check the documentation in `docs/`
- Review the API documentation at `docs/API.md`

---

**Made with ❤️ for cybersecurity and privacy**
=======
# PowerShell Fraud Detection System

A cross-platform activity correlator for fraud detection built with PowerShell.

## Features

- Real-time monitoring of activities across multiple systems
- Temporal pattern analysis to identify suspicious sequences
- Customizable detection rules
- Web-based dashboard for monitoring and alerts
- Automatic log collection from Windows, network devices, and SQL servers

## Requirements

- Windows with PowerShell 5.1 or higher
- Required PowerShell modules:
  - Import-Excel
  - Posh-SSH (for network device monitoring)
  - SqlServer (for SQL monitoring)

## Installation

1. Clone this repository
2. Run `.\src\Deploy-FraudDetectionSystem.ps1`
3. Configure your data sources in `config\settings.json`
4. Access the dashboard at http://localhost:10000

## Configuration

Edit the `config\settings.json` file to specify:
- Log and report paths
- Windows event logs to monitor
- Network devices to connect to
- SQL servers to query
- Detection rules and thresholds

## Screenshots

![Dashboard Screenshot]
![image](https://github.com/user-attachments/assets/2406fcee-2212-4adb-b94e-340af756719a)
![image](https://github.com/user-attachments/assets/4746f4b8-5297-4ba3-ad4a-2b19f79eb9c6)

>>>>>>> b34e069af637705b06996877d634a52b2d3240f7
#   p s e d s  
 #   p s e d s  
 