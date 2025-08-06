import asyncio
from superliquidity_test import SuperLiquidityContract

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