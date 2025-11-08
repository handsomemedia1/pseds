"""
PSEDS API Server
Flask-based REST API server for PSEDS system coordination.
"""

import json
import os
from datetime import datetime
from pathlib import Path
from flask import Flask, request, jsonify, render_template_string
from flask_cors import CORS
from dotenv import load_dotenv
import sys
import io

# Import PSEDS components
import sys
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from behavioral_baseline import BehavioralBaseline
from risk_scorer import RiskScorer, RiskLevel
from zk_proof import ZKProofSystem

# Load environment variables
load_dotenv()

# Initialize Flask app
app = Flask(__name__)
CORS(app)

# Configure Flask
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
app.config['JSON_SORT_KEYS'] = False

# Initialize PSEDS components
baseline_engine = BehavioralBaseline(data_dir=os.getenv('DATA_DIR', './data') + '/baselines')
risk_scorer = RiskScorer()
zk_system = ZKProofSystem()

# Load configuration
config_path = Path('config.json')
if config_path.exists():
    with open(config_path) as f:
        system_config = json.load(f)
else:
    system_config = {}


# ============================================================================
# HEALTH & STATUS ENDPOINTS
# ============================================================================

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint."""
    data = {
        'status': 'healthy',
        'service': 'PSEDS API Server',
        'version': system_config.get('system', {}).get('version', '1.0.0'),
        'timestamp': datetime.now().isoformat()
    }
    
    accept = request.headers.get('Accept', '')
    if 'text/html' in accept:
        html = """
        <!DOCTYPE html>
        <html lang="en">
        <head>
            <meta charset="utf-8">
            <meta name="viewport" content="width=device-width, initial-scale=1">
            <title>PSEDS Health Check</title>
            <style>
                body {
                    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
                    line-height: 1.6;
                    max-width: 800px;
                    margin: 0 auto;
                    padding: 2rem;
                    background: #f5f5f5;
                }
                .container {
                    background: white;
                    padding: 2rem;
                    border-radius: 8px;
                    box-shadow: 0 2px 4px rgba(0,0,0,0.1);
                }
                h1 { color: #2c3e50; margin-top: 0; }
                .status {
                    display: inline-block;
                    padding: 0.5rem 1rem;
                    border-radius: 20px;
                    color: white;
                    font-weight: 500;
                    background: #27ae60;
                }
                .info { margin: 1rem 0; }
                .info span { color: #666; }
                .timestamp { color: #666; font-size: 0.9rem; }
                .nav {
                    margin-top: 2rem;
                    padding-top: 1rem;
                    border-top: 1px solid #eee;
                }
                .nav a {
                    color: #3498db;
                    text-decoration: none;
                    margin-right: 1rem;
                }
            </style>
        </head>
        <body>
            <div class="container">
                <h1>System Health</h1>
                <div class="status">{{ status | upper }}</div>
                <div class="info">
                    <p><span>Service:</span> {{ service }}</p>
                    <p><span>Version:</span> {{ version }}</p>
                </div>
                <p class="timestamp">Last Updated: {{ timestamp }}</p>
                <div class="nav">
                    <a href="/">Home</a>
                    <a href="/status">System Status</a>
                </div>
            </div>
        </body>
        </html>
        """
        return render_template_string(html, **data)

    return jsonify(data)


@app.route('/status', methods=['GET'])
def system_status():
    """Get system status and statistics."""
    data = {
        'system': {
            'name': system_config.get('system', {}).get('name', 'PSEDS'),
            'version': system_config.get('system', {}).get('version', '1.0.0'),
            'uptime': 'N/A'  # Would need to track actual uptime
        },
        'statistics': {
            'active_challenges': len(zk_system.active_challenges),
            'verification_history_size': len(zk_system.verification_history),
            'risk_assessments': len(risk_scorer.history)
        },
        'timestamp': datetime.now().isoformat()
    }
    
    accept = request.headers.get('Accept', '')
    if 'text/html' in accept:
        html = """
        <!DOCTYPE html>
        <html lang="en">
        <head>
            <meta charset="utf-8">
            <meta name="viewport" content="width=device-width, initial-scale=1">
            <title>PSEDS System Status</title>
            <style>
                body {
                    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
                    line-height: 1.6;
                    max-width: 800px;
                    margin: 0 auto;
                    padding: 2rem;
                    background: #f5f5f5;
                }
                .container {
                    background: white;
                    padding: 2rem;
                    border-radius: 8px;
                    box-shadow: 0 2px 4px rgba(0,0,0,0.1);
                }
                h1, h2 { color: #2c3e50; margin-top: 0; }
                .card {
                    background: #f8f9fa;
                    border-radius: 6px;
                    padding: 1.5rem;
                    margin: 1rem 0;
                    border-left: 4px solid #3498db;
                }
                .stat {
                    display: flex;
                    justify-content: space-between;
                    margin: 0.5rem 0;
                    padding: 0.5rem;
                    background: white;
                    border-radius: 4px;
                }
                .stat-label { color: #666; }
                .stat-value { font-weight: 500; }
                .system-info span { color: #666; }
                .timestamp { color: #666; font-size: 0.9rem; }
                .nav {
                    margin-top: 2rem;
                    padding-top: 1rem;
                    border-top: 1px solid #eee;
                }
                .nav a {
                    color: #3498db;
                    text-decoration: none;
                    margin-right: 1rem;
                }
            </style>
        </head>
        <body>
            <div class="container">
                <h1>System Status</h1>
                <div class="card system-info">
                    <p><span>System:</span> {{ system.name }}</p>
                    <p><span>Version:</span> {{ system.version }}</p>
                    <p><span>Uptime:</span> {{ system.uptime }}</p>
                </div>
                <h2>Statistics</h2>
                <div class="card">
                    <div class="stat">
                        <span class="stat-label">Active Challenges</span>
                        <span class="stat-value">{{ statistics.active_challenges }}</span>
                    </div>
                    <div class="stat">
                        <span class="stat-label">Verification History Size</span>
                        <span class="stat-value">{{ statistics.verification_history_size }}</span>
                    </div>
                    <div class="stat">
                        <span class="stat-label">Risk Assessments</span>
                        <span class="stat-value">{{ statistics.risk_assessments }}</span>
                    </div>
                </div>
                <p class="timestamp">Last Updated: {{ timestamp }}</p>
                <div class="nav">
                    <a href="/">Home</a>
                    <a href="/health">Health Check</a>
                </div>
            </div>
        </body>
        </html>
        """
        return render_template_string(html, **data)
    
    return jsonify(data)


@app.route('/', methods=['GET'])
def index():
    """Root index route with basic service info and available endpoints."""
    endpoints = [
        '/', '/health', '/status',
        '/baseline/create', '/baseline/update', '/baseline/<user_id>', '/baseline/deviation',
        '/risk/assess', '/risk/history', '/risk/trends',
        '/zk/challenge/generate', '/zk/challenge/verify', '/zk/history', '/zk/success-rate',
        '/evaluate'
    ]

    # Simple content negotiation: return an HTML landing page for browsers (Accept: text/html),
    # otherwise return JSON for API consumers.
    accept = request.headers.get('Accept', '')
    base = request.host_url.rstrip('/')
    if 'text/html' in accept:
        html = """
        <!DOCTYPE html>
        <html lang="en">
        <head>
            <meta charset="utf-8">
            <meta name="viewport" content="width=device-width, initial-scale=1">
            <title>PSEDS API Documentation</title>
            <style>
                body {
                    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
                    line-height: 1.6;
                    max-width: 1000px;
                    margin: 0 auto;
                    padding: 2rem;
                    background: #f5f5f5;
                }
                .container {
                    background: white;
                    padding: 2rem;
                    border-radius: 8px;
                    box-shadow: 0 2px 4px rgba(0,0,0,0.1);
                }
                h1 {
                    color: #2c3e50;
                    border-bottom: 2px solid #3498db;
                    padding-bottom: 0.5rem;
                }
                .status-badge {
                    display: inline-block;
                    padding: 0.25rem 0.75rem;
                    border-radius: 15px;
                    background: #27ae60;
                    color: white;
                    font-size: 0.9rem;
                }
                .endpoints {
                    list-style: none;
                    padding: 0;
                }
                .endpoint {
                    margin: 1rem 0;
                    padding: 1rem;
                    background: #f8f9fa;
                    border-radius: 4px;
                    border-left: 4px solid #3498db;
                }
                .endpoint a {
                    color: #2980b9;
                    text-decoration: none;
                    font-weight: 500;
                }
                .endpoint a:hover {
                    text-decoration: underline;
                }
                .header-links {
                    margin: 1rem 0;
                }
                .header-links a {
                    margin-right: 1rem;
                    color: #2980b9;
                    text-decoration: none;
                }
                .version {
                    font-size: 0.9rem;
                    color: #666;
                }
            </style>
        </head>
        <body>
            <div class="container">
                <h1>PSEDS API Server <span class="status-badge">Active</span></h1>
                <p class="version">Version: {{ version }}</p>
                <p>{{ description }}</p>
                
                <div class="header-links">
                    <a href="{{ base }}/health">Health Check</a>
                    <a href="{{ base }}/status">System Status</a>
                </div>
                
                <h2>Available Endpoints</h2>
                <ul class="endpoints">
                    {% for ep in endpoints %}
                    <li class="endpoint">
                        <a href="{{ base }}{{ ep|replace('<user_id>','sample_user') }}">{{ ep }}</a>
                    </li>
                    {% endfor %}
                </ul>
            </div>
        </body>
        </html>
        """

        return render_template_string(
            html,
            endpoints=endpoints,
            base=base,
            version=system_config.get('system', {}).get('version', '1.0.0'),
            description='Predictive Social Engineering Defense System API'
        )

    return jsonify({
        'service': system_config.get('system', {}).get('name', 'PSEDS API Server'),
        'version': system_config.get('system', {}).get('version', '1.0.0'),
        'description': 'Predictive Social Engineering Defense System API',
        'available_endpoints': endpoints,
        'health': {
            'url': f'{base}/health'
        }
    })


# ============================================================================
# BEHAVIORAL BASELINE ENDPOINTS
# ============================================================================

@app.route('/baseline/create', methods=['POST'])
def create_baseline():
    """
    Create a new behavioral baseline for a user.
    
    Expected JSON body:
    {
        "user_id": "string",
        "historical_data": [list of behavior events]
    }
    """
    try:
        data = request.get_json()
        
        if not data or 'user_id' not in data or 'historical_data' not in data:
            return jsonify({'error': 'Missing required fields: user_id, historical_data'}), 400
        
        user_id = data['user_id']
        historical_data = data['historical_data']
        
        baseline = baseline_engine.create_baseline(user_id, historical_data)
        
        return jsonify({
            'success': True,
            'message': 'Baseline created successfully',
            'baseline': baseline
        }), 201
        
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        return jsonify({'error': f'Internal server error: {str(e)}'}), 500


@app.route('/baseline/update', methods=['POST'])
def update_baseline():
    """
    Update existing baseline with new data.
    
    Expected JSON body:
    {
        "user_id": "string",
        "new_data": [list of new behavior events]
    }
    """
    try:
        data = request.get_json()
        
        if not data or 'user_id' not in data or 'new_data' not in data:
            return jsonify({'error': 'Missing required fields: user_id, new_data'}), 400
        
        user_id = data['user_id']
        new_data = data['new_data']
        
        baseline = baseline_engine.update_baseline(user_id, new_data)
        
        return jsonify({
            'success': True,
            'message': 'Baseline updated successfully',
            'baseline': baseline
        })
        
    except Exception as e:
        return jsonify({'error': f'Internal server error: {str(e)}'}), 500


@app.route('/baseline/<user_id>', methods=['GET'])
def get_baseline(user_id):
    """Get baseline for a specific user."""
    try:
        baseline = baseline_engine.get_user_profile(user_id)
        
        if not baseline:
            return jsonify({'error': 'Baseline not found for user'}), 404
        
        return jsonify({
            'success': True,
            'baseline': baseline
        })
        
    except Exception as e:
        return jsonify({'error': f'Internal server error: {str(e)}'}), 500


@app.route('/baseline/deviation', methods=['POST'])
def calculate_deviation():
    """
    Calculate deviation from baseline.
    
    Expected JSON body:
    {
        "user_id": "string",
        "current_behavior": {dict of current behavior metrics}
    }
    """
    try:
        data = request.get_json()
        
        if not data or 'user_id' not in data or 'current_behavior' not in data:
            return jsonify({'error': 'Missing required fields: user_id, current_behavior'}), 400
        
        user_id = data['user_id']
        current_behavior = data['current_behavior']
        
        deviation = baseline_engine.calculate_deviation(user_id, current_behavior)
        
        return jsonify({
            'success': True,
            'deviation': deviation
        })
        
    except Exception as e:
        return jsonify({'error': f'Internal server error: {str(e)}'}), 500


# ============================================================================
# RISK SCORING ENDPOINTS
# ============================================================================

@app.route('/risk/assess', methods=['POST'])
def assess_risk():
    """
    Perform comprehensive risk assessment.
    
    Expected JSON body:
    {
        "baseline_deviation": {dict},
        "psychological_state": {dict},
        "context": {dict},
        "trust_network": {dict}
    }
    """
    try:
        data = request.get_json()
        
        required_fields = ['baseline_deviation', 'psychological_state', 'context', 'trust_network']
        if not data or not all(field in data for field in required_fields):
            return jsonify({'error': f'Missing required fields: {", ".join(required_fields)}'}), 400
        
        risk_result = risk_scorer.calculate_risk_score(
            baseline_deviation=data['baseline_deviation'],
            psychological_state=data['psychological_state'],
            context=data['context'],
            trust_network=data['trust_network']
        )
        
        return jsonify({
            'success': True,
            'risk_assessment': risk_result
        })
        
    except Exception as e:
        return jsonify({'error': f'Internal server error: {str(e)}'}), 500


@app.route('/risk/history', methods=['GET'])
def get_risk_history():
    """Get risk assessment history."""
    try:
        limit = request.args.get('limit', 100, type=int)
        history = risk_scorer.get_risk_history(limit=limit)
        
        return jsonify({
            'success': True,
            'count': len(history),
            'history': history
        })
        
    except Exception as e:
        return jsonify({'error': f'Internal server error: {str(e)}'}), 500


@app.route('/risk/trends', methods=['GET'])
def get_risk_trends():
    """Analyze risk score trends."""
    try:
        window_size = request.args.get('window', 20, type=int)
        trends = risk_scorer.analyze_trends(window_size=window_size)
        
        return jsonify({
            'success': True,
            'trends': trends
        })
        
    except Exception as e:
        return jsonify({'error': f'Internal server error: {str(e)}'}), 500


# ============================================================================
# ZERO-KNOWLEDGE PROOF ENDPOINTS
# ============================================================================

@app.route('/zk/challenge/generate', methods=['POST'])
def generate_zk_challenge():
    """
    Generate a zero-knowledge proof challenge.
    
    Expected JSON body:
    {
        "user_id": "string",
        "challenge_type": "identity_verification|intent_confirmation|authority_chain",
        "difficulty": "low|medium|high",
        "timeout_seconds": int (optional)
    }
    """
    try:
        data = request.get_json()
        
        if not data or 'user_id' not in data:
            return jsonify({'error': 'Missing required field: user_id'}), 400
        
        user_id = data['user_id']
        challenge_type = data.get('challenge_type', 'identity_verification')
        difficulty = data.get('difficulty', 'medium')
        timeout_seconds = data.get('timeout_seconds', 60)
        
        challenge = zk_system.generate_challenge(
            user_id=user_id,
            challenge_type=challenge_type,
            difficulty=difficulty,
            timeout_seconds=timeout_seconds
        )
        
        return jsonify({
            'success': True,
            'challenge': challenge
        }), 201
        
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        return jsonify({'error': f'Internal server error: {str(e)}'}), 500


@app.route('/zk/challenge/verify', methods=['POST'])
def verify_zk_proof():
    """
    Verify a zero-knowledge proof response.
    
    Expected JSON body:
    {
        "challenge_id": "string",
        "response": "string",
        "witness": "string" (optional)
    }
    """
    try:
        data = request.get_json()
        
        if not data or 'challenge_id' not in data or 'response' not in data:
            return jsonify({'error': 'Missing required fields: challenge_id, response'}), 400
        
        challenge_id = data['challenge_id']
        response = data['response']
        witness = data.get('witness')
        
        result = zk_system.verify_proof(challenge_id, response, witness)
        
        status_code = 200 if result.get('success') else 401
        
        return jsonify(result), status_code
        
    except Exception as e:
        return jsonify({'error': f'Internal server error: {str(e)}'}), 500


@app.route('/zk/challenge/<challenge_id>/status', methods=['GET'])
def get_challenge_status(challenge_id):
    """Get status of a specific challenge."""
    try:
        status = zk_system.get_challenge_status(challenge_id)
        
        if not status:
            return jsonify({'error': 'Challenge not found'}), 404
        
        return jsonify({
            'success': True,
            'status': status
        })
        
    except Exception as e:
        return jsonify({'error': f'Internal server error: {str(e)}'}), 500


@app.route('/zk/challenge/<challenge_id>/revoke', methods=['DELETE'])
def revoke_challenge(challenge_id):
    """Revoke a challenge."""
    try:
        success = zk_system.revoke_challenge(challenge_id)
        
        if not success:
            return jsonify({'error': 'Challenge not found'}), 404
        
        return jsonify({
            'success': True,
            'message': 'Challenge revoked successfully'
        })
        
    except Exception as e:
        return jsonify({'error': f'Internal server error: {str(e)}'}), 500


@app.route('/zk/history', methods=['GET'])
def get_verification_history():
    """Get verification history."""
    try:
        user_id = request.args.get('user_id')
        limit = request.args.get('limit', 100, type=int)
        
        history = zk_system.get_verification_history(user_id=user_id, limit=limit)
        
        return jsonify({
            'success': True,
            'count': len(history),
            'history': history
        })
        
    except Exception as e:
        return jsonify({'error': f'Internal server error: {str(e)}'}), 500


@app.route('/zk/success-rate', methods=['GET'])
def get_success_rate():
    """Get verification success rate."""
    try:
        user_id = request.args.get('user_id')
        stats = zk_system.get_success_rate(user_id=user_id)
        
        return jsonify({
            'success': True,
            'statistics': stats
        })
        
    except Exception as e:
        return jsonify({'error': f'Internal server error: {str(e)}'}), 500


# ============================================================================
# INTEGRATED WORKFLOW ENDPOINTS
# ============================================================================

@app.route('/evaluate', methods=['POST'])
def evaluate_action():
    """
    Comprehensive evaluation of a user action.
    Combines baseline analysis, risk scoring, and optional ZK verification.
    
    Expected JSON body:
    {
        "user_id": "string",
        "action": "string",
        "current_behavior": {dict},
        "context": {dict}
    }
    """
    try:
        data = request.get_json()
        
        if not data or 'user_id' not in data or 'action' not in data:
            return jsonify({'error': 'Missing required fields: user_id, action'}), 400
        
        user_id = data['user_id']
        current_behavior = data.get('current_behavior', {})
        context = data.get('context', {})
        
        # Step 1: Calculate behavioral deviation
        deviation = baseline_engine.calculate_deviation(user_id, current_behavior)
        
        # Step 2: Assess risk
        risk_result = risk_scorer.calculate_risk_score(
            baseline_deviation=deviation,
            psychological_state=context.get('psychological_state', {}),
            context=context,
            trust_network=context.get('trust_network', {})
        )
        
        # Step 3: Determine action based on risk level
        risk_level = RiskLevel[risk_result['risk_level']]
        response = {
            'user_id': user_id,
            'action': data['action'],
            'timestamp': datetime.now().isoformat(),
            'deviation': deviation,
            'risk_assessment': risk_result,
            'decision': None,
            'challenge': None
        }
        
        if risk_level == RiskLevel.LOW:
            response['decision'] = {
                'action': 'ALLOW',
                'message': 'Action approved - risk level acceptable',
                'requires_verification': False
            }
            
        elif risk_level == RiskLevel.MEDIUM:
            response['decision'] = {
                'action': 'PROMPT',
                'message': 'Please verify your identity through alternate channel',
                'requires_verification': True,
                'verification_type': 'passive'
            }
            
        elif risk_level == RiskLevel.HIGH:
            # Generate ZK challenge
            challenge = zk_system.generate_challenge(
                user_id=user_id,
                challenge_type='identity_verification',
                difficulty='medium'
            )
            response['challenge'] = challenge
            response['decision'] = {
                'action': 'CHALLENGE',
                'message': 'Active verification required',
                'requires_verification': True,
                'verification_type': 'active'
            }
            
        else:  # CRITICAL
            response['decision'] = {
                'action': 'BLOCK',
                'message': 'Action blocked due to critical risk level',
                'requires_verification': False,
                'alert_security': True
            }
        
        return jsonify({
            'success': True,
            'evaluation': response
        })
        
    except Exception as e:
        return jsonify({'error': f'Internal server error: {str(e)}'}), 500


# ============================================================================
# ERROR HANDLERS
# ============================================================================

@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Endpoint not found'}), 404


@app.errorhandler(500)
def internal_error(error):
    return jsonify({'error': 'Internal server error'}), 500


# ============================================================================
# MAIN
# ============================================================================

if __name__ == '__main__':
    host = os.getenv('FLASK_HOST', '127.0.0.1')
    port = int(os.getenv('FLASK_PORT', 5000))
    debug = os.getenv('FLASK_DEBUG', 'False').lower() == 'true'
    
    # Ensure stdout/stderr can handle Unicode box-drawing characters on Windows consoles
    try:
        if hasattr(sys.stdout, 'reconfigure'):
            sys.stdout.reconfigure(encoding='utf-8', errors='replace')
            sys.stderr.reconfigure(encoding='utf-8', errors='replace')
        else:
            sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
            sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')
    except Exception:
        # If reconfiguration fails, continue; prints may replace unsupported characters
        pass

    print(f"""
    ╔═══════════════════════════════════════════════════════════╗
    ║  PSEDS API Server                                         ║
    ║  Predictive Social Engineering Defense System             ║
    ╠═══════════════════════════════════════════════════════════╣
    ║  Server: http://{host}:{port}                    ║
    ║  Status: http://{host}:{port}/status              ║
    ║  Health: http://{host}:{port}/health              ║
    ╚═══════════════════════════════════════════════════════════╝
    """)
    
    # Cleanup expired challenges periodically
    zk_system.cleanup_expired_challenges()
    
    # When started from an orchestrator subprocess, Flask's reloader (used when debug=True)
    # will spawn a child process and cause the parent process to exit. That makes the
    # orchestrator think the API server failed to start. Disable the reloader so the
    # process started here remains the long-running server process.
    app.run(host=host, port=port, debug=debug, use_reloader=False)
