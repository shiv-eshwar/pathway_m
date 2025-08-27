import pathway as pw
import random
import time
from datetime import datetime, timedelta
import numpy as np

def create_synthetic_ticks_stream():
    """Create synthetic ticks stream with strategy_id, pnl, vol_proxy, ts"""
    
    # Define strategies
    strategies = ["momentum_equity", "mean_reversion_fx", "arbitrage_crypto", "trend_following", "market_neutral"]
    
    def generate_tick():
        """Generate a single synthetic tick"""
        strategy_id = random.choice(strategies)
        
        # Generate PnL with some randomness and strategy-specific characteristics
        base_pnl = {
            "momentum_equity": np.random.normal(0.001, 0.02),
            "mean_reversion_fx": np.random.normal(0.0005, 0.015), 
            "arbitrage_crypto": np.random.normal(0.002, 0.01),
            "trend_following": np.random.normal(0.0015, 0.025),
            "market_neutral": np.random.normal(0.0002, 0.008)
        }
        
        pnl = base_pnl[strategy_id]
        
        # Volatility proxy (absolute return as proxy for volatility)
        vol_proxy = abs(pnl) * random.uniform(0.8, 1.2)
        
        # Timestamp
        ts = datetime.now()
        
        return {
            "strategy_id": strategy_id,
            "pnl": round(pnl, 6),
            "vol_proxy": round(vol_proxy, 6), 
            "ts": ts
        }
    
    # Create Pathway table from synthetic data generator
    def tick_generator():
        while True:
            yield generate_tick()
            time.sleep(0.1)  # Generate tick every 100ms
    
    return tick_generator

def create_pathway_ticks_table():
    """Create Pathway table for synthetic ticks"""
    
    # For demo purposes, create a static table with recent ticks
    current_time = datetime.now()
    ticks_data = []
    
    strategies = ["momentum_equity", "mean_reversion_fx", "arbitrage_crypto", "trend_following", "market_neutral"]
    
    # Generate 1000 historical ticks over the last hour
    for i in range(1000):
        strategy_id = random.choice(strategies)
        
        # Strategy-specific PnL patterns
        base_pnl = {
            "momentum_equity": np.random.normal(0.001, 0.02),
            "mean_reversion_fx": np.random.normal(0.0005, 0.015),
            "arbitrage_crypto": np.random.normal(0.002, 0.01),
            "trend_following": np.random.normal(0.0015, 0.025),
            "market_neutral": np.random.normal(0.0002, 0.008)
        }
        
        pnl = base_pnl[strategy_id]
        vol_proxy = abs(pnl) * random.uniform(0.8, 1.2)
        ts = current_time - timedelta(minutes=60) + timedelta(seconds=i*3.6)  # Every 3.6 seconds over 1 hour
        
        ticks_data.append({
            "strategy_id": strategy_id,
            "pnl": round(pnl, 6),
            "vol_proxy": round(vol_proxy, 6),
            "ts": ts
        })
    
    # Create Pathway table from the data
    import pandas as pd
    df = pd.DataFrame(ticks_data)
    table = pw.debug.table_from_pandas(df)
    
    return table

def create_demo_range_stream():
    """Create a simple demo stream using pw.demo.range_stream for testing"""
    return pw.demo.range_stream(nb_rows=100)

if __name__ == "__main__":
    # Test the synthetic data generation
    generator = create_synthetic_ticks_stream()
    
    print("Sample synthetic ticks:")
    for _ in range(5):
        tick = next(generator())
        print(f"Strategy: {tick['strategy_id']}, PnL: {tick['pnl']}, Vol: {tick['vol_proxy']}, Time: {tick['ts']}")