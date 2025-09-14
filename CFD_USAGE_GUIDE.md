# CFD Trading Agents - Complete Usage Guide

## Overview

The TradingAgents system has been updated to focus specifically on CFD (Contract for Difference) trading. This guide provides concrete advice on using the system for leveraged trading opportunities.

## Key CFD Updates

### 1. Configuration Changes (`tradingagents/default_config.py`)

The system now includes CFD-specific parameters:

```python
"trading_mode": "cfd",  # Set to "cfd" for CFD trading focus
"cfd_config": {
    "max_leverage": 30,              # Maximum leverage (1:30)
    "default_leverage": 10,          # Recommended starting leverage
    "margin_requirement": 0.05,      # 5% margin requirement
    "overnight_financing_rate": 0.025, # 2.5% annual financing cost
    "spread_cost": 0.0001,           # Typical spread cost
    "position_size_limits": {
        "min_position": 1000,        # Minimum position size
        "max_position": 1000000,     # Maximum position size
    },
    "risk_limits": {
        "max_risk_per_trade": 0.02,  # 2% max risk per trade
        "max_daily_risk": 0.05,      # 5% max daily risk
        "stop_loss_required": True,   # Mandatory stop-losses
    }
}
```

### 2. Updated Components

#### Risk Manager

- **CFD-specific risk calculations** including leverage, margin, and overnight costs
- **Position sizing** based on account risk limits
- **Stop-loss requirements** due to leverage amplification
- **Financing cost analysis** for multi-day positions

#### Trader Agent

- **Leveraged position management** with specific entry/exit levels
- **Mandatory risk parameters** (leverage ratio, stop-loss, take-profit)
- **Overnight cost estimation** for position holding
- **Precise position sizing** calculations

#### Market Analyst

- **Short-term timeframe focus** (1H to Daily charts)
- **CFD-relevant technical indicators** for leverage trading
- **Support/resistance analysis** for tight stop placement
- **Session timing considerations** (London/NY overlaps)

#### News Analyst

- **Market catalyst identification** affecting short-term volatility
- **Central bank and economic data focus**
- **Session-based event analysis**
- **Risk-on/risk-off sentiment evaluation**

#### New CFD Analyst

- **Specialized CFD opportunity identification**
- **Leverage suitability assessment**
- **Currency pair dynamics analysis**
- **Practical CFD recommendations** with specific parameters

## Concrete Usage Instructions

### 1. Basic CFD Analysis

```python
from tradingagents.graph.trading_graph import TradingAgentsGraph

# Initialize with CFD focus
config = {
    "trading_mode": "cfd",
    "cfd_config": {
        "max_leverage": 20,        # Conservative leverage limit
        "default_leverage": 5,      # Start with lower leverage
        "max_risk_per_trade": 0.01, # 1% risk per trade
    }
}

# Create graph with CFD analyst included
trading_graph = TradingAgentsGraph(
    selected_analysts=["market", "news", "cfd"],
    config=config
)

# Run analysis for EUR/USD
final_state, signal = trading_graph.propagate("EURUSD=X", "2025-09-13")
```

### 2. CFD-Specific Output Format

The system now provides structured CFD recommendations:

```
FINAL TRANSACTION PROPOSAL: **BUY**

Position Details:
- Leverage Ratio: 10:1
- Position Size: $10,000 (1 mini lot)
- Entry Price Target: 1.0750
- Stop-Loss: 1.0720 (30 pips / 0.28%)
- Take-Profit: 1.0810 (60 pips / 0.56%)
- Risk Amount: $300 (1% of $30,000 account)
- Estimated Overnight Costs: $2.50/day
```

### 3. Risk Management Features

#### Automatic Risk Calculations

- **Position sizing** based on account percentage risk
- **Leverage optimization** for market conditions
- **Stop-loss requirements** for all positions
- **Overnight cost warnings** for multi-day holds

#### Example Risk Scenario:

```
Account Size: $50,000
Risk per Trade: 2% = $1,000 maximum loss
Entry: EUR/USD at 1.0750
Stop-Loss: 1.0700 (50 pips)
Position Size: $20,000 (10:1 leverage = $2,000 margin)
Actual Risk: $1,000 (if stop-loss hit)
```

### 4. Currency Pair Analysis

The system now provides specific guidance for major CFD instruments:

#### Forex Pairs (EUR/USD, GBP/USD, USD/JPY)

- **Session timing** analysis (London/NY overlap)
- **Central bank policy** impact assessment
- **Interest rate differential** considerations
- **Correlation analysis** with other pairs

#### Indices (S&P500, NASDAQ, FTSE)

