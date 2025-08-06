#!/usr/bin/env python3
"""
Testnet Chain Simulation with DEX Liquidity
-----------------------------------------
1. Каждый блок: одна DEX-транзакция для обновления ликвидности.
2. Локальные транзакции пользователей не идут в DEX.
3. Награды зависят от правильности предсказания направления ликвидности.
"""
from __future__ import annotations

import argparse
import cmd
import random
import statistics
from dataclasses import dataclass, field
from typing import Callable, Dict, List, Optional, Tuple

# ---------------
# DEX Simulation
# ---------------

class DEXState:
    def __init__(self, initial_liquidity: float = 1000.0):
        self.liquidity = initial_liquidity
        self.history: List[float] = [initial_liquidity]
    
    def update(self, minted: float) -> Tuple[float, bool]:
        """Обновляет ликвидность и возвращает (новую_ликвидность, увеличилась_ли)"""
        old = self.liquidity
        # Простая модель: ликвидность меняется на разницу с прошлым средним
        if not self.history:
            change = 0
        else:
            prev_avg = statistics.mean(self.history[-10:] if len(self.history) > 10 else self.history)
            change = minted - prev_avg
        
        self.liquidity += change
        self.history.append(self.liquidity)
        return self.liquidity, change > 0

    def get_history(self, last_n: int = 33) -> List[float]:
        """Возвращает последние n значений ликвидности"""
        return self.history[-last_n:]

# ---------------
# Node & Wallet
# ---------------

@dataclass
class Wallet:
    address: str
    balance: float = 1000.0
    
    def deposit(self, amount: float) -> bool:
        if amount <= 0:
            return False
        self.balance += amount
        return True
    
    def withdraw(self, amount: float) -> bool:
        if amount <= 0 or amount > self.balance:
            return False
        self.balance -= amount
        return True

Predictor = Callable[[List[float], List[float]], float]

def default_strategy(price_history: List[float], liquidity_history: List[float]) -> float:
    """Базовая стратегия предсказаний."""
    if not price_history:
        return random.uniform(1.0, 10.0)
    
    last_price = price_history[-1]
    noise = random.uniform(-0.05, 0.05)
    return max(0.01, last_price * (1 + noise))

@dataclass
class Node:
    node_id: int
    wallet: Wallet
    strategy: Predictor = default_strategy
    miss_streak: int = 0
    
    def predict(self, price_history: List[float], liquidity_history: List[float]) -> float:
        return self.strategy(price_history, liquidity_history)

# ----------------
# CLI Interface
# ----------------

class TestnetCLI(cmd.Cmd):
    prompt = 'testnet> '
    
    def __init__(self, simulation: 'Simulation'):
        super().__init__()
        self.sim = simulation
        self.current_node: Optional[Node] = None
    
    def do_login(self, node_id: str):
        """Войти как узел: login <node_id>"""
        try:
            nid = int(node_id)
            if 0 <= nid < len(self.sim.nodes):
                self.current_node = self.sim.nodes[nid]
                print(f"Вы вошли как Node {nid}")
                return
        except ValueError:
            pass
        print("Неверный ID узла")
    
    def do_predict(self, amount: str):
        """Сделать предсказание на следующий блок: predict <amount>"""
        if not self.current_node:
            print("Сначала войдите (login <node_id>)")
            return
            
        try:
            prediction = float(amount)
            if prediction <= 0:
                print("Предсказание должно быть > 0")
                return
                
            self.sim.set_manual_prediction(self.current_node.node_id, prediction)
            print(f"Предсказание {prediction:.4f} сохранено для Node {self.current_node.node_id}")
        except ValueError:
            print("Неверный формат числа")
    
    def do_status(self, _):
        """Показать текущее состояние"""
        if not self.current_node:
            print("Сначала войдите (login <node_id>)")
            return
            
        n = self.current_node
        print(f"\nNode {n.node_id}")
        print(f"Адрес: {n.wallet.address}")
        print(f"Баланс: {n.wallet.balance:.4f}")
        
        if n.node_id in self.sim.manual_predictions:
            print(f"Текущее предсказание: {self.sim.manual_predictions[n.node_id]:.4f}")
        else:
            print("Предсказание не сделано")
            
        print("\nИстория ликвидности (последние блоки):")
        history = self.sim.dex.get_history(10)
        for i, liq in enumerate(history):
            print(f"Блок -{len(history)-i}: {liq:.4f}")
    
    def do_deposit(self, amount: str):
        """Пополнить кошелек: deposit <amount>"""
        if not self.current_node:
            print("Сначала войдите (login <node_id>)")
            return
            
        try:
            amt = float(amount)
            if self.current_node.wallet.deposit(amt):
                print(f"Пополнение на {amt:.4f} успешно")
            else:
                print("Ошибка пополнения")
        except ValueError:
            print("Неверный формат числа")
    
    def do_withdraw(self, amount: str):
        """Вывести из кошелька: withdraw <amount>"""
        if not self.current_node:
            print("Сначала войдите (login <node_id>)")
            return
            
        try:
            amt = float(amount)
            if self.current_node.wallet.withdraw(amt):
                print(f"Вывод {amt:.4f} успешно")
            else:
                print("Недостаточно средств или неверная сумма")
        except ValueError:
            print("Неверный формат числа")
    
    def do_exit(self, _):
        """Выйти из CLI"""
        return True

