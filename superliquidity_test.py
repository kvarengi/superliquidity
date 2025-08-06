from dataclasses import dataclass
from enum import Enum
from typing import Optional, Dict, List
import aiohttp
import asyncio
from datetime import datetime

class TransactionState(Enum):
    MATCHING = "matching"
    DONE = "done"
    LIQUIDATED = "liquidated"

@dataclass
class GitHubReputation:
    username: str
    stars: int
    followers: int
    contributions: int
    account_age_days: int
    
    @property
    def reputation_score(self) -> float:
        """Calculate reputation score based on GitHub metrics"""
        # Basic scoring formula - can be adjusted based on requirements
        base_score = (
            self.stars * 0.4 +  # Weight for repository stars
            self.followers * 0.3 +  # Weight for followers
            self.contributions * 0.2 +  # Weight for contributions
            self.account_age_days * 0.1 / 365  # Weight for account age
        )
        return min(base_score, 100)  # Cap at 100

class SuperLiquidityContract:
    def __init__(self, min_reputation_score: float = 50.0):
        self.min_reputation_score = min_reputation_score
        self.transactions: Dict[str, Dict] = {}
        self.markets: Dict[str, Dict] = {}
        
    async def verify_github_reputation(self, username: str) -> Optional[GitHubReputation]:
        """Verify GitHub account reputation"""
        # Create SSL context that doesn't verify certificates
        ssl_context = aiohttp.TCPConnector(ssl=False)
        async with aiohttp.ClientSession(connector=ssl_context) as session:
            try:
                # Get user data
                async with session.get(f"https://api.github.com/users/{username}") as resp:
                    if resp.status != 200:
                        return None
                    user_data = await resp.json()
                
                # Get contributions (simplified)
                async with session.get(f"https://api.github.com/users/{username}/repos") as resp:
                    if resp.status != 200:
                        return None
                    repos = await resp.json()
                    
                total_stars = sum(repo['stargazers_count'] for repo in repos)
                account_created = datetime.strptime(user_data['created_at'], "%Y-%m-%dT%H:%M:%SZ")
                account_age_days = (datetime.now() - account_created).days
                
                return GitHubReputation(
                    username=username,
                    stars=total_stars,
                    followers=user_data['followers'],
                    contributions=len(repos),  # Simplified - should include actual contributions
                    account_age_days=account_age_days
                )
            except Exception as e:
                print(f"Error verifying GitHub reputation: {e}")
                return None

    def create_transaction(self, user_reputation: GitHubReputation, market_id: str, amount: float) -> Optional[str]:
        """Create a new transaction if reputation meets minimum requirements"""
        if user_reputation.reputation_score < self.min_reputation_score:
            return None
            
        transaction_id = f"tx_{len(self.transactions) + 1}"
        self.transactions[transaction_id] = {
            "user": user_reputation.username,
            "market_id": market_id,
            "amount": amount,
            "state": TransactionState.MATCHING,
            "reputation_score": user_reputation.reputation_score,
            "created_at": datetime.now()
        }
        return transaction_id

    def match_transaction(self, transaction_id: str) -> bool:
        """Attempt to match a transaction in the market"""
        if transaction_id not in self.transactions:
            return False
            
        tx = self.transactions[transaction_id]
        if tx["state"] != TransactionState.MATCHING:
            return False
            
        # Simplified matching logic - in reality would include more sophisticated market matching
        # For demo purposes, we'll just simulate a successful match
        tx["state"] = TransactionState.DONE
        return True

    def liquidate_transaction(self, transaction_id: str, reason: str) -> bool:
        """Liquidate a transaction if conditions are not met"""
        if transaction_id not in self.transactions:
            return False
            
        tx = self.transactions[transaction_id]
        if tx["state"] == TransactionState.DONE:
            return False
            
        tx["state"] = TransactionState.LIQUIDATED
        tx["liquidation_reason"] = reason
        return True

# Example usage
async def main():
    # Initialize contract
    contract = SuperLiquidityContract(min_reputation_score=50.0)
    
    # Verify GitHub reputation
    reputation = await contract.verify_github_reputation("torvalds")
    if reputation:
        print(f"Reputation score for {reputation.username}: {reputation.reputation_score}")
        
        # Create transaction
        tx_id = contract.create_transaction(reputation, "market_1", 100.0)
        if tx_id:
            print(f"Transaction created: {tx_id}")
            
            # Try to match
            if contract.match_transaction(tx_id):
                print("Transaction matched successfully!")
            else:
                # If matching fails, liquidate
                contract.liquidate_transaction(tx_id, "Unable to find matching counterparty")
                print("Transaction liquidated")
    else:
        print("Failed to verify GitHub reputation")

if __name__ == "__main__":
    asyncio.run(main())