#!/usr/bin/env python3
"""
Simple HTTP client for the Finance Ticks-to-Tactics Server
"""

import requests
import json
import asyncio
from typing import Dict, Any

SERVER_URL = "http://localhost:8123"

class SimpleFinanceClient:
    """Simple client for Finance Ticks-to-Tactics Server"""
    
    def __init__(self, base_url: str = SERVER_URL):
        self.base_url = base_url
    
    def list_tools(self) -> Dict[str, Any]:
        """List available tools"""
        response = requests.get(f"{self.base_url}/tools")
        response.raise_for_status()
        return response.json()
    
    def call_tool(self, tool_name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """Call a specific tool"""
        payload = {
            "tool_name": tool_name,
            "arguments": arguments
        }
        response = requests.post(f"{self.base_url}/call_tool", json=payload)
        response.raise_for_status()
        result = response.json()
        
        if result.get("error"):
            raise Exception(result["error"])
        
        return json.loads(result["result"])
    
    def rolling_metrics(self, strategy_id: str) -> Dict[str, Any]:
        """Get rolling metrics for a strategy"""
        return self.call_tool("rolling_metrics", {"strategy_id": strategy_id})
    
    def risk_summary(self, strategy_id: str) -> Dict[str, Any]:
        """Get risk summary for a strategy"""
        return self.call_tool("risk_summary", {"strategy_id": strategy_id})
    
    def retrieve_playbook(self, query: str) -> Dict[str, Any]:
        """Search playbook documents"""
        return self.call_tool("retrieve_playbook", {"query": query})

def test_finance_tools():
    """Test the Finance server tools"""
    
    client = SimpleFinanceClient()
    
    print("=== Finance Ticks-to-Tactics Client Test ===\n")
    
    try:
        # Test 1: List available tools
        print("1. Listing available tools...")
        tools = client.list_tools()
        print(f"Available tools: {[tool['name'] for tool in tools['tools']]}")
        for tool in tools["tools"]:
            print(f"  - {tool['name']}: {tool['description']}")
        
        print("\n" + "="*50 + "\n")
        
        # Test 2: Test rolling_metrics tool
        print("2. Testing rolling_metrics tool...")
        result = client.rolling_metrics("momentum_equity")
        print("Rolling Metrics Result:")
        print(json.dumps(result, indent=2))
        
        print("\n" + "="*50 + "\n")
        
        # Test 3: Test risk_summary tool
        print("3. Testing risk_summary tool...")
        result = client.risk_summary("arbitrage_crypto")
        print("Risk Summary Result:")
        print(json.dumps(result, indent=2))
        
        print("\n" + "="*50 + "\n")
        
        # Test 4: Test retrieve_playbook tool
        print("4. Testing retrieve_playbook tool...")
        result = client.retrieve_playbook("volatility risk management")
        print("Playbook Search Result:")
        print(json.dumps(result, indent=2))
        
        print("\n" + "="*50 + "\n")
        
        # Test 5: Test multiple strategies
        print("5. Testing multiple strategies...")
        strategies = ["mean_reversion_fx", "trend_following", "market_neutral"]
        
        for strategy in strategies:
            result = client.rolling_metrics(strategy)
            print(f"Strategy: {strategy}")
            if "metrics" in result:
                print(f"  Count: {result['metrics']['count']}")
                print(f"  Avg PnL: {result['metrics']['avg_pnl']:.6f}")
                print(f"  Volatility: {result['metrics']['avg_volatility']:.6f}")
            print()
        
        print("="*50 + "\n")
        
        # Test 6: Test playbook queries
        print("6. Testing different playbook queries...")
        queries = [
            "position sizing rules",
            "compliance requirements", 
            "emergency procedures",
            "drawdown protocols"
        ]
        
        for query in queries:
            result = client.retrieve_playbook(query)
            print(f"Query: '{query}'")
            if "documents" in result:
                print(f"  Found {result['results_count']} relevant documents")
                for doc in result["documents"]:
                    print(f"    - {doc['title']} (score: {doc['relevance_score']})")
            print()
        
        print("=== All tests completed successfully! ===")
        
    except requests.exceptions.ConnectionError:
        print("❌ Error: Could not connect to server at", SERVER_URL)
        print("Make sure the server is running with: python simple_server.py")
    except Exception as e:
        print(f"❌ Error during testing: {e}")

def interactive_client():
    """Interactive client for manual testing"""
    
    client = SimpleFinanceClient()
    
    print("=== Interactive Finance Client ===")
    print("Available commands:")
    print("1. metrics <strategy_id> - Get rolling metrics")
    print("2. risk <strategy_id> - Get risk summary")  
    print("3. search <query> - Search playbooks")
    print("4. list - List available tools")
    print("5. quit - Exit")
    print()
    
    while True:
        try:
            command = input("Enter command: ").strip().split(" ", 1)
            
            if not command or command[0] == "quit":
                break
            
            action = command[0].lower()
            
            if action == "list":
                tools = client.list_tools()
                print("Available tools:")
                for tool in tools["tools"]:
                    print(f"  - {tool['name']}: {tool['description']}")
            
            elif action == "metrics":
                if len(command) < 2:
                    print("Usage: metrics <strategy_id>")
                    continue
                
                strategy_id = command[1]
                result = client.rolling_metrics(strategy_id)
                print(json.dumps(result, indent=2))
            
            elif action == "risk":
                if len(command) < 2:
                    print("Usage: risk <strategy_id>")
                    continue
                
                strategy_id = command[1]
                result = client.risk_summary(strategy_id)
                print(json.dumps(result, indent=2))
            
            elif action == "search":
                if len(command) < 2:
                    print("Usage: search <query>")
                    continue
                
                query = command[1]
                result = client.retrieve_playbook(query)
                print(json.dumps(result, indent=2))
            
            else:
                print("Unknown command. Use 'list' to see available commands.")
                
        except KeyboardInterrupt:
            break
        except Exception as e:
            print(f"Error: {e}")
    
    print("Goodbye!")

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "interactive":
        interactive_client()
    else:
        test_finance_tools()