# ----------------
# Simulation Core
# ----------------

class Simulation:
    def __init__(
        self,
        num_nodes: int = 15,
        blocks_per_day: int = 1450,
        days: float = 0.5,
        seed: int | None = None,
    ) -> None:
        if blocks_per_day <= 0:
            raise ValueError("blocks_per_day must be positive")
        if num_nodes <= 1:
            raise ValueError("num_nodes must be greater than 1")
        if days <= 0:
            raise ValueError("days must be positive")

        random.seed(seed)
        self.blocks_per_day = blocks_per_day
        self.total_blocks = int(blocks_per_day * days)
        
        # Генерируем уникальные адреса кошельков
        addresses = [f"0x{random.randint(0, 16**40):040x}" for _ in range(num_nodes)]
        self.nodes = [Node(i, Wallet(addr)) for i, addr in enumerate(addresses)]
        
        self.dex = DEXState()
        self.history: List[float] = []
        self.manual_predictions: Dict[int, float] = {}
    
    def set_manual_prediction(self, node_id: int, amount: float) -> None:
        """Установить ручное предсказание для узла"""
        self.manual_predictions[node_id] = amount
    
    def run_interactive(self) -> None:
        """Запуск в интерактивном режиме"""
        cli = TestnetCLI(self)
        cli.cmdloop("\nДобро пожаловать в Testnet CLI!\nВведите help для списка команд.")

    def run_simulation(self) -> None:
        """Запуск полной симуляции"""
        for height in range(1, self.total_blocks + 1):
            self._process_block(height)
        self._print_summary()

    def _process_block(self, height: int) -> None:
        # 1. Сбор предсказаний (ручных или автоматических)
        predictions = {}
        for n in self.nodes:
            if n.node_id in self.manual_predictions:
                predictions[n.node_id] = self.manual_predictions[n.node_id]
            else:
                predictions[n.node_id] = n.predict(self.history, self.dex.get_history())

        # 2. Минт = среднее предсказаний
        minted = statistics.mean(predictions.values())
        self.history.append(minted)

        # 3. Обновление DEX и определение направления
        _, liquidity_increased = self.dex.update(minted)

        # 4. Ранжируем ноды по соответствию тренду
        def score_prediction(nid: int) -> float:
            pred = predictions[nid]
            if liquidity_increased:
                return pred  # выше = лучше
            return -pred    # ниже = лучше

        ranking = sorted(self.nodes, key=lambda n: score_prediction(n.node_id),
                       reverse=liquidity_increased)

        # 5. Распределение наград (1/k)
        rewarded = set()
        for i, node in enumerate(ranking, start=1):
            reward = minted / i
            if reward < 1:
                break
            node.wallet.deposit(reward)
            node.miss_streak = 0
            rewarded.add(node.node_id)

        # 6. Штрафы за промахи
        for node in self.nodes:
            if node.node_id not in rewarded:
                node.miss_streak += 1
                if node.miss_streak >= 2:
                    node.wallet.withdraw(3.3)
                    node.miss_streak = 0

    def _print_summary(self) -> None:
        print("\n============= Итоги =============")
        for n in sorted(self.nodes, key=lambda n: n.wallet.balance, reverse=True):
            print(f"Node {n.node_id}: баланс = {n.wallet.balance:.4f}")

def main() -> None:
    parser = argparse.ArgumentParser(
        description="Testnet chain simulator with DEX liquidity tracking",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("-n", "--nodes", type=int, default=15, help="Количество узлов")
    parser.add_argument("-i", "--interactive", action="store_true", help="Интерактивный режим")
    parser.add_argument("-b", "--blocks-per-day", type=int, default=1450)
    parser.add_argument("-d", "--days", type=float, default=0.5)
    parser.add_argument("--seed", type=int, help="Random seed")
    
    args = parser.parse_args()
    sim = Simulation(
        num_nodes=args.nodes,
        blocks_per_day=args.blocks_per_day,
        days=args.days,
        seed=args.seed,
    )
    
    if args.interactive:
        sim.run_interactive()
    else:
        sim.run_simulation()

if __name__ == "__main__":
    main()