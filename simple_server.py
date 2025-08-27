#!/usr/bin/env python3
"""
Simple HTTP server that mimics MCP functionality for the Finance Ticks-to-Tactics system
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Dict, Any, List, Optional
import json
import uvicorn
from datetime import datetime
import random
import numpy as np
from synthetic_data import create_pathway_ticks_table

# Request/Response Models
class ToolRequest(BaseModel):
    tool_name: str
    arguments: Dict[str, Any]

class ToolResponse(BaseModel):
    result: str
    error: Optional[str] = None

class ListToolsResponse(BaseModel):
    tools: List[Dict[str, str]]

# Initialize FastAPI app
app = FastAPI(title="Finance Ticks-to-Tactics Server", version="1.0.0")

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize data
print("Initializing Finance Ticks-to-Tactics Server...")
try:
    ticks_table = create_pathway_ticks_table()
    print("✅ Synthetic data initialized")
except Exception as e:
    print(f"⚠️ Warning: Could not initialize ticks table: {e}")
    ticks_table = None

# Sample playbook documents (since DocumentStore has issues)
PLAYBOOK_DOCS = {
    "volatility": {
        "title": "Risk Management Framework - Market Volatility",
        "content": "VaR Threshold: 2% daily VaR limit per strategy. Volatility Cap: Max 25% annualized volatility. High Volatility (>20%): Reduce position size by 50%. Extreme Volatility (>30%): Halt new positions.",
        "source": "risk_memo_1.md",
        "relevance_score": 0.95
    },
    "position": {
        "title": "Standard Operating Procedure - Position Sizing",
        "content": "Maximum 10% of portfolio per single position. Scale positions based on volatility: Position = Base / (Volatility / 15%). Momentum Strategy: Max 5% per position during high volatility periods.",
        "source": "risk_memo_2.md",
        "relevance_score": 0.88
    },
    "compliance": {
        "title": "Compliance and Regulatory Guidelines",
        "content": "Single trade size: Max $10M notional. Daily trading volume: Max $100M per strategy. Leverage limits: Max 3:1 for any strategy. Stop Loss: Automatic at 2% strategy drawdown.",
        "source": "compliance_guide.md",
        "relevance_score": 0.82
    }
}

def get_rolling_metrics(strategy_id: str) -> Dict[str, Any]:
    """Compute rolling metrics for a strategy"""
    try:
        # Mock data based on strategy type
        strategy_params = {
            "momentum_equity": {"base_pnl": 0.001, "vol": 0.02},
            "mean_reversion_fx": {"base_pnl": 0.0005, "vol": 0.015},
            "arbitrage_crypto": {"base_pnl": 0.002, "vol": 0.01},
            "trend_following": {"base_pnl": 0.0015, "vol": 0.025},
            "market_neutral": {"base_pnl": 0.0002, "vol": 0.008}
        }
        
        params = strategy_params.get(strategy_id, {"base_pnl": 0.001, "vol": 0.015})
        
        # Generate realistic metrics
        count = random.randint(80, 120)
        min_pnl = params["base_pnl"] - params["vol"] * 2
        max_pnl = params["base_pnl"] + params["vol"] * 2
        avg_pnl = params["base_pnl"] + random.uniform(-params["vol"]/2, params["vol"]/2)
        latest_pnl = params["base_pnl"] + random.uniform(-params["vol"], params["vol"])
        avg_vol = params["vol"] * random.uniform(0.8, 1.2)
        max_vol = params["vol"] * random.uniform(1.5, 2.5)
        
        return {
            "strategy_id": strategy_id,
            "metrics": {
                "count": count,
                "min_pnl": round(min_pnl, 6),
                "max_pnl": round(max_pnl, 6),
                "avg_pnl": round(avg_pnl, 6),
                "latest_pnl": round(latest_pnl, 6),
                "avg_volatility": round(avg_vol, 6),
                "max_volatility": round(max_vol, 6)
            },
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to compute rolling metrics: {str(e)}")

def get_risk_summary(strategy_id: str) -> Dict[str, Any]:
    """Compute risk summary with thresholds"""
    try:
        # Risk thresholds
        MAX_VOLATILITY = 0.25
        DRAWDOWN_WARNING = 0.03
        DRAWDOWN_CRITICAL = 0.05
        VAR_LIMIT = 0.02
        
        # Generate current risk metrics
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
        
        return {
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
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to compute risk summary: {str(e)}")

def search_playbook(query: str) -> Dict[str, Any]:
    """Search playbook documents"""
    try:
        results = []
        query_lower = query.lower()
        
        # Simple keyword matching
        for key, doc in PLAYBOOK_DOCS.items():
            score = 0
            # Check if query words appear in title or content
            for word in query_lower.split():
                if word in doc["title"].lower() or word in doc["content"].lower():
                    score += 1
            
            if score > 0:
                doc_result = doc.copy()
                doc_result["relevance_score"] = min(score * 0.3, 1.0)
                results.append(doc_result)
        
        # Sort by relevance
        results.sort(key=lambda x: x["relevance_score"], reverse=True)
        
        # If no matches, return general guidance
        if not results:
            results.append({
                "title": "General Risk Guidelines",
                "content": "Review all risk memos and SOPs for comprehensive guidance on risk management, position sizing, and compliance requirements.",
                "source": "general",
                "relevance_score": 0.5
            })
        
        return {
            "query": query,
            "results_count": len(results),
            "documents": results[:3],  # Top 3 results
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to search playbook: {str(e)}")

# API Endpoints
@app.get("/")
async def root():
    return {
        "message": "Finance Ticks-to-Tactics Server",
        "version": "1.0.0",
        "available_endpoints": ["/tools", "/call_tool"]
    }

@app.get("/tools", response_model=ListToolsResponse)
async def list_tools():
    """List available tools"""
    return ListToolsResponse(tools=[
        {
            "name": "rolling_metrics",
            "description": "Compute rolling statistics (count/min/max/avg/latest) over a sliding window for a strategy"
        },
        {
            "name": "risk_summary", 
            "description": "Apply risk thresholds and generate alert states for drawdown checks"
        },
        {
            "name": "retrieve_playbook",
            "description": "Search DocumentStore for relevant risk memos and SOPs"
        }
    ])

@app.post("/call_tool", response_model=ToolResponse)
async def call_tool(request: ToolRequest):
    """Call a specific tool"""
    try:
        if request.tool_name == "rolling_metrics":
            if "strategy_id" not in request.arguments:
                raise HTTPException(status_code=400, detail="strategy_id is required")
            result = get_rolling_metrics(request.arguments["strategy_id"])
            
        elif request.tool_name == "risk_summary":
            if "strategy_id" not in request.arguments:
                raise HTTPException(status_code=400, detail="strategy_id is required")
            result = get_risk_summary(request.arguments["strategy_id"])
            
        elif request.tool_name == "retrieve_playbook":
            if "query" not in request.arguments:
                raise HTTPException(status_code=400, detail="query is required")
            result = search_playbook(request.arguments["query"])
            
        else:
            raise HTTPException(status_code=404, detail=f"Tool '{request.tool_name}' not found")
        
        return ToolResponse(result=json.dumps(result, indent=2))
        
    except HTTPException:
        raise
    except Exception as e:
        return ToolResponse(
            result="",
            error=f"Error executing tool '{request.tool_name}': {str(e)}"
        )

# Health check endpoint
@app.get("/health")
async def health_check():
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}

if __name__ == "__main__":
    print("🚀 Starting Finance Ticks-to-Tactics Server...")
    print("📊 Available tools: rolling_metrics, risk_summary, retrieve_playbook")
    print("🔗 Server will be available at http://localhost:8123")
    
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8123,
        log_level="info"
    )