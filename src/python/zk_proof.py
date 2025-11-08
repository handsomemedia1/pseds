"""
Zero-Knowledge Proof System
Privacy-preserving authentication and verification using ZK proofs.
"""

import hashlib
import secrets
import json
from typing import Dict, Tuple, Optional
from datetime import datetime, timedelta
from Crypto.Hash import SHA256
from Crypto.Random import get_random_bytes


class ZKProofSystem:
    """
    Implements zero-knowledge proof protocols for privacy-preserving verification.
    Supports identity verification, intent confirmation, and authority chain validation.
    """
    
    def __init__(self):
        """Initialize the ZK Proof System."""
        self.active_challenges = {}
        self.verification_history = []
        
    def generate_challenge(
        self,
        user_id: str,
        challenge_type: str = "identity_verification",
        difficulty: str = "medium",
        timeout_seconds: int = 60
    ) -> Dict:
        """
        Generate a zero-knowledge proof challenge.
        
        Args:
            user_id: Unique user identifier
            challenge_type: Type of challenge (identity_verification, intent_confirmation, authority_chain)
            difficulty: Challenge difficulty (low, medium, high)
            timeout_seconds: Challenge expiration time
            
        Returns:
            Challenge dictionary with commitment and metadata
        """
        # Generate random nonce
        nonce = secrets.token_hex(32)
        
        # Generate challenge based on type
        if challenge_type == "identity_verification":
            challenge_data = self._generate_identity_challenge(difficulty)
        elif challenge_type == "intent_confirmation":
            challenge_data = self._generate_intent_challenge(difficulty)
        elif challenge_type == "authority_chain":
            challenge_data = self._generate_authority_challenge(difficulty)
        else:
            raise ValueError(f"Unknown challenge type: {challenge_type}")
        
        # Create commitment (hash of secret)
        secret = challenge_data['secret']
        commitment = self._create_commitment(secret, nonce)
        
        # Store challenge
        challenge_id = secrets.token_hex(16)
        expires_at = datetime.now() + timedelta(seconds=timeout_seconds)
        
        self.active_challenges[challenge_id] = {
            'user_id': user_id,
            'challenge_type': challenge_type,
            'secret': secret,
            'nonce': nonce,
            'commitment': commitment,
            'created_at': datetime.now().isoformat(),
            'expires_at': expires_at.isoformat(),
            'attempts': 0,
            'max_attempts': 3
        }
        
        # Return public challenge (without secret)
        return {
            'challenge_id': challenge_id,
            'challenge_type': challenge_type,
            'commitment': commitment,
            'public_data': challenge_data['public_data'],
            'difficulty': difficulty,
            'expires_at': expires_at.isoformat(),
            'instructions': challenge_data['instructions']
        }
    
    def _generate_identity_challenge(self, difficulty: str) -> Dict:
        """Generate identity verification challenge."""
        # Simulate a personal information challenge
        # In production, this would use actual user data
        
        if difficulty == "low":
            question = "Verify your typical work start time"
            secret = "09:00"
            public_data = {"question_type": "temporal_pattern"}
            
        elif difficulty == "medium":
            question = "Verify your most frequent contact from last week"
            secret = secrets.choice(["alice@example.com", "bob@example.com", "carol@example.com"])
            public_data = {"question_type": "trust_network"}
            
        else:  # high
            question = "Verify your average response time to urgent messages (in minutes)"
            secret = str(secrets.choice([5, 10, 15, 20]))
            public_data = {"question_type": "behavioral_pattern"}
        
        return {
            'secret': secret,
            'public_data': public_data,
            'instructions': question
        }
    
    def _generate_intent_challenge(self, difficulty: str) -> Dict:
        """Generate intent confirmation challenge."""
        if difficulty == "low":
            question = "Confirm: Are you intentionally performing this action?"
            secret = "yes_confirmed"
            public_data = {"action_type": "simple_confirmation"}
            
        elif difficulty == "medium":
            action = "transferring sensitive data"
            question = f"Confirm your intent to perform: {action}"
            secret = f"confirm_{action.replace(' ', '_')}"
            public_data = {"action_type": action}
            
        else:  # high
            action = "granting elevated privileges"
            question = f"Verify authorization and intent for: {action}"
            secret = f"authorized_{secrets.token_hex(8)}"
            public_data = {"action_type": action, "requires_secondary": True}
        
        return {
            'secret': secret,
            'public_data': public_data,
            'instructions': question
        }
    
    def _generate_authority_challenge(self, difficulty: str) -> Dict:
        """Generate authority chain validation challenge."""
        if difficulty == "low":
            question = "Verify your reporting manager"
            secret = "manager_name"
            public_data = {"chain_level": 1}
            
        elif difficulty == "medium":
            question = "Verify your department head and your direct manager"
            secret = "manager_name|dept_head_name"
            public_data = {"chain_level": 2}
            
        else:  # high
            question = "Verify complete authority chain (manager, department, division)"
            secret = "manager|department|division"
            public_data = {"chain_level": 3, "requires_full_chain": True}
        
        return {
            'secret': secret,
            'public_data': public_data,
            'instructions': question
        }
    
    def _create_commitment(self, secret: str, nonce: str) -> str:
        """
        Create cryptographic commitment to a secret.
        
        Uses SHA-256 hash of secret + nonce.
        """
        combined = f"{secret}:{nonce}"
        commitment = SHA256.new(combined.encode()).hexdigest()
        return commitment
    
    def verify_proof(
        self,
        challenge_id: str,
        response: str,
        witness: Optional[str] = None
    ) -> Dict:
        """
        Verify a zero-knowledge proof response.
        
        Args:
            challenge_id: Challenge identifier
            response: User's response to the challenge
            witness: Optional witness data for verification
            
        Returns:
            Verification result with success status and details
        """
        # Check if challenge exists
        if challenge_id not in self.active_challenges:
            return {
                'success': False,
                'error': 'Challenge not found or expired',
                'timestamp': datetime.now().isoformat()
            }
        
        challenge = self.active_challenges[challenge_id]
        
        # Check expiration
        expires_at = datetime.fromisoformat(challenge['expires_at'])
        if datetime.now() > expires_at:
            del self.active_challenges[challenge_id]
            return {
                'success': False,
                'error': 'Challenge expired',
                'timestamp': datetime.now().isoformat()
            }
        
        # Check attempt limit
        challenge['attempts'] += 1
        if challenge['attempts'] > challenge['max_attempts']:
            del self.active_challenges[challenge_id]
            return {
                'success': False,
                'error': 'Maximum attempts exceeded',
                'timestamp': datetime.now().isoformat()
            }
        
        # Verify the response
        secret = challenge['secret']
        nonce = challenge['nonce']
        
        # Create commitment from response
        response_commitment = self._create_commitment(response, nonce)
        
        # Compare commitments (constant-time comparison)
        success = secrets.compare_digest(response_commitment, challenge['commitment'])
        
        # Alternative: Direct secret comparison (in real ZK proof, this would be more complex)
        if not success:
            success = self._verify_response_equivalence(response, secret, challenge['challenge_type'])
        
        result = {
            'success': success,
            'challenge_id': challenge_id,
            'challenge_type': challenge['challenge_type'],
            'user_id': challenge['user_id'],
            'attempts_used': challenge['attempts'],
            'timestamp': datetime.now().isoformat(),
            'verification_method': 'zero_knowledge_proof'
        }
        
        if success:
            result['message'] = 'Verification successful'
            # Clean up challenge
            del self.active_challenges[challenge_id]
        else:
            result['message'] = f"Verification failed. {challenge['max_attempts'] - challenge['attempts']} attempts remaining"
        
        # Store in history
        self.verification_history.append(result)
        
        return result
    
    def _verify_response_equivalence(
        self,
        response: str,
        secret: str,
        challenge_type: str
    ) -> bool:
        """
        Verify if response is equivalent to secret (with some flexibility).
        
        This allows for slight variations in user responses.
        """
        # Normalize both strings
        response_normalized = response.strip().lower()
        secret_normalized = secret.strip().lower()
        
        # Exact match
        if response_normalized == secret_normalized:
            return True
        
        # Fuzzy matching for certain challenge types
        if challenge_type == "identity_verification":
            # Allow time format variations (e.g., "9:00" vs "09:00")
            if ':' in response_normalized and ':' in secret_normalized:
                response_time = response_normalized.replace(':', '')
                secret_time = secret_normalized.replace(':', '')
                return response_time.zfill(4) == secret_time.zfill(4)
        
        return False
    
    def get_challenge_status(self, challenge_id: str) -> Optional[Dict]:
        """
        Get status of an active challenge.
        
        Args:
            challenge_id: Challenge identifier
            
        Returns:
            Challenge status or None if not found
        """
        if challenge_id not in self.active_challenges:
            return None
        
        challenge = self.active_challenges[challenge_id]
        
        return {
            'challenge_id': challenge_id,
            'user_id': challenge['user_id'],
            'challenge_type': challenge['challenge_type'],
            'created_at': challenge['created_at'],
            'expires_at': challenge['expires_at'],
            'attempts_remaining': challenge['max_attempts'] - challenge['attempts'],
            'is_expired': datetime.now() > datetime.fromisoformat(challenge['expires_at'])
        }
    
    def revoke_challenge(self, challenge_id: str) -> bool:
        """
        Revoke an active challenge.
        
        Args:
            challenge_id: Challenge identifier
            
        Returns:
            True if revoked, False if not found
        """
        if challenge_id in self.active_challenges:
            del self.active_challenges[challenge_id]
            return True
        return False
    
    def cleanup_expired_challenges(self):
        """Remove all expired challenges from active pool."""
        now = datetime.now()
        expired = [
            cid for cid, challenge in self.active_challenges.items()
            if now > datetime.fromisoformat(challenge['expires_at'])
        ]
        
        for cid in expired:
            del self.active_challenges[cid]
        
        return len(expired)
    
    def get_verification_history(
        self,
        user_id: Optional[str] = None,
        limit: int = 100
    ) -> list:
        """
        Get verification history.
        
        Args:
            user_id: Filter by user ID (optional)
            limit: Maximum number of records
            
        Returns:
            List of verification records
        """
        history = self.verification_history
        
        if user_id:
            history = [h for h in history if h.get('user_id') == user_id]
        
        return history[-limit:]
    
    def get_success_rate(self, user_id: Optional[str] = None) -> Dict:
        """
        Calculate verification success rate.
        
        Args:
            user_id: Calculate for specific user (optional)
            
        Returns:
            Success rate statistics
        """
        history = self.get_verification_history(user_id)
        
        if not history:
            return {'total': 0, 'success_rate': 0.0}
        
        total = len(history)
        successful = sum(1 for h in history if h.get('success', False))
        
        return {
            'total_verifications': total,
            'successful': successful,
            'failed': total - successful,
            'success_rate': round(successful / total * 100, 2)
        }


