"""
Behavioral Baseline Engine
Creates and maintains personalized behavioral profiles for each user.
"""

import json
import os
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import numpy as np
import pandas as pd
from pathlib import Path


class BehavioralBaseline:
    """
    Manages behavioral baselines for users by tracking patterns and building profiles.
    """
    
    def __init__(self, data_dir: str = "./data/baselines"):
        """
        Initialize the Behavioral Baseline Engine.
        
        Args:
            data_dir: Directory to store baseline data
        """
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.baselines = {}
        
    def load_baseline(self, user_id: str) -> Optional[Dict]:
        """
        Load existing baseline for a user.
        
        Args:
            user_id: Unique user identifier
            
        Returns:
            User baseline dictionary or None
        """
        baseline_file = self.data_dir / f"{user_id}_baseline.json"
        if baseline_file.exists():
            with open(baseline_file, 'r') as f:
                return json.load(f)
        return None
    
    def save_baseline(self, user_id: str, baseline: Dict):
        """
        Save baseline for a user.
        
        Args:
            user_id: Unique user identifier
            baseline: Baseline dictionary to save
        """
        baseline_file = self.data_dir / f"{user_id}_baseline.json"
        with open(baseline_file, 'w') as f:
            json.dump(baseline, f, indent=2, default=str)
    
    def create_baseline(self, user_id: str, historical_data: List[Dict]) -> Dict:
        """
        Create a new behavioral baseline from historical data.
        
        Args:
            user_id: Unique user identifier
            historical_data: List of historical behavior events
            
        Returns:
            Computed baseline profile
        """
        if len(historical_data) < 50:
            raise ValueError(f"Insufficient data for baseline. Need at least 50 events, got {len(historical_data)}")
        
        df = pd.DataFrame(historical_data)
        
        # Convert timestamps
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        df['hour'] = df['timestamp'].dt.hour
        df['day_of_week'] = df['timestamp'].dt.dayofweek
        
        baseline = {
            "user_id": user_id,
            "created_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat(),
            "data_points": len(historical_data),
            
            # Communication patterns
            "communication": self._analyze_communication(df),
            
            # Response time patterns
            "response_time": self._analyze_response_time(df),
            
            # Active hours and work patterns
            "temporal": self._analyze_temporal_patterns(df),
            
            # Trust network
            "trust_network": self._analyze_trust_network(df),
            
            # Cognitive load indicators
            "cognitive_load": self._analyze_cognitive_load(df),
            
            # System usage patterns
            "system_usage": self._analyze_system_usage(df)
        }
        
        self.baselines[user_id] = baseline
        self.save_baseline(user_id, baseline)
        
        return baseline
    
    def _analyze_communication(self, df: pd.DataFrame) -> Dict:
        """Analyze communication patterns."""
        if 'communication_type' not in df.columns:
            return {}
            
        return {
            "frequency_mean": float(df.groupby(df['timestamp'].dt.date).size().mean()),
            "frequency_std": float(df.groupby(df['timestamp'].dt.date).size().std()),
            "preferred_channels": df['communication_type'].value_counts().head(3).to_dict(),
            "peak_hours": df.groupby('hour').size().nlargest(3).index.tolist()
        }
    
    def _analyze_response_time(self, df: pd.DataFrame) -> Dict:
        """Analyze response time patterns."""
        if 'response_time_seconds' not in df.columns:
            return {}
            
        response_times = df['response_time_seconds'].dropna()
        
        return {
            "mean": float(response_times.mean()),
            "std": float(response_times.std()),
            "median": float(response_times.median()),
            "percentile_25": float(response_times.quantile(0.25)),
            "percentile_75": float(response_times.quantile(0.75)),
            "percentile_95": float(response_times.quantile(0.95))
        }
    
    def _analyze_temporal_patterns(self, df: pd.DataFrame) -> Dict:
        """Analyze temporal behavior patterns."""
        return {
            "active_hours": {
                "start": int(df['hour'].mode().iloc[0] - 1 if not df['hour'].mode().empty else 9),
                "end": int(df['hour'].mode().iloc[0] + 8 if not df['hour'].mode().empty else 17),
                "peak": int(df['hour'].mode().iloc[0] if not df['hour'].mode().empty else 14)
            },
            "active_days": df['day_of_week'].value_counts().head(5).index.tolist(),
            "weekend_activity": float(df[df['day_of_week'] >= 5].shape[0] / len(df) * 100)
        }
    
    def _analyze_trust_network(self, df: pd.DataFrame) -> Dict:
        """Analyze trust network patterns."""
        if 'contact' not in df.columns:
            return {"size": 0, "frequent_contacts": []}
            
        contacts = df['contact'].value_counts()
        
        return {
            "size": int(contacts.shape[0]),
            "frequent_contacts": contacts.head(10).index.tolist(),
            "interaction_frequency": {
                str(k): int(v) for k, v in contacts.head(10).items()
            }
        }
    
    def _analyze_cognitive_load(self, df: pd.DataFrame) -> Dict:
        """Analyze cognitive load indicators."""
        cognitive_indicators = {}
        
        if 'active_windows' in df.columns:
            cognitive_indicators['avg_active_windows'] = float(df['active_windows'].mean())
            
        if 'cpu_usage' in df.columns:
            cognitive_indicators['avg_cpu_usage'] = float(df['cpu_usage'].mean())
            
        if 'task_switches_per_hour' in df.columns:
            cognitive_indicators['avg_task_switches'] = float(df['task_switches_per_hour'].mean())
            
        return cognitive_indicators
    
    def _analyze_system_usage(self, df: pd.DataFrame) -> Dict:
        """Analyze system usage patterns."""
        usage_patterns = {}
        
        if 'application' in df.columns:
            usage_patterns['frequent_apps'] = df['application'].value_counts().head(5).to_dict()
            
        if 'file_access' in df.columns:
            usage_patterns['file_access_rate'] = float(df[df['file_access'] == True].shape[0] / len(df))
            
        return usage_patterns
    
    def update_baseline(self, user_id: str, new_data: List[Dict]) -> Dict:
        """
        Update existing baseline with new data using exponential moving average.
        
        Args:
            user_id: Unique user identifier
            new_data: New behavioral data points
            
        Returns:
            Updated baseline profile
        """
        baseline = self.load_baseline(user_id)
        
        if not baseline:
            return self.create_baseline(user_id, new_data)
        
        # Use exponential moving average with alpha = 0.3 for smoothing
        alpha = 0.3
        
        # Update with new data
        new_baseline = self.create_baseline(user_id, new_data)
        
        # Merge baselines using EMA
        for key in ['communication', 'response_time', 'cognitive_load']:
            if key in baseline and key in new_baseline:
                for metric, value in new_baseline[key].items():
                    if isinstance(value, (int, float)) and metric in baseline[key]:
                        baseline[key][metric] = alpha * value + (1 - alpha) * baseline[key][metric]
        
        baseline['updated_at'] = datetime.now().isoformat()
        baseline['data_points'] += len(new_data)
        
        self.save_baseline(user_id, baseline)
        self.baselines[user_id] = baseline
        
        return baseline
    
    def calculate_deviation(self, user_id: str, current_behavior: Dict) -> Dict:
        """
        Calculate deviation of current behavior from baseline.
        
        Args:
            user_id: Unique user identifier
            current_behavior: Current behavior metrics
            
        Returns:
            Deviation scores by category
        """
        baseline = self.baselines.get(user_id) or self.load_baseline(user_id)
        
        if not baseline:
            return {"error": "No baseline found for user"}
        
        deviations = {}
        
        # Response time deviation
        if 'response_time' in current_behavior and 'response_time' in baseline:
            current_rt = current_behavior['response_time']
            baseline_mean = baseline['response_time'].get('mean', 0)
            baseline_std = baseline['response_time'].get('std', 1)
            
            if baseline_std > 0:
                deviations['response_time'] = abs(current_rt - baseline_mean) / baseline_std
            else:
                deviations['response_time'] = 0.0
        
        # Hour deviation (temporal)
        if 'hour' in current_behavior and 'temporal' in baseline:
            current_hour = current_behavior['hour']
            active_start = baseline['temporal']['active_hours']['start']
            active_end = baseline['temporal']['active_hours']['end']
            
            if active_start <= current_hour <= active_end:
                deviations['temporal'] = 0.0
            else:
                # Calculate hours outside normal range
                if current_hour < active_start:
                    hours_off = active_start - current_hour
                else:
                    hours_off = current_hour - active_end
                deviations['temporal'] = min(hours_off / 12.0, 1.0)  # Normalize to 0-1
        
        # Cognitive load deviation
        if 'active_windows' in current_behavior and 'cognitive_load' in baseline:
            current_windows = current_behavior['active_windows']
            baseline_windows = baseline['cognitive_load'].get('avg_active_windows', 5)
            
            deviations['cognitive_load'] = abs(current_windows - baseline_windows) / max(baseline_windows, 1)
        
        # Overall deviation (weighted average)
        if deviations:
            deviations['overall'] = np.mean(list(deviations.values()))
        
        return deviations
    
    def get_user_profile(self, user_id: str) -> Optional[Dict]:
        """
        Get complete user profile including baseline and metadata.
        
        Args:
            user_id: Unique user identifier
            
        Returns:
            User profile dictionary
        """
        baseline = self.baselines.get(user_id) or self.load_baseline(user_id)
        return baseline


if __name__ == "__main__":
    # Example usage
    baseline_engine = BehavioralBaseline()
    
    # Sample historical data
    sample_data = [
        {
            "timestamp": datetime.now() - timedelta(days=i, hours=h),
            "communication_type": "email" if i % 2 == 0 else "slack",
            "response_time_seconds": 300 + np.random.randint(-100, 100),
            "contact": f"user_{i % 5}",
            "active_windows": 3 + np.random.randint(-1, 2),
            "cpu_usage": 45 + np.random.randint(-10, 10),
            "application": ["Chrome", "Slack", "VSCode", "Terminal"][i % 4]
        }
        for i in range(30) for h in range(8, 18)
    ]
    
    # Create baseline
    baseline = baseline_engine.create_baseline("user_001", sample_data)
    print("Baseline created:", json.dumps(baseline, indent=2, default=str))
    
    # Calculate deviation
    current = {
        "response_time": 500,
        "hour": 23,
        "active_windows": 8
    }
    
    deviation = baseline_engine.calculate_deviation("user_001", current)
    print("\nDeviation scores:", json.dumps(deviation, indent=2))
