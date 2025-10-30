"""
Reinforcement Learning Agent
Learns optimal trading actions from experience
Using Q-Learning algorithm
"""

import numpy as np
import pandas as pd
from typing import Dict, Tuple, List, Optional
import pickle
import os
from collections import deque
from utils import TradingLogger


class TradingRLAgent:
    """
    RL Agent for trading
    Uses Q-Learning to learn optimal actions
    """
    
    def __init__(
        self,
        symbol: str,
        state_size: int = 10,
        action_size: int = 3,  # BUY, SELL, HOLD
        learning_rate: float = 0.001,
        gamma: float = 0.95,  # Discount factor
        epsilon: float = 1.0,  # Exploration rate
        epsilon_decay: float = 0.995,
        epsilon_min: float = 0.01
    ):
        """
        Initialize RL Agent
        
        Args:
            symbol: Trading symbol
            state_size: Size of state vector
            action_size: Number of actions (3: BUY, SELL, HOLD)
            learning_rate: Learning rate for Q-learning
            gamma: Discount factor for future rewards
            epsilon: Initial exploration rate
            epsilon_decay: Decay rate for epsilon
            epsilon_min: Minimum epsilon value
        """
        self.logger = TradingLogger(f"rl_agent_{symbol}").get_logger()
        
        self.symbol = symbol
        self.state_size = state_size
        self.action_size = action_size
        self.learning_rate = learning_rate
        self.gamma = gamma
        self.epsilon = epsilon
        self.epsilon_decay = epsilon_decay
        self.epsilon_min = epsilon_min
        
        # Q-Table: state_hash -> [Q(s, BUY), Q(s, SELL), Q(s, HOLD)]
        self.q_table = {}
        
        # Experience replay buffer
        self.memory = deque(maxlen=2000)
        self.batch_size = 32
        
        # Action mapping
        self.actions = {
            0: 'BUY',
            1: 'SELL',
            2: 'HOLD'
        }
        
        # Performance tracking
        self.total_episodes = 0
        self.total_reward = 0
        self.wins = 0
        self.losses = 0
        
        self.logger.info(f"RL Agent initialized for {symbol}")
        self.logger.info(f"  State Size: {state_size}, Actions: {action_size}")
        self.logger.info(f"  Learning Rate: {learning_rate}, Gamma: {gamma}")
    
    def _state_to_hash(self, state: np.ndarray) -> str:
        """
        Convert state vector to hashable string
        (for Q-table lookup)
        
        Args:
            state: State vector
            
        Returns:
            Hash string
        """
        # Discretize continuous values for Q-table
        discretized = np.round(state, 2)  # 2 decimal places
        return str(discretized.tolist())
    
    def get_q_values(self, state: np.ndarray) -> np.ndarray:
        """
        Get Q-values for all actions in given state
        
        Args:
            state: State vector
            
        Returns:
            Q-values array [Q(BUY), Q(SELL), Q(HOLD)]
        """
        state_hash = self._state_to_hash(state)
        
        if state_hash not in self.q_table:
            # Initialize with zeros
            self.q_table[state_hash] = np.zeros(self.action_size)
        
        return self.q_table[state_hash]
    
    def choose_action(self, state: np.ndarray, training: bool = True) -> int:
        """
        Choose action using epsilon-greedy policy
        
        Args:
            state: Current state
            training: If True, uses exploration; if False, always exploit
            
        Returns:
            Action index (0=BUY, 1=SELL, 2=HOLD)
        """
        # Exploration vs Exploitation
        if training and np.random.random() < self.epsilon:
            # Explore: random action
            action = np.random.randint(0, self.action_size)
            self.logger.debug(f"🎲 Explore: {self.actions[action]}")
        else:
            # Exploit: best known action
            q_values = self.get_q_values(state)
            action = np.argmax(q_values)
            self.logger.debug(f"🎯 Exploit: {self.actions[action]} (Q={q_values[action]:.3f})")
        
        return action
    
    def remember(self, state: np.ndarray, action: int, reward: float, next_state: np.ndarray, done: bool):
        """
        Store experience in replay buffer
        
        Args:
            state: Current state
            action: Action taken
            reward: Reward received
            next_state: Next state
            done: Whether episode ended
        """
        self.memory.append((state, action, reward, next_state, done))
    
    def learn(self, state: np.ndarray, action: int, reward: float, next_state: np.ndarray, done: bool):
        """
        Update Q-values using Q-learning update rule
        
        Q(s, a) = Q(s, a) + α * [r + γ * max(Q(s', a')) - Q(s, a)]
        
        Args:
            state: Current state
            action: Action taken
            reward: Reward received
            next_state: Next state
            done: Whether episode ended
        """
        # Get current Q-value
        state_hash = self._state_to_hash(state)
        current_q = self.get_q_values(state)[action]
        
        # Calculate target Q-value
        if done:
            target_q = reward  # No future rewards
        else:
            next_q_values = self.get_q_values(next_state)
            max_next_q = np.max(next_q_values)
            target_q = reward + self.gamma * max_next_q
        
        # Q-learning update
        new_q = current_q + self.learning_rate * (target_q - current_q)
        
        # Update Q-table
        self.q_table[state_hash][action] = new_q
        
        self.logger.debug(f"Learn: {self.actions[action]}, R={reward:.2f}, Q: {current_q:.3f} → {new_q:.3f}")
    
    def replay(self):
        """
        Experience replay: learn from past experiences
        """
        if len(self.memory) < self.batch_size:
            return
        
        # Sample random batch
        batch_indices = np.random.choice(len(self.memory), self.batch_size, replace=False)
        batch = [self.memory[i] for i in batch_indices]
        
        # Learn from batch
        for state, action, reward, next_state, done in batch:
            self.learn(state, action, reward, next_state, done)
    
    def update_epsilon(self):
        """Decay exploration rate"""
        if self.epsilon > self.epsilon_min:
            self.epsilon *= self.epsilon_decay
            self.logger.debug(f"Epsilon decayed to {self.epsilon:.4f}")
    
    def calculate_reward(self, action: int, profit_loss: float, trade_duration_minutes: int) -> float:
        """
        Calculate reward for a trade
        
        Args:
            action: Action taken (0=BUY, 1=SELL, 2=HOLD)
            profit_loss: P/L of trade ($)
            trade_duration_minutes: How long trade was open
            
        Returns:
            Reward value
        """
        # Base reward: normalized profit/loss
        reward = profit_loss / 10.0  # Normalize to reasonable range
        
        # Bonus for quick wins
        if profit_loss > 0 and trade_duration_minutes < 60:
            reward += 0.5
        
        # Penalty for long losses
        if profit_loss < 0 and trade_duration_minutes > 120:
            reward -= 0.5
        
        # Small penalty for HOLD (encourage action)
        if action == 2:  # HOLD
            reward -= 0.1
        
        return reward
    
    def train_on_trade(self, trade_data: Dict):
        """
        Train on a completed trade
        
        Args:
            trade_data: Dictionary with trade info
        """
        # Extract features for state
        state_features = [
            trade_data.get('rsi', 50) / 100.0,  # Normalize to 0-1
            trade_data.get('atr', 0.001) * 1000,  # Scale up
            trade_data.get('model_confidence', 0.5),
            trade_data.get('adx', 20) / 50.0,
            # Add more features as needed...
        ]
        
        # Pad to state_size if needed
        while len(state_features) < self.state_size:
            state_features.append(0.0)
        
        state = np.array(state_features[:self.state_size])
        
        # Map direction to action
        direction = trade_data.get('direction', 'HOLD')
        if direction == 'BUY':
            action = 0
        elif direction == 'SELL':
            action = 1
        else:
            action = 2
        
        # Calculate reward
        profit_loss = trade_data.get('profit_loss', 0.0)
        duration_seconds = trade_data.get('duration_seconds', 0)
        duration_minutes = duration_seconds / 60
        
        reward = self.calculate_reward(action, profit_loss, duration_minutes)
        
        # Track performance
        self.total_reward += reward
        if profit_loss > 0:
            self.wins += 1
        elif profit_loss < 0:
            self.losses += 1
        
        # For now, next_state is same as state (simplified)
        # In a full implementation, you'd get next market state
        next_state = state
        done = True
        
        # Learn
        self.learn(state, action, reward, next_state, done)
        self.remember(state, action, reward, next_state, done)
        
        # Periodic replay
        if len(self.memory) % 10 == 0:
            self.replay()
        
        # Update exploration rate
        self.update_epsilon()
        
        self.total_episodes += 1
        
        win_rate = (self.wins / (self.wins + self.losses) * 100) if (self.wins + self.losses) > 0 else 0
        
        self.logger.info(f"✅ Trained on trade: R={reward:.2f}, Total Reward={self.total_reward:.1f}, Win Rate={win_rate:.1f}%")
    
    def get_recommendation(self, state_features: Dict) -> Tuple[str, float]:
        """
        Get RL agent's recommendation for current market state
        
        Args:
            state_features: Dictionary with current market features
            
        Returns:
            (action_name, confidence)
        """
        # Convert features to state vector
        state = np.array([
            state_features.get('rsi', 50) / 100.0,
            state_features.get('atr', 0.001) * 1000,
            state_features.get('model_confidence', 0.5),
            state_features.get('adx', 20) / 50.0,
            # Add more...
        ])
        
        # Pad to state_size
        while len(state) < self.state_size:
            state = np.append(state, 0.0)
        
        state = state[:self.state_size]
        
        # Get best action (exploit only)
        q_values = self.get_q_values(state)
        action = np.argmax(q_values)
        confidence = q_values[action]
        
        return self.actions[action], confidence
    
    def save(self, filepath: str):
        """
        Save RL agent to file
        
        Args:
            filepath: Path to save file
        """
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        
        agent_data = {
            'symbol': self.symbol,
            'q_table': self.q_table,
            'epsilon': self.epsilon,
            'total_episodes': self.total_episodes,
            'total_reward': self.total_reward,
            'wins': self.wins,
            'losses': self.losses
        }
        
        with open(filepath, 'wb') as f:
            pickle.dump(agent_data, f)
        
        self.logger.info(f"✅ RL Agent saved to {filepath}")
    
    def load(self, filepath: str):
        """
        Load RL agent from file
        
        Args:
            filepath: Path to load file
        """
        if not os.path.exists(filepath):
            self.logger.warning(f"No saved agent found at {filepath}")
            return
        
        with open(filepath, 'rb') as f:
            agent_data = pickle.load(f)
        
        self.q_table = agent_data['q_table']
        self.epsilon = agent_data['epsilon']
        self.total_episodes = agent_data['total_episodes']
        self.total_reward = agent_data['total_reward']
        self.wins = agent_data['wins']
        self.losses = agent_data['losses']
        
        win_rate = (self.wins / (self.wins + self.losses) * 100) if (self.wins + self.losses) > 0 else 0
        
        self.logger.info(f"✅ RL Agent loaded from {filepath}")
        self.logger.info(f"  Episodes: {self.total_episodes}, Win Rate: {win_rate:.1f}%")
        self.logger.info(f"  Q-Table Size: {len(self.q_table)} states")


if __name__ == "__main__":
    """Test RL agent"""
    print("="*80)
    print("TESTING RL AGENT")
    print("="*80)
    
    agent = TradingRLAgent('USDJPY', state_size=10)
    
    # Simulate some trades
    for i in range(5):
        trade_data = {
            'direction': 'BUY' if i % 2 == 0 else 'SELL',
            'profit_loss': np.random.randn() * 10,  # Random P/L
            'duration_seconds': np.random.randint(300, 3600),
            'rsi': 50 + np.random.randn() * 10,
            'atr': 0.001 + np.random.rand() * 0.001,
            'model_confidence': 0.5 + np.random.rand() * 0.3,
            'adx': 20 + np.random.rand() * 20
        }
        
        agent.train_on_trade(trade_data)
    
    # Get recommendation
    state = {
        'rsi': 55,
        'atr': 0.0015,
        'model_confidence': 0.65,
        'adx': 25
    }
    
    action, confidence = agent.get_recommendation(state)
    print(f"\n✅ Recommendation: {action} (Q={confidence:.3f})")
    
    # Save agent
    agent.save('models/rl_agent_USDJPY.pkl')
    
    print("\n" + "="*80)
    print("RL AGENT TEST COMPLETE!")
    print("="*80)