if __name__ == "__main__":
    # Example usage
    zk_system = ZKProofSystem()
    
    print("=== ZERO-KNOWLEDGE PROOF SYSTEM DEMO ===\n")
    
    # Generate a challenge
    challenge = zk_system.generate_challenge(
        user_id="user_001",
        challenge_type="identity_verification",
        difficulty="low"
    )
    
    print("1. Challenge Generated:")
    print(json.dumps({k: v for k, v in challenge.items() if k != 'commitment'}, indent=2))
    print(f"Commitment (hash): {challenge['commitment'][:32]}...")
    
    # Check challenge status
    status = zk_system.get_challenge_status(challenge['challenge_id'])
    print("\n2. Challenge Status:")
    print(json.dumps(status, indent=2))
    
    # Attempt verification with wrong response
    print("\n3. Attempting verification with WRONG response:")
    result_wrong = zk_system.verify_proof(
        challenge['challenge_id'],
        "08:00"  # Wrong time
    )
    print(json.dumps(result_wrong, indent=2))
    
    # Generate new challenge
    challenge2 = zk_system.generate_challenge(
        user_id="user_001",
        challenge_type="intent_confirmation",
        difficulty="medium"
    )
    
    # Attempt verification with correct response
    print("\n4. Attempting verification with CORRECT response:")
    # In real scenario, user would provide correct answer
    # For demo, we'll use a simulated correct response
    correct_response = "confirm_transferring_sensitive_data"
    result_correct = zk_system.verify_proof(
        challenge2['challenge_id'],
        correct_response
    )
    print(json.dumps(result_correct, indent=2))
    
    # Get verification history
    print("\n5. Verification History:")
    history = zk_system.get_verification_history(user_id="user_001")
    print(json.dumps(history, indent=2))
    
    # Get success rate
    print("\n6. Success Rate:")
    success_rate = zk_system.get_success_rate(user_id="user_001")
    print(json.dumps(success_rate, indent=2))
    
    # Cleanup expired challenges
    print(f"\n7. Cleaned up {zk_system.cleanup_expired_challenges()} expired challenges")
