# PSEDS File Overview

A comprehensive guide to understanding every file in the PSEDS project.

## 📄 Root Files

### `run_pseds.py` ⭐ MAIN ENTRY POINT
**Purpose:** Master orchestration script that starts and manages all PSEDS components  
**What it does:**
- Checks dependencies
- Starts the API server
- Launches PowerShell monitors
- Manages process lifecycle
- Handles graceful shutdown

**How to use:**
```bash
python run_pseds.py
```

### `README.md`
**Purpose:** Complete project documentation  
**Contains:**
- System overview and features
- Installation instructions
- API documentation
- Usage examples
- Troubleshooting guide

### `QUICK_START.md` ⭐ START HERE
**Purpose:** Get PSEDS running in 5 minutes  
**Contains:**
- Step-by-step setup guide
- Quick testing instructions
- Common troubleshooting

### `LICENSE`
**Purpose:** MIT License for the project  
**Legal:** Defines usage rights and limitations

### `requirements.txt` ⚠️ REQUIRED
**Purpose:** Python dependencies  
**Install with:**
```bash
pip install -r requirements.txt
```
**Contains:**
- Flask, pandas, numpy, scikit-learn
- py-ecc for zero-knowledge proofs
- Flask-CORS, python-dotenv

### `requirements-dev.txt`
**Purpose:** Development dependencies  
**Contains:**
- pytest, black, flake8, mypy
- For testing and code quality

### `.env.example`
**Purpose:** Environment variable template  
**What to do:**
1. Copy to `.env`
2. Customize values
3. Never commit `.env` to git

**Contains:**
- API server configuration
- Risk thresholds
- Alert settings
- SMTP configuration

### `.gitignore`
**Purpose:** Files to exclude from git  
**Excludes:**
- Python cache files
- Generated data
- Environment variables
- IDE files

---

## 📂 config/

### `config.json` ⚙️ SYSTEM CONFIGURATION
**Purpose:** Detailed system settings  
**Contains:**
- Behavioral baseline parameters
- Risk scoring weights
- ZK proof configuration
- Monitoring settings
- Alert channels

**Example:**
```json
{
  "risk_scoring": {
    "weights": {
      "baseline_deviation": 0.30,
      "psychological_state": 0.25
    }
  }
}
```

---

## 📂 src/python/ - Core Python Components

### `__init__.py`
**Purpose:** Python package initialization  
**Makes:** src/python a Python package  
**Exports:** Main classes for easy importing

### `behavioral_baseline.py` 🧠 BEHAVIORAL ENGINE
**Purpose:** Creates and maintains user behavioral profiles  

**Key Features:**
- Tracks communication patterns
- Monitors response times
- Analyzes cognitive load
- Calculates behavioral deviations

**Main Class:** `BehavioralBaseline`

**Key Methods:**
- `create_baseline()` - Build new user profile
- `update_baseline()` - Refresh with new data
- `calculate_deviation()` - Compare current vs baseline

**Use case:** Understanding normal user behavior to detect anomalies

**Example:**
```python
from behavioral_baseline import BehavioralBaseline

baseline = BehavioralBaseline()
profile = baseline.create_baseline("user_001", historical_data)
deviation = baseline.calculate_deviation("user_001", current_behavior)
```

### `risk_scorer.py` ⚖️ RISK ASSESSMENT ENGINE
**Purpose:** Multi-dimensional risk score calculation  

**Key Features:**
- 4-dimensional risk analysis
- Adaptive thresholds
- Real-time scoring (0-100 scale)
- Risk level classification

**Main Class:** `RiskScorer`

**Risk Dimensions:**
1. Baseline deviation (30% weight)
2. Psychological state (25% weight)
3. Context alignment (25% weight)
4. Trust network (20% weight)

**Risk Levels:**
- LOW (0-30): Silent monitoring
- MEDIUM (31-60): Passive verification
- HIGH (61-85): Active challenge
- CRITICAL (86-100): Block action

