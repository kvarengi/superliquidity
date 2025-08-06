# SuperLiquidity Test Library

A Python library for testing superliquidity concepts using GitHub reputation as microcollateral.

## 🌊 Overview

SuperLiquidity Test Library provides a framework for simulating and testing superliquidity transactions using GitHub reputation as a form of microcollateral. This innovative approach allows developers to experiment with superliquidity concepts in a controlled environment.

## ✨ Features

- **GitHub Reputation as Microcollateral**
  - Uses stars, followers, contributions, and account age
  - Configurable reputation scoring
  - Real-time GitHub API integration

- **Transaction State Management**
  - Matching state for finding counterparties
  - Done state for completed transactions
  - Liquidated state for failed conditions

- **Market Simulation**
  - Custom market creation
  - Flexible matching logic
  - Configurable parameters

## 🚀 Quick Start

1. Install the library:
```bash
pip install -r requirements.txt
```

2. Basic usage:
```python
from superliquidity_test import SuperLiquidityContract

async def main():
    # Initialize contract with minimum reputation score
    contract = SuperLiquidityContract(min_reputation_score=50.0)
    
    # Verify GitHub reputation
    reputation = await contract.verify_github_reputation("username")
    
    if reputation:
        # Create and process transaction
        tx_id = contract.create_transaction(reputation, "market_1", 100.0)
        if contract.match_transaction(tx_id):
            print("Transaction matched successfully!")

if __name__ == "__main__":
    asyncio.run(main())
```

## 📊 Reputation Scoring

The reputation score is calculated based on:
- Repository stars (40% weight)
- Followers count (30% weight)
- Contributions (20% weight)
- Account age (10% weight)

## 🛠 Development

To contribute to the project:

1. Clone the repository
2. Install development dependencies:
```bash
pip install -r requirements.txt
```
3. Run tests:
```bash
python -m pytest tests/
```

## 📝 License

MIT License - feel free to use this code for your projects.

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.