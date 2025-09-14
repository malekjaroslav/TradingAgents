#!/usr/bin/env python3
"""
Test script for CLI CFD and Capital.com integration.

This script tests the CLI integration without requiring user input.
"""

from tradingagents.agents.execution.capital_com_agent import CapitalComExecutionAgent
from cli.utils import get_trading_mode, get_cfd_configuration, get_capital_com_configuration
from cli.models import AnalystType, TradingMode, CapitalComConfig
import sys
import os
from unittest.mock import patch, MagicMock

# Add the project root to the path
sys.path.insert(0, os.path.dirname(__file__))


def test_cfd_models():
    """Test CFD model creation."""
    print("🧪 Testing CFD models...")

    # Test TradingMode enum
    assert TradingMode.CFD == "cfd"
    assert TradingMode.STOCKS == "stocks"

    # Test CapitalComConfig
    config = CapitalComConfig(
        api_key="test_key",
        username="test_user",
        password="test_pass",
        demo_mode=True,
        auto_execute=False
    )
    assert config.api_key == "test_key"
    assert config.demo_mode is True

    print("✅ CFD models test passed!")


def test_capital_com_agent():
    """Test Capital.com agent functionality."""
    print("🧪 Testing Capital.com agent...")

    # Test configuration
    config = {
        "trading_mode": "cfd",
        "cfd_config": {
            "max_leverage": 10,
            "default_leverage": 5,
            "risk_limits": {
                "max_risk_per_trade": 0.01,
                "stop_loss_required": True,
            }
        },
        "capital_com": {
            "api_key": "test_key",
            "username": "test_user",
            "password": "test_pass",
            "demo_mode": True,
            "auto_execute": False,
        },
        "results_dir": "./test_results"
    }

    # Create agent
    agent = CapitalComExecutionAgent(config, demo_mode=True)
    assert agent.demo_mode is True
    assert agent.api_key == "test_key"

    # Test instrument mapping
    assert agent._map_instrument_to_epic("EURUSD=X") == "EURUSD"
    assert agent._map_instrument_to_epic("AAPL") == "AAPL"
    assert agent._map_instrument_to_epic("SPY") == "US500"

    # Test trading decision parsing
    test_decision = "FINAL TRANSACTION PROPOSAL: **BUY**"
    test_plan = """
    Leverage Ratio: 10:1
    Position Size: $10,000
    Entry Price Target: 1.0750
    Stop-Loss: 1.0720
    Take-Profit: 1.0810
    Risk Amount: $300
    """

    execution_plan = agent._parse_trading_decision(
        test_decision, test_plan, "EURUSD")

    assert execution_plan["action"] == "BUY"
    assert execution_plan["leverage"] == 10
    assert execution_plan["position_size"] == 10000.0
    assert execution_plan["entry_price"] == 1.0750
    assert execution_plan["stop_loss"] == 1.0720
    assert execution_plan["take_profit"] == 1.0810
    assert execution_plan["risk_amount"] == 300.0

    print("✅ Capital.com agent test passed!")


def test_execution_node():
    """Test execution node creation and processing."""
    print("🧪 Testing execution node...")

    config = {
        "trading_mode": "cfd",
        "cfd_config": {
            "max_leverage": 10,
            "default_leverage": 5,
        },
        "capital_com": {
            "demo_mode": True,
            "auto_execute": False,
        },
        "results_dir": "./test_results"
    }

    agent = CapitalComExecutionAgent(config, demo_mode=True)
    execution_node = agent.create_execution_node(None, None)

    # Test state with trading decision
    test_state = {
        "final_trade_decision": "FINAL TRANSACTION PROPOSAL: **BUY**",
        "trader_investment_plan": """
        Market Analysis Summary: EUR/USD showing bullish momentum

        Position Details:
        - Leverage Ratio: 5:1
        - Position Size: $5,000
        - Entry Price Target: 1.0800
        - Stop-Loss: 1.0750 (50 pips)
        - Take-Profit: 1.0850 (50 pips)
        - Risk Amount: $250 (1% of account)

        FINAL TRANSACTION PROPOSAL: **BUY**
        """,
        "company_of_interest": "EURUSD",
        "config": config
    }

    # Execute the node
    result = execution_node(test_state)

    assert "execution_plan" in result
    assert "api_requests_logged" in result
    assert result["capital_com_ready"] is True

    plan = result["execution_plan"]
    assert plan["action"] == "BUY"
    assert plan["instrument"] == "EURUSD"
    assert plan["leverage"] == 5
    assert plan["position_size"] == 5000.0

    print("✅ Execution node test passed!")


def test_api_request_preparation():
    """Test API request preparation."""
    print("🧪 Testing API request preparation...")

    config = {
        "capital_com": {
            "api_key": "test_key",
            "demo_mode": True,
        },
        "results_dir": "./test_results"
    }

    agent = CapitalComExecutionAgent(config, demo_mode=True)

    execution_plan = {
        "instrument": "EURUSD",
        "action": "BUY",
        "leverage": 10,
        "position_size": 10000,
        "entry_price": 1.0800,
        "stop_loss": 1.0750,
        "take_profit": 1.0850,
    }

    # Test position request
    position_request = agent._prepare_position_request(execution_plan)

    assert position_request["method"] == "POST"
    assert "positions" in position_request["endpoint"]
    assert position_request["body"]["epic"] == "EURUSD"
    assert position_request["body"]["direction"] == "BUY"
    assert position_request["body"]["stopLevel"] == 1.0750
    assert position_request["body"]["profitLevel"] == 1.0850

    # Test stop-loss request
    stop_loss_request = agent._prepare_stop_loss_request(execution_plan)

    assert stop_loss_request["method"] == "POST"
    assert "workingorders" in stop_loss_request["endpoint"]
    assert stop_loss_request["body"]["type"] == "STOP"
    assert stop_loss_request["body"]["level"] == 1.0750

    # Test session request
    session_request = agent.prepare_session_request()

    assert session_request["method"] == "POST"
    assert "session" in session_request["endpoint"]
    assert session_request["body"]["encryptedPassword"] is False

    print("✅ API request preparation test passed!")


def run_all_tests():
    """Run all CLI CFD integration tests."""
    print("🚀 Starting CLI CFD Integration Tests...")
    print("=" * 60)

    try:
        test_cfd_models()
        test_capital_com_agent()
        test_execution_node()
        test_api_request_preparation()

        print("\n" + "=" * 60)
        print("🎉 All tests passed! CLI CFD integration is working correctly.")
        print("✅ Ready to run from CLI with: python cli/main.py analyze")
        print("=" * 60)

        return True

    except Exception as e:
        print(f"\n❌ Test failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