**Example:**
```python
from risk_scorer import RiskScorer

scorer = RiskScorer()
risk = scorer.calculate_risk_score(
    baseline_deviation={'overall': 0.5},
    psychological_state={'stress_level': 40},
    context={'hour': 14, 'location': 'office'},
    trust_network={'contact_known': True}
)
print(f"Risk Score: {risk['overall_score']}")
print(f"Risk Level: {risk['risk_level']}")
```

### `zk_proof.py` 🔐 ZERO-KNOWLEDGE PROOF SYSTEM
**Purpose:** Privacy-preserving authentication  

**Key Features:**
- Identity verification without exposing data
- Intent confirmation
- Authority chain validation
- Challenge-response protocol

**Main Class:** `ZKProofSystem`

**Challenge Types:**
1. `identity_verification` - Prove who you are
2. `intent_confirmation` - Confirm action intent
3. `authority_chain` - Validate authorization

**Difficulty Levels:**
- `low` - Simple verification
- `medium` - Moderate security
- `high` - Maximum security

**Example:**
```python
from zk_proof import ZKProofSystem

zk = ZKProofSystem()

# Generate challenge
challenge = zk.generate_challenge(
    user_id="user_001",
    challenge_type="identity_verification",
    difficulty="medium"
)

# User responds
result = zk.verify_proof(
    challenge['challenge_id'],
    user_response
)
```

### `api_server.py` 🌐 REST API SERVER
**Purpose:** Central communication hub for all components  

**Key Features:**
- RESTful API endpoints
- Flask-based web server
- CORS enabled
- JSON request/response

**Port:** 5000 (configurable)

**Endpoint Categories:**
1. **Health & Status** - System monitoring
2. **Baseline** - User profile management
3. **Risk Scoring** - Risk assessment
4. **ZK Proofs** - Authentication challenges
5. **Integrated Workflow** - Complete evaluation

**Key Endpoints:**
- `GET /health` - Check if server is running
- `GET /status` - System statistics
- `POST /baseline/create` - Create user baseline
- `POST /risk/assess` - Calculate risk score
- `POST /zk/challenge/generate` - Create ZK challenge
- `POST /evaluate` - Full action evaluation

**Example:**
```bash
# Start the server
python api_server.py

# Access in browser
http://localhost:5000/health
```

---

## 📂 src/powershell/ - Windows Monitoring (PowerShell 5.1+)

### `Monitor-UserBehavior.ps1` 👁️ BEHAVIOR MONITOR
**Purpose:** Real-time user activity monitoring on Windows  

**What it monitors:**
- Active window and applications
- System resource usage (CPU, memory)
- Network connections
- File access patterns
- Clipboard activity
- Cognitive load estimation

**How it works:**
1. Runs continuously in background
2. Collects data every 5 seconds (configurable)
3. Sends to API server
4. Logs locally as backup

**Data collected:**
- Current active window
- Running applications
- CPU/memory usage
- Network connections
- Recent file access
- Estimated cognitive load

**Output:**
```
[2024-11-04T10:30:00] CPU: 45% | Mem: 60% | Apps: 12 | Load: 42 | Active: Chrome
```

**Run:**
```powershell
.\Monitor-UserBehavior.ps1 -IntervalSeconds 5
```

