import streamlit as st
import json
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta
import numpy as np
import time
import requests

# Configuration
SERVER_URL = "http://localhost:8123"
STRATEGIES = ["momentum_equity", "mean_reversion_fx", "arbitrage_crypto", "trend_following", "market_neutral"]

# Page configuration
st.set_page_config(
    page_title="Finance Ticks-to-Tactics Dashboard",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for styling
st.markdown("""
<style>
    .metric-container {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
    }
    .risk-red {
        background-color: #ffe6e6;
        border-left: 5px solid #ff0000;
        padding: 1rem;
        border-radius: 0.5rem;
    }
    .risk-yellow {
        background-color: #fff3cd;
        border-left: 5px solid #ffc107;
        padding: 1rem;
        border-radius: 0.5rem;
    }
    .risk-green {
        background-color: #d4edda;
        border-left: 5px solid #28a745;
        padding: 1rem;
        border-radius: 0.5rem;
    }
</style>
""", unsafe_allow_html=True)

@st.cache_data(ttl=30)  # Cache for 30 seconds
def call_mcp_tool_cached(tool_name, arguments):
    """Cached wrapper for MCP tool calls to avoid repeated requests"""
    return call_mcp_tool(tool_name, arguments)

def call_mcp_tool(tool_name, arguments):
    """Call MCP tool via HTTP requests"""
    try:
        response = requests.post(
            f"{SERVER_URL}/call_tool",
            json={"tool_name": tool_name, "arguments": arguments},
            timeout=10
        )
        response.raise_for_status()
        result = response.json()
        
        if result.get("error"):
            return {"error": result["error"]}
        
        return json.loads(result["result"])
    except Exception as e:
        return {"error": str(e)}

def generate_mock_time_series(strategy_id):
    """Generate mock time series data for visualization"""
    np.random.seed(hash(strategy_id) % 1000)
    
    # Generate 100 data points over the last hour
    timestamps = [datetime.now() - timedelta(minutes=60-i*0.6) for i in range(100)]
    
    # Strategy-specific parameters
    params = {
        "momentum_equity": {"drift": 0.001, "vol": 0.02},
        "mean_reversion_fx": {"drift": 0.0005, "vol": 0.015},
        "arbitrage_crypto": {"drift": 0.002, "vol": 0.01},
        "trend_following": {"drift": 0.0015, "vol": 0.025},
        "market_neutral": {"drift": 0.0002, "vol": 0.008}
    }
    
    param = params.get(strategy_id, {"drift": 0.001, "vol": 0.015})
    
    # Generate cumulative PnL
    returns = np.random.normal(param["drift"], param["vol"], 100)
    cumulative_pnl = np.cumsum(returns)
    
    # Generate volatility proxy
    volatility = np.abs(returns) * np.random.uniform(0.8, 1.2, 100)
    
    return pd.DataFrame({
        'timestamp': timestamps,
        'cumulative_pnl': cumulative_pnl,
        'returns': returns,
        'volatility': volatility
    })

def main():
    """Main Streamlit application"""
    
    # Header
    st.title("📈 Finance Ticks-to-Tactics Dashboard")
    st.markdown("Real-time trading strategy monitoring and risk management")
    
    # Sidebar
    st.sidebar.title("🎛️ Controls")
    
    # Strategy selection
    selected_strategy = st.sidebar.selectbox(
        "Select Strategy",
        STRATEGIES,
        index=0
    )
    
    # Auto-refresh toggle
    auto_refresh = st.sidebar.checkbox("Auto Refresh (30s)", value=True)
    
    if auto_refresh:
        # Auto refresh every 30 seconds
        time.sleep(1)
        st.rerun()
    
    # Manual refresh button
    if st.sidebar.button("🔄 Refresh Now"):
        st.cache_data.clear()
        st.rerun()
    
    # Connection status
    st.sidebar.subheader("🔗 Connection Status")
    try:
        # Test connection
        test_result = call_mcp_tool_cached("rolling_metrics", {"strategy_id": selected_strategy})
        if "error" not in test_result:
            st.sidebar.success("✅ MCP Server Connected")
        else:
            st.sidebar.error(f"❌ Connection Error: {test_result['error']}")
    except Exception as e:
        st.sidebar.error(f"❌ Connection Failed: {str(e)}")
    
    # Main content area
    col1, col2 = st.columns([2, 1])
    
    with col1:
        # Rolling Metrics Section
        st.subheader(f"📊 Rolling Metrics - {selected_strategy.replace('_', ' ').title()}")
        
        try:
            metrics_result = call_mcp_tool_cached("rolling_metrics", {"strategy_id": selected_strategy})
            
            if "error" not in metrics_result and "metrics" in metrics_result:
                metrics = metrics_result["metrics"]
                
                # Display key metrics in columns
                met_col1, met_col2, met_col3, met_col4 = st.columns(4)
                
                with met_col1:
                    st.metric("Count", f"{metrics['count']}")
                
                with met_col2:
                    st.metric("Avg PnL", f"{metrics['avg_pnl']:.6f}")
                
                with met_col3:
                    st.metric("Latest PnL", f"{metrics['latest_pnl']:.6f}")
                
                with met_col4:
                    st.metric("Volatility", f"{metrics['avg_volatility']:.6f}")
                
                # Detailed metrics table
                st.subheader("📋 Detailed Metrics")
                metrics_df = pd.DataFrame([
                    {"Metric": "Count", "Value": metrics['count']},
                    {"Metric": "Min PnL", "Value": f"{metrics['min_pnl']:.6f}"},
                    {"Metric": "Max PnL", "Value": f"{metrics['max_pnl']:.6f}"},
                    {"Metric": "Avg PnL", "Value": f"{metrics['avg_pnl']:.6f}"},
                    {"Metric": "Latest PnL", "Value": f"{metrics['latest_pnl']:.6f}"},
                    {"Metric": "Avg Volatility", "Value": f"{metrics['avg_volatility']:.6f}"},
                    {"Metric": "Max Volatility", "Value": f"{metrics['max_volatility']:.6f}"},
                ])
                st.dataframe(metrics_df, hide_index=True)
                
            else:
                st.error(f"Error fetching metrics: {metrics_result.get('error', 'Unknown error')}")
                
        except Exception as e:
            st.error(f"Failed to fetch rolling metrics: {str(e)}")
    
    with col2:
        # Risk Summary Section
        st.subheader("⚠️ Risk Summary")
        
        try:
            risk_result = call_mcp_tool_cached("risk_summary", {"strategy_id": selected_strategy})
            
            if "error" not in risk_result and "risk_level" in risk_result:
                risk_level = risk_result["risk_level"]
                
                # Risk level indicator
                if risk_level == "RED":
                    st.markdown(f'<div class="risk-red"><h3>🚨 Risk Level: {risk_level}</h3></div>', 
                               unsafe_allow_html=True)
                elif risk_level == "YELLOW":
                    st.markdown(f'<div class="risk-yellow"><h3>⚠️ Risk Level: {risk_level}</h3></div>', 
                               unsafe_allow_html=True)
                else:
                    st.markdown(f'<div class="risk-green"><h3>✅ Risk Level: {risk_level}</h3></div>', 
                               unsafe_allow_html=True)
                
                # Current metrics
                if "current_metrics" in risk_result:
                    current_metrics = risk_result["current_metrics"]
                    st.write("**Current Metrics:**")
                    st.write(f"• Volatility: {current_metrics['volatility']:.2%}")
                    st.write(f"• Drawdown: {current_metrics['drawdown']:.2%}")
                    st.write(f"• VaR Estimate: {current_metrics['var_estimate']:.2%}")
                
                # Alerts
                if "alerts" in risk_result and risk_result["alerts"]:
                    st.write("**🚨 Active Alerts:**")
                    for alert in risk_result["alerts"]:
                        st.warning(alert)
                
                # Recommendations
                if "recommendations" in risk_result and risk_result["recommendations"]:
                    st.write("**💡 Recommendations:**")
                    for rec in risk_result["recommendations"]:
                        st.info(rec)
                
            else:
                st.error(f"Error fetching risk summary: {risk_result.get('error', 'Unknown error')}")
                
        except Exception as e:
            st.error(f"Failed to fetch risk summary: {str(e)}")
    
    # Time Series Visualization
    st.subheader(f"📈 Strategy Performance - {selected_strategy.replace('_', ' ').title()}")
    
    # Generate mock time series data for visualization
    ts_data = generate_mock_time_series(selected_strategy)
    
    # Create tabs for different views
    tab1, tab2, tab3 = st.tabs(["Cumulative PnL", "Returns Distribution", "Volatility"])
    
    with tab1:
        fig_pnl = go.Figure()
        fig_pnl.add_trace(go.Scatter(
            x=ts_data['timestamp'],
            y=ts_data['cumulative_pnl'],
            mode='lines',
            name='Cumulative PnL',
            line=dict(color='blue', width=2)
        ))
        fig_pnl.update_layout(
            title=f"Cumulative PnL - {selected_strategy}",
            xaxis_title="Time",
            yaxis_title="Cumulative PnL",
            height=400
        )
        st.plotly_chart(fig_pnl, use_container_width=True)
    
    with tab2:
        fig_hist = px.histogram(
            ts_data, 
            x='returns', 
            nbins=30,
            title=f"Returns Distribution - {selected_strategy}"
        )
        fig_hist.update_layout(height=400)
        st.plotly_chart(fig_hist, use_container_width=True)
    
    with tab3:
        fig_vol = go.Figure()
        fig_vol.add_trace(go.Scatter(
            x=ts_data['timestamp'],
            y=ts_data['volatility'],
            mode='lines',
            name='Volatility Proxy',
            line=dict(color='red', width=1)
        ))
        fig_vol.update_layout(
            title=f"Volatility Over Time - {selected_strategy}",
            xaxis_title="Time",
            yaxis_title="Volatility",
            height=400
        )
        st.plotly_chart(fig_vol, use_container_width=True)
    
    # Playbook Search Section
    st.subheader("📚 Risk Playbook Search")
    
    # Search interface
    search_col1, search_col2 = st.columns([3, 1])
    
    with search_col1:
        search_query = st.text_input(
            "Search risk memos and SOPs:",
            placeholder="e.g., volatility management, position sizing, compliance..."
        )
    
    with search_col2:
        search_button = st.button("🔍 Search", type="primary")
    
    # Predefined quick searches
    st.write("**Quick Searches:**")
    quick_col1, quick_col2, quick_col3, quick_col4 = st.columns(4)
    
    with quick_col1:
        if st.button("Volatility Risk"):
            search_query = "volatility risk management"
            search_button = True
    
    with quick_col2:
        if st.button("Position Sizing"):
            search_query = "position sizing rules"
            search_button = True
    
    with quick_col3:
        if st.button("Compliance"):
            search_query = "compliance requirements"
            search_button = True
    
    with quick_col4:
        if st.button("Emergency"):
            search_query = "emergency procedures"
            search_button = True
    
    # Execute search
    if search_button and search_query:
        try:
            playbook_result = call_mcp_tool_cached("retrieve_playbook", {"query": search_query})
            
            if "error" not in playbook_result and "documents" in playbook_result:
                st.write(f"**Found {playbook_result['results_count']} relevant documents:**")
                
                for doc in playbook_result["documents"]:
                    with st.expander(f"📄 {doc['title']} (Relevance: {doc['relevance_score']:.1%})"):
                        st.write(f"**Source:** {doc['source']}")
                        st.write(f"**Content:** {doc['content']}")
                        st.write(f"**Relevance Score:** {doc['relevance_score']:.1%}")
            else:
                st.error(f"Search error: {playbook_result.get('error', 'Unknown error')}")
                
        except Exception as e:
            st.error(f"Failed to search playbooks: {str(e)}")
    
    # Footer with information
    st.markdown("---")
    col_info1, col_info2, col_info3 = st.columns(3)
    
    with col_info1:
        st.info("**MCP Server:** localhost:8123")
    
    with col_info2:
        st.info(f"**Last Updated:** {datetime.now().strftime('%H:%M:%S')}")
    
    with col_info3:
        st.info(f"**Active Strategy:** {selected_strategy}")

if __name__ == "__main__":
    main()