#!/usr/bin/env python3
"""
Capital.com Integration Example

This example shows how to use the TradingAgents system with Capital.com API integration
for CFD trading. The system will analyze markets and prepare API requests that would be
sent to Capital.com, but only logs them for safety.

Prerequisites:
1. Set your Capital.com API credentials as environment variables:
   - CAPITAL_COM_API_KEY
   - CAPITAL_COM_USERNAME
   - CAPITAL_COM_PASSWORD

2. Enable CFD mode in configuration

Usage:
    python examples/capital_com_integration_example.py
"""

from tradingagents.default_config import DEFAULT_CONFIG
from tradingagents.agents.execution.capital_com_agent import CapitalComExecutionAgent
from tradingagents.graph.trading_graph import TradingAgentsGraph
import os
import sys
import logging
from datetime import datetime

# Add the parent directory to the path to import tradingagents
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))


def setup_logging():
    """Setup logging to see Capital.com API request logs."""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler('capital_com_integration.log'),
            logging.StreamHandler()
        ]
    )


def create_cfd_config():
    """Create CFD-focused configuration for Capital.com integration."""
    config = DEFAULT_CONFIG.copy()

    # CFD-specific settings
    config.update({
        "trading_mode": "cfd",
        "cfd_config": {
            "max_leverage": 20,  # Conservative maximum
            "default_leverage": 5,  # Start with low leverage
            "margin_requirement": 0.05,
            "overnight_financing_rate": 0.025,
            "risk_limits": {
                "max_risk_per_trade": 0.01,  # 1% risk per trade
                "max_daily_risk": 0.03,  # 3% max daily risk
                "stop_loss_required": True,
            }
        },
        "capital_com": {
            "api_key": os.getenv("CAPITAL_COM_API_KEY", "DEMO_API_KEY"),
            "username": os.getenv("CAPITAL_COM_USERNAME", "demo_username"),
            "password": os.getenv("CAPITAL_COM_PASSWORD", "demo_password"),
            "demo_mode": True,  # Keep True for safety
            "auto_execute": False,  # Keep False - only log requests
        }
    })

    return config


def run_cfd_analysis_with_execution(instrument: str, trade_date: str):
    """
    Run complete CFD analysis and prepare Capital.com execution requests.

    Args:
        instrument: Trading instrument (e.g., "EURUSD", "AAPL", "US500")
        trade_date: Analysis date in YYYY-MM-DD format
    """

    print(f"\n{'='*60}")
    print(f"CFD ANALYSIS WITH CAPITAL.COM INTEGRATION")
    print(f"Instrument: {instrument}")
    print(f"Date: {trade_date}")
    print(f"{'='*60}\n")

    # Create CFD-focused configuration
    config = create_cfd_config()

    # Initialize trading graph with CFD analysts and execution agent
    trading_graph = TradingAgentsGraph(
        selected_analysts=["market", "news", "cfd"],  # CFD-focused analysts
        config=config
    )

    print("🔍 Running CFD market analysis...")

    # Run the trading analysis
    final_state, signal = trading_graph.propagate(instrument, trade_date)

    print(f"📊 Analysis completed. Signal: {signal}")
    print(
        f"📋 Final decision: {final_state.get('final_trade_decision', 'No decision')[:100]}...")

    # Now prepare Capital.com execution requests
    print("\n🏦 Preparing Capital.com API requests...")

    # Create Capital.com execution agent
    capital_com_agent = CapitalComExecutionAgent(config, demo_mode=True)

    # Create execution node and run it
    execution_node = capital_com_agent.create_execution_node(None, None)
    execution_result = execution_node(final_state)

    print(f"✅ Execution preparation completed.")
    print(
        f"📝 API requests logged: {execution_result.get('api_requests_logged', False)}")

    # Display execution plan summary
    if execution_result.get("execution_plan"):
        plan = execution_result["execution_plan"]
        print(f"\n📈 EXECUTION PLAN SUMMARY:")
        print(f"   Instrument: {plan['instrument']}")
        print(f"   Action: {plan['action']}")
        print(f"   Leverage: {plan['leverage']}:1")
        print(f"   Position Size: ${plan['position_size']:,.2f}")
        print(f"   Entry Price: {plan.get('entry_price', 'Market')}")
        print(f"   Stop Loss: {plan.get('stop_loss', 'Not set')}")
        print(f"   Take Profit: {plan.get('take_profit', 'Not set')}")
        print(f"   Risk Amount: ${plan['risk_amount']:,.2f}")

    # Show where logs are saved
    log_dir = os.path.join(
        config.get(
            "results_dir",
            "./results"),
        "capital_com_logs")
    print(f"\n📂 API request logs saved to: {log_dir}")

    return final_state, execution_result


def demo_multiple_instruments():
    """
    Demo analysis for multiple CFD instruments.
    """
    instruments = [
        ("EURUSD", "Major forex pair"),
        ("AAPL", "Tech stock CFD"),
        ("US500", "S&P 500 index CFD"),
        ("GOLD", "Commodity CFD")
    ]

    trade_date = datetime.now().strftime("%Y-%m-%d")

    print("🚀 CAPITAL.COM CFD INTEGRATION DEMO")
    print("This demo will analyze multiple instruments and prepare API requests")
    print("(Note: No actual trades will be executed - only logging API requests)")

    for instrument, description in instruments:
        print(f"\n{'*'*50}")
        print(f"Analyzing: {instrument} ({description})")
        print(f"{'*'*50}")

        try:
            final_state, execution_result = run_cfd_analysis_with_execution(
                instrument, trade_date)
            print(f"✅ {instrument} analysis completed successfully")

        except Exception as e:
            print(f"❌ Error analyzing {instrument}: {str(e)}")
            continue

    print(f"\n🎉 Demo completed! Check the logs for detailed API requests.")


def show_capital_com_api_examples():
    """
    Show examples of the Capital.com API requests that would be generated.
    """
    print("\n📋 EXAMPLE CAPITAL.COM API REQUESTS")
    print("=" * 50)

    # Example configuration
    config = create_cfd_config()
    agent = CapitalComExecutionAgent(config, demo_mode=True)

    # Example 1: Session authentication
    session_request = agent.prepare_session_request()
    print("\n1. SESSION AUTHENTICATION:")
    print(f"   POST {session_request['endpoint']}")
    print(f"   Headers: {session_request['headers']}")
    print(f"   Body: {session_request['body']}")

    # Example 2: Market data
    market_request = agent.prepare_market_data_request("EURUSD")
    print("\n2. MARKET DATA REQUEST:")
    print(f"   GET {market_request['endpoint']}")
    print(f"   Headers: {market_request['headers']}")

    # Example 3: Account info
    account_request = agent.prepare_account_info_request()
    print("\n3. ACCOUNT INFO REQUEST:")
    print(f"   GET {account_request['endpoint']}")
    print(f"   Headers: {account_request['headers']}")

    print("\n📚 For complete API documentation, visit:")
    print("   https://open-api.capital.com/")


if __name__ == "__main__":
    # Setup logging
    setup_logging()

    # Show API examples
    show_capital_com_api_examples()

    # Run the demo
    demo_multiple_instruments()

    print("\n" + "=" * 60)
    print("IMPORTANT NOTES:")
    print("- All API requests are LOGGED ONLY, not executed")
    print("- Set auto_execute=True in config to enable real trading")
    print("- Always test thoroughly in demo mode first")
    print("- Review all logs before enabling live trading")
    print("=" * 60)