- **Market session** overlap analysis
- **Economic data** impact timing
- **Volatility pattern** identification
- **Gap risk** assessment

### 5. Practical Trading Scenarios

#### Scenario 1: EUR/USD Breakout Trade

```
Market Analysis: EUR/USD breaking above 1.0750 resistance
CFD Recommendation:
- Leverage: 8:1 (moderate for breakout)
- Entry: 1.0755 (breakout confirmation)
- Stop-Loss: 1.0730 (25 pips below breakout)
- Take-Profit: 1.0800 (45 pips target)
- Position Size: $16,000 (requires $2,000 margin)
- Session: London/NY overlap for best liquidity
```

#### Scenario 2: S&P500 Trend Following

```
Market Analysis: S&P500 in strong uptrend
CFD Recommendation:
- Leverage: 5:1 (conservative for indices)
- Entry: 4,450 (pullback to support)
- Stop-Loss: 4,430 (20 points / 0.45%)
- Take-Profit: 4,480 (30 points / 0.67%)
- Position Size: $25,000 (requires $5,000 margin)
- Session: US market hours for optimal spreads
```

### 6. Advanced Features

#### Multi-Timeframe Analysis

- **1H charts** for entry timing
- **4H charts** for trend direction
- **Daily charts** for major support/resistance

#### Correlation Monitoring

- **USD strength** impact on currency pairs
- **Risk-on/risk-off** sentiment effects
- **Commodity correlation** with currency pairs

#### Session-Based Strategies

- **Asian session**: Range trading strategies
- **London session**: Breakout opportunities
- **NY session**: Trend continuation
- **Overlap periods**: Highest volatility trades

## Risk Warnings & Best Practices

### 1. Leverage Management

- **Start small**: Use 1:5 or 1:10 leverage initially
- **Increase gradually**: Only after consistent profitability
- **Never exceed**: Personal risk tolerance levels
- **Monitor margin**: Maintain adequate margin buffer

### 2. Position Sizing Rules

- **2% rule**: Never risk more than 2% per trade
- **1% conservative**: Use 1% for new strategies
- **Account for spreads**: Include spread costs in calculations
- **Overnight costs**: Factor in financing for swing trades

### 3. Stop-Loss Requirements

- **Always mandatory**: No CFD positions without stops
- **Technical levels**: Place at meaningful support/resistance
- **Risk-based**: Size position to risk percentage, not arbitrary amount
- **Trailing stops**: Consider for trend-following trades

### 4. Market Session Awareness

- **Best times**: London/NY overlap (8 AM - 12 PM EST)
- **Avoid**: Low liquidity periods (NY close to Asian open)
- **News events**: Reduce leverage during high-impact releases
- **Weekend gaps**: Consider risk of gap openings

## Capital.com API Integration

