import json
import logging
from typing import Dict, Any, Optional
from datetime import datetime


class CapitalComExecutionAgent:
    """
    Capital.com API integration agent for executing CFD trades.
    Based on the Capital.com Public API documentation.

    This agent prepares API requests for:
    - Creating CFD positions
    - Setting stop-loss and take-profit orders
    - Managing existing positions
    - Retrieving market data and account info

    For now, it only logs the requests that would be sent.
    """

    def __init__(self, config: Dict[str, Any], demo_mode: bool = True):
        """
        Initialize the Capital.com execution agent.

        Args:
            config: Configuration dictionary containing API settings
            demo_mode: Whether to use demo or live API endpoints
        """
        self.config = config
        self.demo_mode = demo_mode

        # API endpoints based on Capital.com documentation
        self.base_url = (
            "https://demo-api-capital.backend-capital.com" if demo_mode
            else "https://api-capital.backend-capital.com"
        )

        # Setup logging
        self.logger = logging.getLogger("CapitalComAgent")
        self.logger.setLevel(logging.INFO)

        # API credentials (would be loaded from secure storage in production)
        self.api_key = config.get(
            "capital_com",
            {}).get(
            "api_key",
            "YOUR_API_KEY")
        self.username = config.get(
            "capital_com", {}).get(
            "username", "YOUR_USERNAME")
        self.password = config.get(
            "capital_com", {}).get(
            "password", "YOUR_PASSWORD")

        # Session tokens (would be obtained from authentication)
        self.cst_token = None
        self.security_token = None

    def create_execution_node(self, llm, memory):
        """Create the execution node for the trading graph."""

        def capital_com_execution_node(state) -> dict:
            """
            Execute CFD trades based on the final trading decision.
            For now, this only logs the API requests that would be sent.
            """

            # Extract trading decision and parameters
            final_decision = state.get("final_trade_decision", "")
            trader_plan = state.get("trader_investment_plan", "")
            company_name = state.get("company_of_interest", "")

            # Parse the trading decision to extract actionable parameters
            execution_plan = self._parse_trading_decision(
                final_decision, trader_plan, company_name)

            if execution_plan["action"] in ["BUY", "SELL"]:
                # Prepare position creation request
                position_request = self._prepare_position_request(
                    execution_plan)
                self._log_api_request("CREATE_POSITION", position_request)

                # Prepare stop-loss order if specified
                if execution_plan.get("stop_loss"):
                    stop_loss_request = self._prepare_stop_loss_request(
                        execution_plan)
                    self._log_api_request(
                        "CREATE_STOP_LOSS", stop_loss_request)

                # Prepare take-profit order if specified
                if execution_plan.get("take_profit"):
                    take_profit_request = self._prepare_take_profit_request(
                        execution_plan)
                    self._log_api_request(
                        "CREATE_TAKE_PROFIT", take_profit_request)

            elif execution_plan["action"] == "HOLD":
                self._log_decision("HOLD_POSITION", execution_plan)

            # Store execution details in state
            return {
                "execution_plan": execution_plan,
                "api_requests_logged": True,
                "capital_com_ready": True
            }

        return capital_com_execution_node

    def _parse_trading_decision(
            self, final_decision: str, trader_plan: str, company_name: str) -> Dict[str, Any]:
        """
        Parse the trading decision to extract actionable parameters for Capital.com API.
        """
        execution_plan = {
            "timestamp": datetime.now().isoformat(),
            "instrument": self._map_instrument_to_epic(company_name),
            "action": "HOLD",  # Default
            "leverage": 1,
            "position_size": 0,
            "entry_price": None,
            "stop_loss": None,
            "take_profit": None,
            "risk_amount": 0,
            "overnight_costs": 0,
            "raw_decision": final_decision,
            "raw_plan": trader_plan
        }

        # Extract action (BUY/SELL/HOLD)
        if "**BUY**" in final_decision or "BUY" in final_decision:
            execution_plan["action"] = "BUY"
        elif "**SELL**" in final_decision or "SELL" in final_decision:
            execution_plan["action"] = "SELL"

        # Extract numerical parameters using simple parsing
        # In production, would use more sophisticated NLP parsing

        # Extract leverage ratio (e.g., "Leverage Ratio: 10:1")
        if "Leverage Ratio:" in trader_plan:
            try:
                leverage_line = [line for line in trader_plan.split(
                    '\n') if 'Leverage Ratio:' in line][0]
                leverage_str = leverage_line.split(
                    ':')[1].strip().split(':')[0]
                execution_plan["leverage"] = int(leverage_str)
            except BaseException:
                execution_plan["leverage"] = self.config.get(
                    "cfd_config", {}).get("default_leverage", 10)

        # Extract position size (e.g., "Position Size: $10,000")
        if "Position Size:" in trader_plan:
            try:
                size_line = [line for line in trader_plan.split(
                    '\n') if 'Position Size:' in line][0]
                size_str = size_line.split('$')[1].split()[0].replace(',', '')
                execution_plan["position_size"] = float(size_str)
            except BaseException:
                execution_plan["position_size"] = 10000  # Default

        # Extract entry price (e.g., "Entry Price Target: 1.0750")
        if "Entry Price Target:" in trader_plan:
            try:
                entry_line = [line for line in trader_plan.split(
                    '\n') if 'Entry Price Target:' in line][0]
                entry_str = entry_line.split(':')[1].strip()
                execution_plan["entry_price"] = float(entry_str)
            except BaseException:
                pass

        # Extract stop-loss (e.g., "Stop-Loss: 1.0720")
        if "Stop-Loss:" in trader_plan:
            try:
                stop_line = [line for line in trader_plan.split(
                    '\n') if 'Stop-Loss:' in line][0]
                stop_str = stop_line.split(':')[1].strip().split()[0]
                execution_plan["stop_loss"] = float(stop_str)
            except BaseException:
                pass

        # Extract take-profit (e.g., "Take-Profit: 1.0810")
        if "Take-Profit:" in trader_plan:
            try:
                tp_line = [line for line in trader_plan.split(
                    '\n') if 'Take-Profit:' in line][0]
                tp_str = tp_line.split(':')[1].strip().split()[0]
                execution_plan["take_profit"] = float(tp_str)
            except BaseException:
                pass

        # Extract risk amount (e.g., "Risk Amount: $300")
        if "Risk Amount:" in trader_plan:
            try:
                risk_line = [line for line in trader_plan.split(
                    '\n') if 'Risk Amount:' in line][0]
                risk_str = risk_line.split('$')[1].split()[0].replace(',', '')
                execution_plan["risk_amount"] = float(risk_str)
            except BaseException:
                pass

        return execution_plan

    def _map_instrument_to_epic(self, company_name: str) -> str:
        """
        Map company/instrument names to Capital.com epic identifiers.
        Based on Capital.com's symbology.
        """
        # Common CFD instrument mappings
        instrument_mapping = {
            "EURUSD=X": "EURUSD",
            "EURUSD": "EURUSD",
            "GBPUSD=X": "GBPUSD",
            "GBPUSD": "GBPUSD",
            "USDJPY=X": "USDJPY",
            "USDJPY": "USDJPY",
            "AAPL": "AAPL",
            "APPL": "AAPL",  # Handle typo
            "TSLA": "TSLA",
            "MSFT": "MSFT",
            "SPY": "US500",  # S&P 500
            "QQQ": "US100",  # NASDAQ
            "GOLD": "GOLD",
            "SILVER": "SILVER",
            "OIL": "OIL_CRUDE",
            "NATURALGAS": "NATURALGAS"
        }

        return instrument_mapping.get(
            company_name.upper(), company_name.upper())

    def _prepare_position_request(
            self, execution_plan: Dict[str, Any]) -> Dict[str, Any]:
        """
        Prepare Capital.com position creation request.
        Based on POST /positions endpoint documentation.
        """

        # Calculate lot size based on position size and leverage
        position_size = execution_plan["position_size"]
        leverage = execution_plan["leverage"]
        lot_size = position_size / leverage  # Margin required

        # Determine direction
        direction = "BUY" if execution_plan["action"] == "BUY" else "SELL"

        request_data = {
            "epic": execution_plan["instrument"],
            "direction": direction,
            "size": lot_size,
            "orderType": "MARKET",  # Market order for immediate execution
            "timeInForce": "EXECUTE_AND_ELIMINATE",
            # Would be True for guaranteed stops (extra cost)
            "guaranteedStop": False,
            "trailingStop": False,
            "forceOpen": True,  # Force open new position
        }

        # Add limit price if entry price is specified
        if execution_plan.get("entry_price"):
            request_data["orderType"] = "LIMIT"
            request_data["level"] = execution_plan["entry_price"]

        # Add stop loss if specified
        if execution_plan.get("stop_loss"):
            request_data["stopLevel"] = execution_plan["stop_loss"]
            request_data["stopDistance"] = abs(
                execution_plan["entry_price"] -
                execution_plan["stop_loss"]) if execution_plan.get("entry_price") else None

        # Add take profit if specified
        if execution_plan.get("take_profit"):
            request_data["profitLevel"] = execution_plan["take_profit"]
            request_data["profitDistance"] = abs(
                execution_plan["take_profit"] -
                execution_plan["entry_price"]) if execution_plan.get("entry_price") else None

        return {
            "endpoint": f"{self.base_url}/api/v1/positions",
            "method": "POST",
            "headers": {
                "Content-Type": "application/json",
                "X-CAP-API-KEY": self.api_key,
                "CST": self.cst_token or "PLACEHOLDER_CST_TOKEN",
                "X-SECURITY-TOKEN": self.security_token or "PLACEHOLDER_SECURITY_TOKEN"
            },
            "body": request_data
        }

    def _prepare_stop_loss_request(
            self, execution_plan: Dict[str, Any]) -> Dict[str, Any]:
        """
        Prepare Capital.com stop-loss order request.
        """
        return {
            "endpoint": f"{self.base_url}/api/v1/workingorders",
            "method": "POST",
            "headers": {
                "Content-Type": "application/json",
                "X-CAP-API-KEY": self.api_key,
                "CST": self.cst_token or "PLACEHOLDER_CST_TOKEN",
                "X-SECURITY-TOKEN": self.security_token or "PLACEHOLDER_SECURITY_TOKEN"
            },
            "body": {
                "epic": execution_plan["instrument"],
                # Opposite direction
                "direction": "SELL" if execution_plan["action"] == "BUY" else "BUY",
                "type": "STOP",
                "level": execution_plan["stop_loss"],
                "size": execution_plan["position_size"] / execution_plan["leverage"],
                "timeInForce": "GOOD_TILL_CANCELLED"
            }
        }

    def _prepare_take_profit_request(
            self, execution_plan: Dict[str, Any]) -> Dict[str, Any]:
        """
        Prepare Capital.com take-profit order request.
        """
        return {
            "endpoint": f"{self.base_url}/api/v1/workingorders",
            "method": "POST",
            "headers": {
                "Content-Type": "application/json",
                "X-CAP-API-KEY": self.api_key,
                "CST": self.cst_token or "PLACEHOLDER_CST_TOKEN",
                "X-SECURITY-TOKEN": self.security_token or "PLACEHOLDER_SECURITY_TOKEN"
            },
            "body": {
                "epic": execution_plan["instrument"],
                # Opposite direction
                "direction": "SELL" if execution_plan["action"] == "BUY" else "BUY",
                "type": "LIMIT",
                "level": execution_plan["take_profit"],
                "size": execution_plan["position_size"] / execution_plan["leverage"],
                "timeInForce": "GOOD_TILL_CANCELLED"
            }
        }

    def _log_api_request(self, request_type: str,
                         request_data: Dict[str, Any]):
        """
        Log the API request that would be sent to Capital.com.
        """
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "request_type": request_type,
            "demo_mode": self.demo_mode,
            "request_details": request_data
        }

        self.logger.info(f"=== CAPITAL.COM API REQUEST LOG ===")
        self.logger.info(f"Type: {request_type}")
        self.logger.info(f"Demo Mode: {self.demo_mode}")
        self.logger.info(f"Endpoint: {request_data.get('endpoint', 'N/A')}")
        self.logger.info(f"Method: {request_data.get('method', 'N/A')}")
        self.logger.info(
            f"Headers: {json.dumps(request_data.get('headers', {}), indent=2)}")
        self.logger.info(
            f"Body: {json.dumps(request_data.get('body', {}), indent=2)}")
        self.logger.info("=====================================")

        # Also save to file for review
        self._save_request_log(log_entry)

    def _log_decision(self, decision_type: str,
                      execution_plan: Dict[str, Any]):
        """
        Log hold decisions and other non-trading actions.
        """
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "decision_type": decision_type,
            "instrument": execution_plan["instrument"],
            "action": execution_plan["action"],
            "reason": "No trading action required"
        }

        self.logger.info(f"=== TRADING DECISION LOG ===")
        self.logger.info(f"Decision: {decision_type}")
        self.logger.info(f"Instrument: {execution_plan['instrument']}")
        self.logger.info(f"Action: {execution_plan['action']}")
        self.logger.info("============================")

        self._save_request_log(log_entry)

    def _save_request_log(self, log_entry: Dict[str, Any]):
        """
        Save API request logs to file for review and debugging.
        """
        import os

        # Create logs directory if it doesn't exist
        log_dir = os.path.join(
            self.config.get(
                "results_dir",
                "./results"),
            "capital_com_logs")
        os.makedirs(log_dir, exist_ok=True)

        # Save log with timestamp
        log_filename = f"capital_com_requests_{datetime.now().strftime('%Y-%m-%d')}.jsonl"
        log_path = os.path.join(log_dir, log_filename)

        with open(log_path, "a") as f:
            f.write(json.dumps(log_entry) + "\n")

    def prepare_session_request(self) -> Dict[str, Any]:
        """
        Prepare Capital.com session authentication request.
        This would be called first to obtain CST and X-SECURITY-TOKEN.
        """
        return {
            "endpoint": f"{self.base_url}/api/v1/session",
            "method": "POST",
            "headers": {
                "Content-Type": "application/json",
                "X-CAP-API-KEY": self.api_key
            },
            "body": {
                "identifier": self.username,
                "password": self.password,
                "encryptedPassword": False
            }
        }

    def prepare_account_info_request(self) -> Dict[str, Any]:
        """
        Prepare request to get account information and current positions.
        """
        return {
            "endpoint": f"{self.base_url}/api/v1/accounts",
            "method": "GET",
            "headers": {
                "X-CAP-API-KEY": self.api_key,
                "CST": self.cst_token or "PLACEHOLDER_CST_TOKEN",
                "X-SECURITY-TOKEN": self.security_token or "PLACEHOLDER_SECURITY_TOKEN"
            }
        }

    def prepare_market_data_request(self, epic: str) -> Dict[str, Any]:
        """
        Prepare request to get current market data for an instrument.
        """
        return {
            "endpoint": f"{self.base_url}/api/v1/markets/{epic}",
            "method": "GET",
            "headers": {
                "X-CAP-API-KEY": self.api_key,
                "CST": self.cst_token or "PLACEHOLDER_CST_TOKEN",
                "X-SECURITY-TOKEN": self.security_token or "PLACEHOLDER_SECURITY_TOKEN"
            }
        }


def create_capital_com_execution_agent(
        llm, memory, config: Dict[str, Any], demo_mode: bool = True):
    """
    Factory function to create Capital.com execution agent.

    Args:
        llm: Language model (not used in this agent but kept for consistency)
        memory: Memory system (not used in this agent but kept for consistency)
        config: Configuration dictionary
        demo_mode: Whether to use demo API endpoints

    Returns:
        Capital.com execution node function
    """
    agent = CapitalComExecutionAgent(config, demo_mode)
    return agent.create_execution_node(llm, memory)
