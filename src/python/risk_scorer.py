"""
Risk Scorer
Calculates real-time risk scores based on multiple dimensions.
"""

import json
import numpy as np
from datetime import datetime
from typing import Dict, List, Optional, Tuple
from enum import Enum


class RiskLevel(Enum):
    """Risk level classifications."""
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"


class RiskScorer:
    """
    Multi-dimensional risk assessment engine that evaluates social engineering risk
    based on behavioral deviations, psychological state, context, and trust networks.
    """
    
    def __init__(self, config: Optional[Dict] = None):
        """
        Initialize the Risk Scorer.
        
        Args:
            config: Configuration dictionary with weights and thresholds
        """
        self.config = config or self._default_config()
        self.weights = self.config['weights']
        self.thresholds = self.config['thresholds']
        self.history = []
        
    def _default_config(self) -> Dict:
        """Default configuration for risk scoring."""
        return {
            'weights': {
                'baseline_deviation': 0.30,
                'psychological_state': 0.25,
                'context_alignment': 0.25,
                'trust_network': 0.20
            },
            'thresholds': {
                'low': 30,
                'medium': 60,
                'high': 85,
                'critical': 95
            },
            'adaptive_learning': True
        }
    
    def calculate_risk_score(
        self,
        baseline_deviation: Dict,
        psychological_state: Dict,
        context: Dict,
        trust_network: Dict
    ) -> Dict:
        """
        Calculate comprehensive risk score from multiple dimensions.
        
        Args:
            baseline_deviation: Behavioral deviation metrics
            psychological_state: Current psychological indicators
            context: Contextual information (time, location, etc.)
            trust_network: Trust network analysis
            
        Returns:
            Risk assessment with overall score and breakdown
        """
        # Calculate component scores (0-100 scale)
        scores = {
            'baseline_deviation': self._score_baseline_deviation(baseline_deviation),
            'psychological_state': self._score_psychological_state(psychological_state),
            'context_alignment': self._score_context_alignment(context),
            'trust_network': self._score_trust_network(trust_network)
        }
        
        # Calculate weighted overall score
        overall_score = sum(
            scores[component] * self.weights[component]
            for component in scores.keys()
        ) * 100  # Scale to 0-100
        
        # Determine risk level
        risk_level = self._determine_risk_level(overall_score)
        
        # Generate recommendation
        recommendation = self._generate_recommendation(risk_level, scores)
        
        # Build comprehensive result
        result = {
            'timestamp': datetime.now().isoformat(),
            'overall_score': round(overall_score, 2),
            'risk_level': risk_level.value,
            'component_scores': {k: round(v * 100, 2) for k, v in scores.items()},
            'weights': self.weights,
            'recommendation': recommendation,
            'confidence': self._calculate_confidence(scores)
        }
        
        # Store in history for adaptive learning
        self.history.append(result)
        
        return result
    
    def _score_baseline_deviation(self, deviation: Dict) -> float:
        """
        Score baseline deviation (0.0 - 1.0).
        
        Higher deviation = higher risk
        """
        if not deviation or 'overall' not in deviation:
            return 0.5  # Neutral score if no data
        
        overall_deviation = deviation.get('overall', 0.0)
        
        # Normalize using sigmoid function
        # Deviations > 2 standard deviations are highly suspicious
        normalized_score = 1 / (1 + np.exp(-3 * (overall_deviation - 0.5)))
        
        return float(normalized_score)
    
    def _score_psychological_state(self, psych_state: Dict) -> float:
        """
        Score psychological vulnerability (0.0 - 1.0).
        
        Consider stress, cognitive load, emotional state
        """
        if not psych_state:
            return 0.3  # Low baseline risk
        
        risk_factors = []
        
        # Stress level (0-100)
        stress = psych_state.get('stress_level', 30)
        risk_factors.append(stress / 100.0)
        
        # Cognitive load (0-100)
        cognitive_load = psych_state.get('cognitive_load', 40)
        risk_factors.append(cognitive_load / 100.0)
        
        # Time pressure (boolean or 0-1)
        time_pressure = psych_state.get('time_pressure', 0)
        if isinstance(time_pressure, bool):
            time_pressure = 0.7 if time_pressure else 0.0
        risk_factors.append(time_pressure)
        
        # Fatigue level (0-100)
        fatigue = psych_state.get('fatigue_level', 20)
        risk_factors.append(fatigue / 100.0)
        
        # Emotional state multiplier
        emotion = psych_state.get('emotional_state', 'neutral')
        emotion_multiplier = {
            'anxious': 1.3,
            'stressed': 1.2,
            'frustrated': 1.1,
            'neutral': 1.0,
            'calm': 0.8,
            'focused': 0.7
        }.get(emotion, 1.0)
        
        # Calculate weighted average
        base_score = np.mean(risk_factors)
        final_score = min(base_score * emotion_multiplier, 1.0)
        
        return float(final_score)
    
    def _score_context_alignment(self, context: Dict) -> float:
        """
        Score context anomalies (0.0 - 1.0).
        
        Lower alignment = higher risk
        """
        if not context:
            return 0.5
        
        anomaly_score = 0.0
        factors = []
        
        # Temporal context
        hour = context.get('hour', 12)
        is_work_hours = 8 <= hour <= 18
        if not is_work_hours:
            factors.append(0.7)  # Higher risk outside work hours
        else:
            factors.append(0.2)
        
        # Location context
        location = context.get('location', 'office')
        location_risk = {
            'office': 0.1,
            'home': 0.2,
            'public': 0.6,
            'unknown': 0.8
        }.get(location, 0.5)
        factors.append(location_risk)
        
        # Device context
        device_trusted = context.get('device_trusted', True)
        factors.append(0.1 if device_trusted else 0.8)
        
        # Network context
        network_trusted = context.get('network_trusted', True)
        factors.append(0.1 if network_trusted else 0.7)
        
        # Request urgency (suspicious if extremely urgent)
        urgency = context.get('urgency_level', 'normal')
        urgency_risk = {
            'low': 0.1,
            'normal': 0.2,
            'high': 0.5,
            'critical': 0.8
        }.get(urgency, 0.3)
        factors.append(urgency_risk)
        
        anomaly_score = np.mean(factors)
        return float(anomaly_score)
    
    def _score_trust_network(self, trust_network: Dict) -> float:
        """
        Score trust network anomalies (0.0 - 1.0).
        
        Unknown contacts or unusual patterns = higher risk
        """
        if not trust_network:
            return 0.6  # Higher baseline risk without trust data
        
        risk_factors = []
        
        # Contact familiarity
        contact_known = trust_network.get('contact_known', False)
        if contact_known:
            # Check interaction frequency
            interaction_count = trust_network.get('interaction_count', 0)
            if interaction_count > 50:
                risk_factors.append(0.1)  # Very familiar
            elif interaction_count > 10:
                risk_factors.append(0.3)  # Somewhat familiar
            else:
                risk_factors.append(0.5)  # Barely familiar
        else:
            risk_factors.append(0.9)  # Unknown contact
        
        # Authority claim validation
        claims_authority = trust_network.get('claims_authority', False)
        authority_verified = trust_network.get('authority_verified', False)
        
        if claims_authority and not authority_verified:
            risk_factors.append(0.9)  # High risk: unverified authority
        elif claims_authority and authority_verified:
            risk_factors.append(0.2)  # Lower risk: verified authority
        else:
            risk_factors.append(0.3)  # No authority claim
        
        # Communication channel consistency
        channel_consistent = trust_network.get('channel_consistent', True)
        risk_factors.append(0.2 if channel_consistent else 0.7)
        
        # Sender reputation (if available)
        sender_reputation = trust_network.get('sender_reputation', 0.5)
        risk_factors.append(1.0 - sender_reputation)
        
        return float(np.mean(risk_factors))
    
    def _determine_risk_level(self, score: float) -> RiskLevel:
        """Determine risk level from overall score."""
        if score >= self.thresholds['critical']:
            return RiskLevel.CRITICAL
        elif score >= self.thresholds['high']:
            return RiskLevel.HIGH
        elif score >= self.thresholds['medium']:
            return RiskLevel.MEDIUM
        else:
            return RiskLevel.LOW
    
    def _generate_recommendation(self, risk_level: RiskLevel, scores: Dict) -> str:
        """Generate actionable recommendation based on risk assessment."""
        recommendations = {
            RiskLevel.LOW: "Continue with silent monitoring. No action required.",
            RiskLevel.MEDIUM: "Passive verification recommended. User should verify sender identity through alternate channel.",
            RiskLevel.HIGH: "Active verification required. Challenge user with zero-knowledge proof before proceeding.",
            RiskLevel.CRITICAL: "BLOCK ACTION IMMEDIATELY. Freeze activity and alert security team."
        }
        
        base_recommendation = recommendations[risk_level]
        
        # Add specific concerns based on highest scoring components
        max_component = max(scores.items(), key=lambda x: x[1])
        
        if max_component[1] > 0.7:
            concerns = {
                'baseline_deviation': "Behavior significantly deviates from established patterns.",
                'psychological_state': "User may be in vulnerable psychological state.",
                'context_alignment': "Context shows multiple anomalies.",
                'trust_network': "Trust network validation failed or sender unknown."
            }
            base_recommendation += f" CONCERN: {concerns.get(max_component[0], '')}"
        
        return base_recommendation
    
    def _calculate_confidence(self, scores: Dict) -> float:
        """
        Calculate confidence in the risk assessment.
        
        Higher variance in component scores = lower confidence
        """
        score_values = list(scores.values())
        variance = np.var(score_values)
        
        # Inverse relationship: low variance = high confidence
        # Using sigmoid to normalize to 0-1 range
        confidence = 1 / (1 + variance * 5)
        
        return round(float(confidence), 2)
    
    def get_risk_history(self, limit: int = 100) -> List[Dict]:
        """
        Get recent risk assessment history.
        
        Args:
            limit: Maximum number of records to return
            
        Returns:
            List of recent risk assessments
        """
        return self.history[-limit:]
    
    def update_thresholds(self, new_thresholds: Dict):
        """
        Update risk thresholds (for adaptive learning).
        
        Args:
            new_thresholds: New threshold values
        """
        self.thresholds.update(new_thresholds)
        self.config['thresholds'] = self.thresholds
    
    def analyze_trends(self, window_size: int = 20) -> Dict:
        """
        Analyze risk score trends over recent history.
        
        Args:
            window_size: Number of recent assessments to analyze
            
        Returns:
            Trend analysis
        """
        if len(self.history) < window_size:
            return {"error": "Insufficient history for trend analysis"}
        
        recent = self.history[-window_size:]
        scores = [r['overall_score'] for r in recent]
        
        return {
            'mean_score': round(np.mean(scores), 2),
            'std_deviation': round(np.std(scores), 2),
            'min_score': round(min(scores), 2),
            'max_score': round(max(scores), 2),
            'trend': 'increasing' if scores[-1] > scores[0] else 'decreasing',
            'volatility': 'high' if np.std(scores) > 15 else 'low'
        }


if __name__ == "__main__":
    # Example usage
    scorer = RiskScorer()
    
    # Test scenario 1: Low risk
    result1 = scorer.calculate_risk_score(
        baseline_deviation={'overall': 0.2},
        psychological_state={'stress_level': 20, 'cognitive_load': 30},
        context={'hour': 14, 'location': 'office', 'device_trusted': True},
        trust_network={'contact_known': True, 'interaction_count': 100}
    )
    
    print("=== LOW RISK SCENARIO ===")
    print(json.dumps(result1, indent=2))
    
    # Test scenario 2: High risk
    result2 = scorer.calculate_risk_score(
        baseline_deviation={'overall': 2.5},
        psychological_state={'stress_level': 80, 'cognitive_load': 90, 'time_pressure': True},
        context={'hour': 23, 'location': 'unknown', 'device_trusted': False, 'urgency_level': 'critical'},
        trust_network={'contact_known': False, 'claims_authority': True, 'authority_verified': False}
    )
    
    print("\n=== HIGH RISK SCENARIO ===")
    print(json.dumps(result2, indent=2))
    
    # Trend analysis
    print("\n=== TREND ANALYSIS ===")
    trends = scorer.analyze_trends(window_size=2)
    print(json.dumps(trends, indent=2))