The system now includes a specialized execution agent that integrates with the [Capital.com API](https://open-api.capital.com/) for automated CFD trading.

### Setup Capital.com Integration

1. **Get Capital.com API Credentials:**

   - Create a Capital.com trading account
   - Enable Two-Factor Authentication (2FA)
   - Generate API key in Settings > API integrations

2. **Set Environment Variables:**

   ```bash
   export CAPITAL_COM_API_KEY="your_api_key"
   export CAPITAL_COM_USERNAME="your_username"
   export CAPITAL_COM_PASSWORD="your_api_password"
   ```

3. **Configure for CFD Trading:**
   ```python
   config = {
       "trading_mode": "cfd",
       "capital_com": {
           "demo_mode": True,        # Start with demo
           "auto_execute": False,    # Only log requests initially
       }
   }
   ```

### Capital.com Agent Features

The Capital.com execution agent automatically:

- **Parses trading decisions** from the analysis pipeline
- **Maps instruments** to Capital.com epic identifiers
- **Calculates position sizes** based on leverage and risk limits
- **Prepares API requests** for positions, stop-losses, and take-profits
- **Logs all requests** for review before execution

### API Request Examples

Based on a typical CFD analysis, the agent generates requests like:

#### Position Creation Request:

```json
{
  "endpoint": "https://demo-api-capital.backend-capital.com/api/v1/positions",
  "method": "POST",
  "headers": {
    "Content-Type": "application/json",
    "X-CAP-API-KEY": "your_api_key",
    "CST": "session_token",
    "X-SECURITY-TOKEN": "security_token"
  },
  "body": {
    "epic": "EURUSD",
    "direction": "BUY",
    "size": 1000,
    "orderType": "MARKET",
    "stopLevel": 1.072,
    "profitLevel": 1.081,
    "forceOpen": true
  }
}
```

#### Stop-Loss Order Request:

```json
{
  "endpoint": "https://demo-api-capital.backend-capital.com/api/v1/workingorders",
  "method": "POST",
  "body": {
    "epic": "EURUSD",
    "direction": "SELL",
    "type": "STOP",
    "level": 1.072,
    "size": 1000,
    "timeInForce": "GOOD_TILL_CANCELLED"
  }
}
```

### Complete Integration Example

```python
from tradingagents.graph.trading_graph import TradingAgentsGraph
from tradingagents.agents.execution.capital_com_agent import CapitalComExecutionAgent

# 1. Setup configuration
config = {
    "trading_mode": "cfd",
    "cfd_config": {
        "max_leverage": 10,
        "default_leverage": 5,
        "max_risk_per_trade": 0.01,  # 1% risk
    },
    "capital_com": {
        "demo_mode": True,
        "auto_execute": False,  # Only log for now
    }
}

# 2. Run analysis with execution preparation
trading_graph = TradingAgentsGraph(
    selected_analysts=["market", "news", "cfd"],
    config=config
)

# 3. Analyze EUR/USD
final_state, signal = trading_graph.propagate("EURUSD", "2025-09-13")

# 4. Prepare Capital.com API requests
capital_agent = CapitalComExecutionAgent(config, demo_mode=True)
execution_node = capital_agent.create_execution_node(None, None)
execution_result = execution_node(final_state)

# 5. Review logged requests
print(f"Action: {execution_result['execution_plan']['action']}")
print(f"Leverage: {execution_result['execution_plan']['leverage']}:1")
print(f"Position Size: ${execution_result['execution_plan']['position_size']:,.2f}")
```

### Instrument Mapping

The agent automatically maps common instruments to Capital.com epics:

| Input Symbol | Capital.com Epic | Instrument Type |
| ------------ | ---------------- | --------------- |
| EURUSD=X     | EURUSD           | Forex Major     |
| GBPUSD=X     | GBPUSD           | Forex Major     |
| AAPL         | AAPL             | US Stock CFD    |
| SPY          | US500            | S&P 500 Index   |
| QQQ          | US100            | NASDAQ Index    |
| GOLD         | GOLD             | Commodity       |
| SILVER       | SILVER           | Commodity       |

### Safety Features

1. **Demo Mode Default:** All requests go to demo API initially
2. **Logging Only:** No actual trades until `auto_execute=True`
3. **Request Review:** All API calls logged to files for review
4. **Risk Limits:** Automatic position sizing based on risk parameters
5. **Validation:** Input parsing and error handling

### Enabling Live Trading

⚠️ **Only after thorough testing in demo mode:**

```python
config = {
    "capital_com": {
        "demo_mode": False,      # Switch to live API
        "auto_execute": True,    # Enable actual execution
    }
}
```

## Integration with Existing System

The CFD updates are backward compatible. To use traditional stock analysis:

```python
config = {
    "trading_mode": "stocks",  # Switch back to stocks
    # Other traditional config options...
}
```

## Getting Started Checklist

1. ✅ **Update configuration** to CFD mode
2. ✅ **Set conservative leverage** (5:1 to 10:1)
3. ✅ **Define risk per trade** (1-2% maximum)
4. ✅ **Choose currency pairs** or indices to analyze
5. ✅ **Run analysis** with market + news + cfd analysts
6. ✅ **Review recommendations** for entry/exit levels
7. ✅ **Calculate position size** based on risk limits
8. ✅ **Set stop-loss** at recommended levels
9. ✅ **Monitor overnight costs** for multi-day positions
10. ✅ **Track performance** and adjust leverage accordingly

## Example Complete Workflow

```python
# 1. Setup CFD configuration
config = {
    "trading_mode": "cfd",
    "cfd_config": {
        "max_leverage": 15,
        "default_leverage": 8,
        "max_risk_per_trade": 0.015  # 1.5% risk
    }
}

# 2. Initialize trading system
trading_graph = TradingAgentsGraph(
    selected_analysts=["market", "news", "cfd"],
    config=config
)

# 3. Analyze EUR/USD opportunity
result, signal = trading_graph.propagate("EURUSD=X", "2025-09-13")

# 4. Extract CFD recommendations
cfd_analysis = result["cfd_report"]  # Detailed CFD analysis
risk_decision = result["final_trade_decision"]  # Risk-adjusted recommendation
trader_plan = result["trader_investment_plan"]  # Specific position parameters

# 5. Execute based on recommendations
print(f"Signal: {signal}")
print(f"Risk Decision: {risk_decision}")
print(f"Position Plan: {trader_plan}")
```

This updated system provides concrete, actionable CFD trading recommendations with proper risk management and leverage considerations built-in.