**Parameters:**
- `-IntervalSeconds` - Monitoring frequency (default: 5)
- `-ApiEndpoint` - API URL (default: http://127.0.0.1:5000)
- `-UserId` - User identifier (default: $env:USERNAME)
- `-LogPath` - Log file location

### `Analyze-SecurityContext.ps1` 🛡️ SECURITY ANALYZER
**Purpose:** Detect security threats and anomalies  

**What it detects:**
- Privilege escalation attempts
- Screen sharing activity
- Suspicious network connections
- Unusual file access patterns
- Sensitive data in clipboard
- Untrusted device indicators

**Security Checks:**
1. **Privilege Escalation**
   - UAC prompts
   - Suspicious processes (mimikatz, psexec, etc.)
   - RunAs command usage

2. **Screen Sharing**
   - TeamViewer, AnyDesk, etc.
   - Remote Desktop sessions
   - Zoom, Teams screen sharing

3. **Network Activity**
   - Suspicious port connections
   - High connection counts
   - Non-standard web ports

4. **File Access**
   - Sensitive directory monitoring
   - Suspicious file types
   - High modification activity

5. **Device Trust**
   - Domain join status
   - BitLocker enabled
   - Windows Defender active

**Alert Levels:**
- LOW - Informational
- MEDIUM - Requires attention
- HIGH - Immediate action needed

**Output:**
```
[2024-11-04T10:30:00] Alerts: 2 | Severity: MEDIUM | Device Trust: True
  ⚠ [SCREEN_SHARING_ACTIVE] Screen sharing application detected
  ⚠ [HIGH_CONNECTION_COUNT] Process with unusually high connection count
```

**Run:**
```powershell
.\Analyze-SecurityContext.ps1 -IntervalSeconds 10
```

---

## 📂 data/ - Generated Data (Auto-created)

### `data/baselines/`
**Purpose:** Stores user behavioral baseline profiles  
**Format:** JSON files named `{user_id}_baseline.json`  
**Contains:** Learned patterns for each user

### `data/logs/`
**Purpose:** System logs and events  
**Files:**
- `behavior_log.json` - User behavior events
- `security_alerts.json` - Security incidents
- `api.log` - API server logs

### `data/models/`
**Purpose:** Machine learning models (if used)  
**Contains:** Trained models for prediction

---

## 🎯 How Files Work Together

### Startup Flow:
1. **`run_pseds.py`** starts
2. Checks dependencies
3. Launches **`api_server.py`** (Flask server)
4. Starts **`Monitor-UserBehavior.ps1`** (Windows monitoring)
5. Starts **`Analyze-SecurityContext.ps1`** (Security analysis)

### Data Flow:
1. **PowerShell scripts** collect system data
2. Data sent to **API server**
3. **Behavioral baseline** analyzes patterns
4. **Risk scorer** calculates threat level
5. If risk is HIGH: **ZK proof** challenges user
6. Results logged and action taken

### Component Interaction:
```
PowerShell Monitors → API Server → Python Components
                                    ├─ Behavioral Baseline
                                    ├─ Risk Scorer
                                    └─ ZK Proof System
```

---

## 🚀 Which Files Do You Need to Modify?

### For Basic Configuration:
- ✏️ `.env` - Change ports, thresholds
- ✏️ `config/config.json` - Adjust system behavior

### For Development:
- ✏️ `src/python/*.py` - Add features, fix bugs
- ✏️ `src/powershell/*.ps1` - Modify monitoring

### Never Modify:
- ❌ `data/` contents - Auto-generated
- ❌ `.gitignore` - Unless adding new exclusions
- ❌ `LICENSE` - Legal document

---

## 📝 Quick Reference

**Want to...?**

✅ **Start PSEDS** → Run `python run_pseds.py`  
✅ **Test a component** → Run individual Python files  
✅ **Change settings** → Edit `.env` or `config.json`  
✅ **View logs** → Check `data/logs/`  
✅ **Add a user** → POST to `/baseline/create`  
✅ **Check risk** → POST to `/risk/assess`  
✅ **Generate challenge** → POST to `/zk/challenge/generate`  

---

## 🆘 Still Confused?

1. Read **QUICK_START.md** for step-by-step setup
2. Read **README.md** for complete documentation
3. Run components individually to understand them
4. Check the code comments - they're extensive!

**Remember:** You don't need to understand everything to use PSEDS. Just run `python run_pseds.py` and it works! 🎉
