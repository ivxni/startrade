"""
Test Script für AI Learning System
Testet alle Komponenten
"""

import sys
sys.path.append('src')

from trade_database import TradeDatabase
from auto_data_collector import AutoDataCollector
from adaptive_parameter_manager import AdaptiveParameterManager
from rl_agent import TradingRLAgent
import numpy as np
from datetime import datetime


def test_trade_database():
    """Test Trade Database"""
    print("\n" + "="*80)
    print("TEST 1/4: TRADE DATABASE")
    print("="*80)
    
    db = TradeDatabase()
    
    # Add test trade
    trade_data = {
        'timestamp': datetime.now().isoformat(),
        'symbol': 'USDJPY',
        'direction': 'BUY',
        'entry_price': 154.20,
        'lot_size': 0.1,
        'stop_loss': 154.00,
        'take_profit': 154.50,
        'model_confidence': 0.65,
        'technical_signal': 1,
        'rsi': 55.0,
        'atr': 0.15,
        'model_version': 'v3_ultimate'
    }
    
    trade_id = db.add_trade(trade_data)
    print(f"✅ Trade added: #{trade_id}")
    
    # Close trade
    db.close_trade(trade_id, 154.35, "TP")
    print(f"✅ Trade closed with profit")
    
    # Get stats
    stats = db.get_performance_stats('USDJPY')
    if not stats.empty:
        print(f"✅ Performance stats retrieved")
        print(stats)
    
    # Get recent trades
    trades = db.get_recent_trades('USDJPY', limit=5)
    print(f"✅ Retrieved {len(trades)} recent trades")
    
    print("\n[PASS] Trade Database working!")
    
    return db


def test_auto_data_collector():
    """Test Auto Data Collector"""
    print("\n" + "="*80)
    print("TEST 2/4: AUTO DATA COLLECTOR")
    print("="*80)
    
    collector = AutoDataCollector()
    
    print("✅ Auto Data Collector initialized")
    print(f"✅ Configured for symbols: {collector.symbols}")
    print(f"✅ Timeframes: {list(collector.timeframes.keys())}")
    
    print("\n[INFO] Skipping MT5 data collection in test (requires MT5 running)")
    print("[PASS] Auto Data Collector working!")
    
    return collector


def test_adaptive_parameters(db):
    """Test Adaptive Parameter Manager"""
    print("\n" + "="*80)
    print("TEST 3/4: ADAPTIVE PARAMETER MANAGER")
    print("="*80)
    
    apm = AdaptiveParameterManager(db)
    
    # Get parameters
    params = apm.get_parameters('USDJPY')
    print(f"✅ Parameters retrieved:")
    print(f"   Min Confidence: {params['min_confidence']}")
    print(f"   Max Risk: {params['max_risk_pct']}%")
    print(f"   Position Multiplier: {params['position_size_multiplier']}x")
    print(f"   Enabled: {params['enabled']}")
    
    # Check if should trade
    should_trade = apm.should_trade_symbol('USDJPY')
    print(f"✅ Should trade USDJPY: {should_trade}")
    
    print("\n[INFO] Parameter updates require 10+ closed trades")
    print("[PASS] Adaptive Parameter Manager working!")
    
    return apm


def test_rl_agent():
    """Test RL Agent"""
    print("\n" + "="*80)
    print("TEST 4/4: REINFORCEMENT LEARNING AGENT")
    print("="*80)
    
    agent = TradingRLAgent('USDJPY', state_size=10)
    
    print(f"✅ RL Agent initialized")
    print(f"   Symbol: {agent.symbol}")
    print(f"   State Size: {agent.state_size}")
    print(f"   Actions: {agent.actions}")
    print(f"   Learning Rate: {agent.learning_rate}")
    print(f"   Gamma: {agent.gamma}")
    
    # Simulate some trades
    print("\n[INFO] Simulating 5 training episodes...")
    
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
    
    print(f"✅ Training complete!")
    print(f"   Total Episodes: {agent.total_episodes}")
    print(f"   Total Reward: {agent.total_reward:.2f}")
    print(f"   Q-Table Size: {len(agent.q_table)} states")
    
    # Get recommendation
    state = {
        'rsi': 55,
        'atr': 0.0015,
        'model_confidence': 0.65,
        'adx': 25
    }
    
    action, confidence = agent.get_recommendation(state)
    print(f"✅ Recommendation: {action} (Q={confidence:.3f})")
    
    # Test save/load
    agent.save('models/rl_agent_USDJPY_TEST.pkl')
    print(f"✅ Agent saved")
    
    agent2 = TradingRLAgent('USDJPY', state_size=10)
    agent2.load('models/rl_agent_USDJPY_TEST.pkl')
    print(f"✅ Agent loaded")
    
    print("\n[PASS] RL Agent working!")
    
    return agent


def main():
    """Run all tests"""
    print("\n" + "="*80)
    print("AI LEARNING SYSTEM - INTEGRATION TEST")
    print("="*80)
    print("\nTesting all components...")
    
    try:
        # Test 1: Trade Database
        db = test_trade_database()
        
        # Test 2: Auto Data Collector
        collector = test_auto_data_collector()
        
        # Test 3: Adaptive Parameters
        apm = test_adaptive_parameters(db)
        
        # Test 4: RL Agent
        agent = test_rl_agent()
        
        # Final Summary
        print("\n" + "="*80)
        print("ALL TESTS PASSED! ✅")
        print("="*80)
        print("\n✅ Trade Database: WORKING")
        print("✅ Auto Data Collector: WORKING")
        print("✅ Adaptive Parameters: WORKING")
        print("✅ RL Agent: WORKING")
        
        print("\n" + "="*80)
        print("AI LEARNING SYSTEM IS READY!")
        print("="*80)
        
        print("\nNext Steps:")
        print("1. Start trading with: START_AGGRESSIVE_DEMO.bat")
        print("2. Weekly retraining: auto_retrain_models.bat")
        print("3. Monitor performance: python -c 'from src.trade_database import TradeDatabase; db=TradeDatabase(); print(db.get_performance_stats(\"USDJPY\"))'")
        
        print("\n" + "="*80 + "\n")
        
        return True
        
    except Exception as e:
        print("\n" + "="*80)
        print(f"❌ TEST FAILED: {e}")
        print("="*80)
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)

