# PSEDS Quick Start Guide

Get PSEDS up and running in 5 minutes!

## 📦 Step 1: Install Dependencies

Open Command Prompt or PowerShell in your PSEDS directory and run:

```bash
pip install -r requirements.txt
```

This will install all required Python packages:
- Flask (API server)
- pandas & numpy (data processing)
- scikit-learn (machine learning)
- py-ecc (zero-knowledge proofs)
- And more...

## 🔧 Step 2: Configure Environment

Create your `.env` file from the template:

```bash
copy .env.example .env
```

The default settings should work fine for testing. You can edit `.env` later if needed.

## 🚀 Step 3: Run PSEDS

Simply run:

```bash
python run_pseds.py
```

You should see:
```
╔═══════════════════════════════════════════════════════════════════════╗
║                                                                       ║
║  PSEDS - Predictive Social Engineering Defense System                ║
║                                                                       ║
╚═══════════════════════════════════════════════════════════════════════╝

Checking dependencies...
  ✓ flask
  ✓ pandas
  ...

Starting PSEDS Components
═══════════════════════════════════════════════════════════════

Starting API Server...
✓ API Server started (PID: 12345)

Starting PowerShell Monitor...
✓ PowerShell Monitor started (PID: 12346)

Starting Security Analyzer...
✓ Security Analyzer started (PID: 12347)

═══════════════════════════════════════════════════════════════
PSEDS is now running!
═══════════════════════════════════════════════════════════════

Active Components:
  ● API Server
  ● PowerShell Monitor
  ● Security Analyzer

Access Points:
  API Server: http://127.0.0.1:5000
  Health Check: http://127.0.0.1:5000/health
  System Status: http://127.0.0.1:5000/status

Press Ctrl+C to stop PSEDS
```

## ✅ Step 4: Verify It's Working

Open a new browser window or use curl/Postman:

**Health Check:**
```
http://127.0.0.1:5000/health
```

You should see:
```json
{
  "status": "healthy",
  "service": "PSEDS API Server",
  "version": "1.0.0",
  "timestamp": "2024-11-04T10:30:00"
}
```

**System Status:**
```
http://127.0.0.1:5000/status
```

## 🧪 Step 5: Test the System

### Test 1: Create a Behavioral Baseline

```bash
curl -X POST http://127.0.0.1:5000/baseline/create \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "test_user",
    "historical_data": [
      {
        "timestamp": "2024-11-04T09:00:00",
        "response_time_seconds": 300,
        "communication_type": "email",
        "hour": 9
      },
      ...  # Add more data points (need at least 50)
    ]
  }'
```

### Test 2: Assess Risk

```bash
curl -X POST http://127.0.0.1:5000/risk/assess \
  -H "Content-Type: application/json" \
  -d '{
    "baseline_deviation": {"overall": 0.5},
    "psychological_state": {"stress_level": 30},
    "context": {"hour": 14, "location": "office"},
    "trust_network": {"contact_known": true}
  }'
```

### Test 3: Generate ZK Challenge

```bash
curl -X POST http://127.0.0.1:5000/zk/challenge/generate \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "test_user",
    "challenge_type": "identity_verification",
    "difficulty": "low"
  }'
```

## 🔍 Monitoring

### View Logs

**Behavior Logs:**
```
C:\Users\lenovo\OneDrive\Desktop\PSEDS\data\logs\behavior_log.json
```

**Security Alerts:**
```
C:\Users\lenovo\OneDrive\Desktop\PSEDS\data\logs\security_alerts.json
```

**API Logs:**
Check console output where you ran `python run_pseds.py`

### Watch in Real-Time

The PowerShell monitors will display real-time activity in their console windows:

**Behavior Monitor** shows:
- Active applications
- CPU and memory usage
- Cognitive load score
- Network connections

**Security Analyzer** shows:
- Security alerts
- Suspicious activities
- Device trust status
- Privilege escalation attempts

## 🛑 Stopping PSEDS

Press `Ctrl+C` in the terminal where you ran `run_pseds.py`

PSEDS will gracefully shut down all components.

## 🐛 Troubleshooting

### Port 5000 already in use?
```bash
# Change the port in .env file
FLASK_PORT=5001
```

### PowerShell scripts won't run?
```powershell
# Run PowerShell as Administrator
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### Missing Python packages?
```bash
# Reinstall everything
pip install -r requirements.txt --force-reinstall
```

### API not responding?
1. Check if it's actually running: Look for "API Server started" message
2. Check firewall settings
3. Try accessing from browser: http://localhost:5000/health
4. Check console for error messages

## 📚 Next Steps

1. **Read the full README.md** for detailed documentation
2. **Explore the API endpoints** using the examples in README.md
3. **Customize config.json** for your specific needs
4. **Set up baselines** for your actual users
5. **Integrate with your existing systems**

## 💡 Tips

- Run PSEDS on startup to continuously monitor behavior
- Adjust monitoring intervals based on your needs
- Fine-tune risk thresholds in `config.json`
- Set up email alerts in `.env` for critical events
- Backup your baselines regularly from `data/baselines/`

## 🎯 What's Next?

Now that PSEDS is running:

1. Let it collect baseline data for a few days
2. Monitor the risk scores and adjust thresholds
3. Test ZK verification with your users
4. Integrate with your authentication system
5. Review security alerts daily

---

**Need Help?** Check the full README.md or open an issue on GitHub!
