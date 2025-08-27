# Finance Ticks-to-Tactics System

A real-time finance trading system that demonstrates streaming trade/signal events with rolling metrics, risk summaries, and playbook retrieval capabilities through both HTTP API and an interactive Streamlit dashboard.

## 🎯 Overview

This system showcases real-time financial data processing for trading strategy operations:

- **HTTP API Server**: Provides financial tools via RESTful endpoints  
- **Synthetic Data Stream**: Generates realistic trading ticks with strategy_id, pnl, vol_proxy, timestamp
- **Risk Management**: Real-time risk analysis with configurable thresholds and alerts
- **Playbook System**: Document search for risk memos and Standard Operating Procedures (SOPs)
- **Streamlit Dashboard**: Interactive web interface for monitoring and analysis

## 🏗️ Architecture

```
Synthetic Ticks → Data Processing → HTTP API → Dashboard
     ↓                ↓              ↓            ↓
  strategy_id      Statistics     JSON API   Streamlit UI
     pnl          Risk Calcs     REST Calls   Real-time Charts
   vol_proxy      Document Search  Async      Interactive Forms
  timestamp       Alert Systems   Responses   User Interface
```

## 🔧 Core Components

### 1. API Tools

**`rolling_metrics(strategy_id)`**
- Computes count, min, max, avg, latest statistics over sliding windows
- Returns comprehensive metrics for strategy performance analysis
- Updates in real-time as new data arrives

**`risk_summary(strategy_id)`** 
- Applies configurable risk thresholds for alert generation
- Performs drawdown checks with warning and critical levels
- Provides actionable recommendations based on current risk state

**`retrieve_playbook(query)`**
- Searches knowledge base of risk management documents
- Returns relevant SOPs and risk memos with relevance scoring
- Supports keyword-based document retrieval

### 2. Data Pipeline

- **Synthetic Tick Generation**: Realistic market data simulation
- **Strategy-Specific Parameters**: Different risk/return profiles per strategy
- **Real-time Processing**: Continuous data stream processing
- **Configurable Risk Thresholds**: Customizable alert levels

## 🚀 Quick Start

### Automated Startup (Recommended)

```bash
cd /app/finance_mcp
python run_simple_server.py
```

This will automatically:
- Start the HTTP API server on localhost:8123
- Launch the Streamlit dashboard on localhost:8501  
- Run system health checks
- Provide graceful shutdown on Ctrl+C

### Manual Startup

1. **Start HTTP Server**
   ```bash
   cd /app/finance_mcp
   python simple_server.py
   ```

2. **Start Streamlit Dashboard** (new terminal)
   ```bash
   cd /app/finance_mcp
   streamlit run streamlit_app.py --server.port 8501
   ```

3. **Test the System**
   ```bash
   python simple_client.py
   ```

## 📊 Usage Examples

### HTTP API Client

```python
import requests
import json

# Get rolling metrics
response = requests.post("http://localhost:8123/call_tool", json={
    "tool_name": "rolling_metrics",
    "arguments": {"strategy_id": "momentum_equity"}
})
metrics = json.loads(response.json()["result"])

# Check risk summary  
response = requests.post("http://localhost:8123/call_tool", json={
    "tool_name": "risk_summary",
    "arguments": {"strategy_id": "arbitrage_crypto"}
})
risk_data = json.loads(response.json()["result"])

# Search playbooks
response = requests.post("http://localhost:8123/call_tool", json={
    "tool_name": "retrieve_playbook", 
    "arguments": {"query": "volatility risk management"}
})
documents = json.loads(response.json()["result"])
```

### Python Client

```python
from simple_client import SimpleFinanceClient

client = SimpleFinanceClient()

# Get metrics for all strategies
strategies = ["momentum_equity", "mean_reversion_fx", "arbitrage_crypto"]
for strategy in strategies:
    metrics = client.rolling_metrics(strategy)
    print(f"{strategy}: {metrics['metrics']['avg_pnl']:.6f}")

# Check risk levels
risk = client.risk_summary("trend_following")
print(f"Risk Level: {risk['risk_level']}")

# Search documentation  
docs = client.retrieve_playbook("position sizing")
print(f"Found {docs['results_count']} relevant documents")
```

### Interactive Client

```bash
python simple_client.py interactive
```

Commands:
- `metrics momentum_equity` - Get rolling metrics
- `risk trend_following` - Get risk summary
- `search compliance rules` - Search playbooks
- `list` - List available tools

## 🎨 Streamlit Dashboard

Access the dashboard at **http://localhost:8501**

### Features:

**📈 Real-time Metrics Display**
- Rolling statistics for selected strategies
- Key performance indicators (count, avg PnL, volatility)
- Historical trend visualization

**⚠️ Risk Monitoring Panel**  
- Current risk level indicators (GREEN/YELLOW/RED)
- Active alerts and recommendations
- Risk threshold monitoring

**📊 Performance Charts**
- Cumulative PnL time series
- Returns distribution histograms  
- Volatility tracking over time

**📚 Interactive Playbook Search**
- Keyword-based document search
- Quick search buttons for common queries
- Document relevance scoring and ranking

**🎛️ Strategy Selection**
- Dropdown for strategy switching
- Auto-refresh functionality
- Real-time connection status

## 🔍 Available Strategies

- **`momentum_equity`**: Equity momentum trading strategy
- **`mean_reversion_fx`**: Foreign exchange mean reversion
- **`arbitrage_crypto`**: Cryptocurrency arbitrage opportunities
- **`trend_following`**: Multi-asset trend following algorithm  
- **`market_neutral`**: Market neutral equity strategy

