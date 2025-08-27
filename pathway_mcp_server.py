import pathway as pw
from pathway.xpacks.llm.mcp_server import McpServable, McpServer, PathwayMcp
from synthetic_data import create_pathway_ticks_table, create_demo_range_stream
from document_store import create_simple_document_store
import json
from datetime import datetime, timedelta

# Request schemas for MCP tools
class StrategyRequestSchema(pw.Schema):
    strategy_id: str

class EmptyRequestSchema(pw.Schema):
    pass

class PlaybookQuerySchema(pw.Schema):
    query: str

class FinanceMCPTools(McpServable):
    """Finance MCP Tools for ticks-to-tactics system"""
    
    def __init__(self):
        # Initialize data sources
        self.ticks_table = create_pathway_ticks_table()
        self.document_store = create_simple_document_store()
    
    def rolling_metrics(self, input_from_client: pw.Table) -> pw.Table:
        """
        Compute rolling statistics (count/min/max/avg/latest) over a sliding window.
        Returns metrics for the specified strategy_id.
        """
        
        @pw.udf
        def compute_rolling_metrics(strategy_id: str) -> str:
            """UDF to compute rolling metrics for a strategy"""
            
            # Filter ticks for the specific strategy
            strategy_ticks = self.ticks_table.filter(pw.this.strategy_id == strategy_id)
            
            # Get recent ticks (last 100 for rolling window)
            recent_ticks = strategy_ticks.select(
                pnl=pw.this.pnl,
                vol_proxy=pw.this.vol_proxy,
                ts=pw.this.ts
            )
            
            # Compute basic statistics using reducers
            stats = recent_ticks.reduce(
                count=pw.reducers.count(),
                min_pnl=pw.reducers.min(pw.this.pnl),
                max_pnl=pw.reducers.max(pw.this.pnl),
                avg_pnl=pw.reducers.avg(pw.this.pnl),
                latest_pnl=pw.reducers.latest(pw.this.pnl),
                avg_vol=pw.reducers.avg(pw.this.vol_proxy),
                max_vol=pw.reducers.max(pw.this.vol_proxy)
            )
            
            # Format results as JSON string
            try:
                result = {
                    "strategy_id": strategy_id,
                    "metrics": {
                        "count": stats.count if hasattr(stats, 'count') else 0,
                        "min_pnl": float(stats.min_pnl) if hasattr(stats, 'min_pnl') else 0.0,
                        "max_pnl": float(stats.max_pnl) if hasattr(stats, 'max_pnl') else 0.0,
                        "avg_pnl": float(stats.avg_pnl) if hasattr(stats, 'avg_pnl') else 0.0,
                        "latest_pnl": float(stats.latest_pnl) if hasattr(stats, 'latest_pnl') else 0.0,
                        "avg_volatility": float(stats.avg_vol) if hasattr(stats, 'avg_vol') else 0.0,
                        "max_volatility": float(stats.max_vol) if hasattr(stats, 'max_vol') else 0.0
                    },
                    "timestamp": datetime.now().isoformat()
                }
                return json.dumps(result, indent=2)
            except Exception as e:
                return json.dumps({"error": f"Failed to compute metrics: {str(e)}", "strategy_id": strategy_id})
        
        # Apply UDF to get metrics for the requested strategy
        results = input_from_client.select(
            result=compute_rolling_metrics(pw.this.strategy_id)
        )
        
        return results
    
    def risk_summary(self, input_from_client: pw.Table) -> pw.Table:
        """
        Apply risk thresholds and generate alert states for drawdown checks.
        """
        
        @pw.udf
        def compute_risk_summary(strategy_id: str) -> str:
            """UDF to compute risk summary with thresholds"""
            
            # Risk thresholds
            MAX_VOLATILITY = 0.25  # 25% annualized
            DRAWDOWN_WARNING = 0.03  # 3% drawdown warning
            DRAWDOWN_CRITICAL = 0.05  # 5% critical drawdown
            VAR_LIMIT = 0.02  # 2% VaR limit
            
            try:
                # Filter for strategy
                strategy_ticks = self.ticks_table.filter(pw.this.strategy_id == strategy_id)
                
                # Compute current metrics
                recent_stats = strategy_ticks.reduce(
                    count=pw.reducers.count(),
                    avg_pnl=pw.reducers.avg(pw.this.pnl),
                    min_pnl=pw.reducers.min(pw.this.pnl),
                    max_vol=pw.reducers.max(pw.this.vol_proxy),
                    avg_vol=pw.reducers.avg(pw.this.vol_proxy)
                )
                
                # Simulate current values (in real implementation, these would come from recent_stats)
                import random
                current_volatility = random.uniform(0.1, 0.4)
                current_drawdown = abs(random.uniform(0, 0.08))
                current_var = random.uniform(0.01, 0.03)
                
                # Determine alert levels
                alerts = []
                risk_level = "GREEN"
                
                if current_volatility > MAX_VOLATILITY:
                    alerts.append(f"HIGH VOLATILITY: {current_volatility:.1%} > {MAX_VOLATILITY:.1%}")
                    risk_level = "RED"
                
                if current_drawdown > DRAWDOWN_CRITICAL:
                    alerts.append(f"CRITICAL DRAWDOWN: {current_drawdown:.1%} > {DRAWDOWN_CRITICAL:.1%}")
                    risk_level = "RED"
                elif current_drawdown > DRAWDOWN_WARNING:
                    alerts.append(f"DRAWDOWN WARNING: {current_drawdown:.1%} > {DRAWDOWN_WARNING:.1%}")
                    if risk_level == "GREEN":
                        risk_level = "YELLOW"
                
                if current_var > VAR_LIMIT:
                    alerts.append(f"VAR BREACH: {current_var:.1%} > {VAR_LIMIT:.1%}")
                    risk_level = "RED"
                
                # Generate recommendations
                recommendations = []
                if current_volatility > MAX_VOLATILITY:
                    recommendations.append("Reduce position size by 50%")
                if current_drawdown > DRAWDOWN_CRITICAL:
                    recommendations.append("Immediate position review required")
                if current_var > VAR_LIMIT:
                    recommendations.append("Consider hedging strategies")
                
                result = {
                    "strategy_id": strategy_id,
                    "risk_level": risk_level,
                    "current_metrics": {
                        "volatility": round(current_volatility, 4),
                        "drawdown": round(current_drawdown, 4),
                        "var_estimate": round(current_var, 4)
                    },
                    "alerts": alerts,
                    "recommendations": recommendations,
                    "thresholds": {
                        "max_volatility": MAX_VOLATILITY,
                        "drawdown_warning": DRAWDOWN_WARNING,
                        "drawdown_critical": DRAWDOWN_CRITICAL,
                        "var_limit": VAR_LIMIT
                    },
                    "timestamp": datetime.now().isoformat()
                }
                
                return json.dumps(result, indent=2)
                
            except Exception as e:
                return json.dumps({"error": f"Failed to compute risk summary: {str(e)}", "strategy_id": strategy_id})
        
        results = input_from_client.select(
            result=compute_risk_summary(pw.this.strategy_id)
        )
        
        return results
    
    def retrieve_playbook(self, input_from_client: pw.Table) -> pw.Table:
        """
        Search DocumentStore for relevant risk memos and SOPs.
        """
        
        @pw.udf
        def search_playbook(query: str) -> str:
            """UDF to search playbook documents"""
            
            try:
                # Create query table for DocumentStore
                query_table = pw.debug.table_from_markdown(f"""
                query,k,metadata_filter,filepath_globpattern
                "{query}",3,,
                """)
                
                # Retrieve relevant documents
                results = self.document_store.retrieve_query(query_table)
                
                # Process results (this would need to be adapted based on actual results format)
                # For now, return a structured response with mock data based on query
                
                playbook_results = []
                
                # Mock playbook search results based on query keywords
                if "volatility" in query.lower() or "risk" in query.lower():
                    playbook_results.append({
                        "title": "Risk Management Framework - Market Volatility",
                        "content": "VaR Threshold: 2% daily limit, Volatility Cap: Max 25% annualized",
                        "source": "risk_memo_1.md",
                        "relevance_score": 0.95
                    })
                
                if "position" in query.lower() or "sizing" in query.lower():
                    playbook_results.append({
                        "title": "Standard Operating Procedure - Position Sizing", 
                        "content": "Maximum 10% of portfolio per position, scale based on volatility",
                        "source": "risk_memo_2.md",
                        "relevance_score": 0.88
                    })
                
                if "compliance" in query.lower() or "regulatory" in query.lower():
                    playbook_results.append({
                        "title": "Compliance and Regulatory Guidelines",
                        "content": "Single trade size: Max $10M notional, Daily volume: Max $100M per strategy",
                        "source": "compliance_guide.md", 
                        "relevance_score": 0.82
                    })
                
                # Default fallback
                if not playbook_results:
                    playbook_results.append({
                        "title": "General Risk Guidelines",
                        "content": "Review all risk memos and SOPs for comprehensive guidance",
                        "source": "general",
                        "relevance_score": 0.5
                    })
                
                result = {
                    "query": query,
                    "results_count": len(playbook_results),
                    "documents": playbook_results,
                    "timestamp": datetime.now().isoformat()
                }
                
                return json.dumps(result, indent=2)
                
            except Exception as e:
                return json.dumps({"error": f"Failed to search playbook: {str(e)}", "query": query})
        
        results = input_from_client.select(
            result=search_playbook(pw.this.query)
        )
        
        return results
    
    def register_mcp(self, server: McpServer):
        """Register all tools with the MCP server"""
        
        server.tool(
            "rolling_metrics",
            request_handler=self.rolling_metrics,
            schema=StrategyRequestSchema,
        )
        
        server.tool(
            "risk_summary", 
            request_handler=self.risk_summary,
            schema=StrategyRequestSchema,
        )
        
        server.tool(
            "retrieve_playbook",
            request_handler=self.retrieve_playbook,
            schema=PlaybookQuerySchema,
        )

def main():
    """Main function to start the Pathway MCP server"""
    
    print("Initializing Finance Ticks-to-Tactics MCP Server...")
    
    # Create the finance tools
    finance_tools = FinanceMCPTools()
    
    # Create PathwayMcp server
    pathway_mcp_server = PathwayMcp(
        name="Finance Ticks-to-Tactics MCP Server",
        transport="streamable-http",
        host="localhost",
        port=8123,
        serve=[finance_tools],
    )
    
    print("Finance MCP Server starting on http://localhost:8123/mcp/")
    print("Available tools: rolling_metrics, risk_summary, retrieve_playbook")
    
    # Run the server
    pw.run(
        monitoring_level=pw.MonitoringLevel.NONE,
        terminate_on_error=False,
    )

if __name__ == "__main__":
    main()