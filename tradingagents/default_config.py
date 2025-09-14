import os

DEFAULT_CONFIG = {
    "project_dir": os.path.abspath(os.path.join(os.path.dirname(__file__), ".")),
    "results_dir": os.getenv("TRADINGAGENTS_RESULTS_DIR", "./results"),
    "data_dir": "/Users/yluo/Documents/Code/ScAI/FR1-data",
    "data_cache_dir": os.path.join(
        os.path.abspath(os.path.join(os.path.dirname(__file__), ".")),
        "dataflows/data_cache",
    ),
    # LLM settings
    "llm_provider": "openai",
    "deep_think_llm": "gpt-5",
    "quick_think_llm": "gpt-5",
    "backend_url": "https://api.openai.com/v1",
    # Debate and discussion settings
    "max_debate_rounds": 1,
    "max_risk_discuss_rounds": 1,
    "max_recur_limit": 100,
    # Tool settings
    "online_tools": True,
    # CFD-specific settings
    "trading_mode": "cfd",  # "stocks" or "cfd"
    "cfd_config": {
        "max_leverage": 30,  # Maximum leverage allowed
        "default_leverage": 10,  # Default leverage for positions
        "margin_requirement": 0.05,  # 5% margin requirement
        "overnight_financing_rate": 0.025,  # 2.5% annual financing cost
        "spread_cost": 0.0001,  # Typical spread cost in percentage
        "position_size_limits": {
            "min_position": 1000,  # Minimum position size in base currency
            "max_position": 1000000,  # Maximum position size
        },
        "risk_limits": {
            "max_risk_per_trade": 0.02,  # 2% max risk per trade
            "max_daily_risk": 0.05,  # 5% max daily risk
            "stop_loss_required": True,
        }
    },
    # Capital.com API integration settings
    "capital_com": {
        "api_key": os.getenv("CAPITAL_COM_API_KEY", "YOUR_API_KEY"),
        "username": os.getenv("CAPITAL_COM_USERNAME", "YOUR_USERNAME"),
        "password": os.getenv("CAPITAL_COM_PASSWORD", "YOUR_PASSWORD"),
        "demo_mode": True,  # Set to False for live trading
        "auto_execute": False,  # Set to True to actually execute trades
    }
}