Each strategy has unique risk/return characteristics and synthetic data patterns.

## ⚙️ Configuration

### Risk Thresholds

```python
MAX_VOLATILITY = 0.25     # 25% annualized volatility cap
DRAWDOWN_WARNING = 0.03   # 3% drawdown warning threshold
DRAWDOWN_CRITICAL = 0.05  # 5% critical drawdown level
VAR_LIMIT = 0.02         # 2% daily Value-at-Risk limit
```

### Server Settings

```python
# HTTP API Server
HOST = "0.0.0.0"
PORT = 8123

# Streamlit Dashboard  
STREAMLIT_PORT = 8501
```

### Strategy Parameters

```python
STRATEGY_PARAMS = {
    "momentum_equity": {"base_pnl": 0.001, "volatility": 0.02},
    "mean_reversion_fx": {"base_pnl": 0.0005, "volatility": 0.015},
    "arbitrage_crypto": {"base_pnl": 0.002, "volatility": 0.01},
    # ... additional strategies
}
```

## 🧪 Testing

### Automated Tests
```bash
python simple_client.py  # Runs comprehensive test suite
```

### Health Checks
```bash
# API Server Health
curl http://localhost:8123/health

# List Available Tools
curl http://localhost:8123/tools

# Test Specific Tool
curl -X POST http://localhost:8123/call_tool -H "Content-Type: application/json" \
     -d '{"tool_name": "rolling_metrics", "arguments": {"strategy_id": "momentum_equity"}}'
```

### Interactive Testing
```bash
python simple_client.py interactive
```

## 📁 Project Structure

```
finance_mcp/
├── simple_server.py          # HTTP API server
├── simple_client.py          # Python client library
├── streamlit_app.py          # Interactive dashboard
├── synthetic_data.py         # Data generation
├── document_store.py         # Document management
├── run_simple_server.py      # Automated startup script
├── requirements.txt          # Python dependencies
├── data/                     # Risk management documents
│   ├── risk_memo_1.md       # Market volatility framework
│   ├── risk_memo_2.md       # Position sizing procedures  
│   └── compliance_guide.md  # Regulatory guidelines
└── README.md                # This file
```

## 📈 Key Features

- **Real-time Processing**: Continuous data stream simulation and analysis
- **RESTful API**: Standard HTTP endpoints for easy integration
- **Interactive Dashboard**: Modern web interface with real-time updates
- **Risk Management**: Comprehensive risk monitoring and alerting
- **Document Search**: Intelligent playbook and SOP retrieval
- **Strategy Analytics**: Multi-strategy performance tracking
- **Configurable Thresholds**: Customizable risk parameters
- **Health Monitoring**: Built-in system health checks

## 🔧 Advanced Usage

### Custom Risk Rules

Extend risk analysis by modifying `simple_server.py`:

```python
def get_risk_summary(strategy_id: str):
    # Add custom risk logic
    custom_threshold = 0.10
    if current_metric > custom_threshold:
        alerts.append("Custom risk threshold breached")
```

### Additional Strategies

Add new strategies in `synthetic_data.py`:

```python
STRATEGY_PARAMS = {
    "your_strategy": {"base_pnl": 0.003, "volatility": 0.018}
}
```

### Custom Documents

Add documents to `/app/finance_mcp/data/` directory:
- Supported: `.md`, `.txt` files
- Auto-indexed for playbook search
- Keyword-based retrieval

## 🚨 System Requirements

- **Python**: 3.8+ (tested with 3.11)
- **Memory**: 512MB+ available RAM
- **Network**: Ports 8123 (API) and 8501 (Dashboard) available
- **Dependencies**: See `requirements.txt`

## 🚨 Troubleshooting

### Server Won't Start
```bash
# Check port availability
netstat -an | grep 8123
lsof -i :8123

# Check logs
tail -f simple_server.log
```

### Streamlit Issues
```bash
# Check Streamlit logs
tail -f streamlit.log

# Verify server connection
curl http://localhost:8123/health
```

### Data Issues
```bash
# Test data generation
python synthetic_data.py

# Verify client connectivity
python simple_client.py
```

## 📝 Notes

- **Educational Purpose**: Designed for demonstration of real-time financial data processing
- **Synthetic Data**: Uses simulated market data, not real trading data
- **Scalability**: For production use, consider additional security, authentication, and persistence
- **Real-time**: Simulates real-time behavior with synthetic data generation

## 🤝 API Reference

### Endpoints

- `GET /` - Root endpoint with server information
- `GET /health` - Health check
- `GET /tools` - List available tools
- `POST /call_tool` - Execute specific tool

### Tool Schemas

**rolling_metrics**
```json
{
  "tool_name": "rolling_metrics",
  "arguments": {"strategy_id": "string"}
}
```

**risk_summary**  
```json
{
  "tool_name": "risk_summary",
  "arguments": {"strategy_id": "string"}
}
```

**retrieve_playbook**
```json
{
  "tool_name": "retrieve_playbook", 
  "arguments": {"query": "string"}
}
```

## 🎯 Demo Highlights

This system demonstrates:
- **Pathway-style Data Processing**: Real-time stream processing concepts
- **Financial Risk Management**: Industry-standard risk monitoring
- **Modern API Design**: RESTful services with comprehensive tooling
- **Interactive Visualization**: Real-time dashboard with professional UI
- **Document Intelligence**: Intelligent search and retrieval systems
- **System Integration**: Multiple services working together seamlessly

Perfect for showcasing real-time financial data processing capabilities!