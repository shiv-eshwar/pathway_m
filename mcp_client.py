import asyncio
from fastmcp import Client
import json

PATHWAY_MCP_URL = "http://localhost:8123/mcp/"

async def test_finance_mcp_tools():
    """Test the Finance MCP server tools"""
    
    client = Client(PATHWAY_MCP_URL)
    
    print("=== Finance Ticks-to-Tactics MCP Client ===\n")
    
    try:
        # Test 1: List available tools
        print("1. Listing available tools...")
        async with client:
            tools = await client.list_tools()
            print(f"Available tools: {[tool.name for tool in tools]}")
            print(f"Tool details:")
            for tool in tools:
                print(f"  - {tool.name}: {tool.description}")
        
        print("\n" + "="*50 + "\n")
        
        # Test 2: Test rolling_metrics tool
        print("2. Testing rolling_metrics tool...")
        async with client:
            result = await client.call_tool(
                name="rolling_metrics", 
                arguments={"strategy_id": "momentum_equity"}
            )
            print("Rolling Metrics Result:")
            print(json.dumps(json.loads(result.content[0].text), indent=2))
        
        print("\n" + "="*50 + "\n")
        
        # Test 3: Test risk_summary tool
        print("3. Testing risk_summary tool...")
        async with client:
            result = await client.call_tool(
                name="risk_summary",
                arguments={"strategy_id": "arbitrage_crypto"}
            )
            print("Risk Summary Result:")
            print(json.dumps(json.loads(result.content[0].text), indent=2))
        
        print("\n" + "="*50 + "\n")
        
        # Test 4: Test retrieve_playbook tool
        print("4. Testing retrieve_playbook tool...")
        async with client:
            result = await client.call_tool(
                name="retrieve_playbook",
                arguments={"query": "volatility risk management"}
            )
            print("Playbook Search Result:")
            print(json.dumps(json.loads(result.content[0].text), indent=2))
        
        print("\n" + "="*50 + "\n")
        
        # Test 5: Test with different strategies and queries
        print("5. Testing multiple strategies...")
        strategies = ["mean_reversion_fx", "trend_following", "market_neutral"]
        
        for strategy in strategies:
            async with client:
                result = await client.call_tool(
                    name="rolling_metrics",
                    arguments={"strategy_id": strategy}
                )
                metrics = json.loads(result.content[0].text)
                print(f"Strategy: {strategy}")
                if "metrics" in metrics:
                    print(f"  Count: {metrics['metrics']['count']}")
                    print(f"  Avg PnL: {metrics['metrics']['avg_pnl']:.6f}")
                    print(f"  Volatility: {metrics['metrics']['avg_volatility']:.6f}")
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
            async with client:
                result = await client.call_tool(
                    name="retrieve_playbook",
                    arguments={"query": query}
                )
                playbook = json.loads(result.content[0].text)
                print(f"Query: '{query}'")
                if "documents" in playbook:
                    print(f"  Found {playbook['results_count']} relevant documents")
                    for doc in playbook["documents"]:
                        print(f"    - {doc['title']} (score: {doc['relevance_score']})")
                print()
        
        print("=== All tests completed successfully! ===")
        
    except Exception as e:
        print(f"Error during testing: {e}")
        print("Make sure the Pathway MCP server is running on localhost:8123")

async def interactive_client():
    """Interactive client for manual testing"""
    
    client = Client(PATHWAY_MCP_URL)
    
    print("=== Interactive Finance MCP Client ===")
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
                async with client:
                    tools = await client.list_tools()
                    print("Available tools:")
                    for tool in tools:
                        print(f"  - {tool.name}: {tool.description}")
            
            elif action == "metrics":
                if len(command) < 2:
                    print("Usage: metrics <strategy_id>")
                    continue
                
                strategy_id = command[1]
                async with client:
                    result = await client.call_tool(
                        name="rolling_metrics",
                        arguments={"strategy_id": strategy_id}
                    )
                    print(json.dumps(json.loads(result.content[0].text), indent=2))
            
            elif action == "risk":
                if len(command) < 2:
                    print("Usage: risk <strategy_id>")
                    continue
                
                strategy_id = command[1]
                async with client:
                    result = await client.call_tool(
                        name="risk_summary",
                        arguments={"strategy_id": strategy_id}
                    )
                    print(json.dumps(json.loads(result.content[0].text), indent=2))
            
            elif action == "search":
                if len(command) < 2:
                    print("Usage: search <query>")
                    continue
                
                query = command[1]
                async with client:
                    result = await client.call_tool(
                        name="retrieve_playbook",
                        arguments={"query": query}
                    )
                    print(json.dumps(json.loads(result.content[0].text), indent=2))
            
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
        asyncio.run(interactive_client())
    else:
        asyncio.run(test_finance_mcp_tools())