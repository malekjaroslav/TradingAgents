import questionary
import os
from typing import List, Optional, Tuple, Dict

from cli.models import AnalystType, TradingMode, CapitalComConfig

ANALYST_ORDER = [
    ("Market Analyst", AnalystType.MARKET),
    ("Social Media Analyst", AnalystType.SOCIAL),
    ("News Analyst", AnalystType.NEWS),
    ("Fundamentals Analyst", AnalystType.FUNDAMENTALS),
    ("CFD Specialist", AnalystType.CFD),
]


def get_ticker() -> str:
    """Prompt the user to enter a ticker symbol."""
    ticker = questionary.text(
        "Enter the ticker symbol to analyze:",
        validate=lambda x: len(
            x.strip()) > 0 or "Please enter a valid ticker symbol.",
        style=questionary.Style(
            [
                ("text", "fg:green"),
                ("highlighted", "noinherit"),
            ]
        ),
    ).ask()

    if not ticker:
        console.print("\n[red]No ticker symbol provided. Exiting...[/red]")
        exit(1)

    return ticker.strip().upper()


def get_analysis_date() -> str:
    """Prompt the user to enter a date in YYYY-MM-DD format."""
    import re
    from datetime import datetime

    def validate_date(date_str: str) -> bool:
        if not re.match(r"^\d{4}-\d{2}-\d{2}$", date_str):
            return False
        try:
            datetime.strptime(date_str, "%Y-%m-%d")
            return True
        except ValueError:
            return False

    date = questionary.text(
        "Enter the analysis date (YYYY-MM-DD):",
        validate=lambda x: validate_date(x.strip())
        or "Please enter a valid date in YYYY-MM-DD format.",
        style=questionary.Style(
            [
                ("text", "fg:green"),
                ("highlighted", "noinherit"),
            ]
        ),
    ).ask()

    if not date:
        console.print("\n[red]No date provided. Exiting...[/red]")
        exit(1)

    return date.strip()


def select_analysts(
        default: Optional[List[AnalystType]] = None) -> List[AnalystType]:
    """Select analysts using an interactive checkbox."""
    # Create choices with default selections
    choices = []
    for display, value in ANALYST_ORDER:
        # Check if this analyst should be selected by default
        checked = default and value in default
        choices.append(
            questionary.Choice(
                display,
                value=value,
                checked=checked))

    selection = questionary.checkbox(
        "Select Your [Analysts Team]:",
        choices=choices,
        instruction="\n- Press Space to select/unselect analysts\n- Press 'a' to select/unselect all\n- Press Enter when done",
        validate=lambda x: len(
            x) > 0 or "You must select at least one analyst.",
        style=questionary.Style(
            [
                ("checkbox-selected", "fg:green"),
                ("selected", "fg:green noinherit"),
                ("highlighted", "noinherit"),
                ("pointer", "noinherit"),
            ]
        ),
    ).ask()

    if not selection:
        console.print("\n[red]No analysts selected. Exiting...[/red]")
        exit(1)

    return selection


def select_research_depth() -> int:
    """Select research depth using an interactive selection."""

    # Define research depth options with their corresponding values
    DEPTH_OPTIONS = [
        ("Shallow - Quick research, few debate and strategy discussion rounds", 1),
        ("Medium - Middle ground, moderate debate rounds and strategy discussion", 3),
        ("Deep - Comprehensive research, in depth debate and strategy discussion", 5),
    ]

    choice = questionary.select(
        "Select Your [Research Depth]:",
        choices=[
            questionary.Choice(display, value=value) for display, value in DEPTH_OPTIONS
        ],
        instruction="\n- Use arrow keys to navigate\n- Press Enter to select",
        style=questionary.Style(
            [
                ("selected", "fg:yellow noinherit"),
                ("highlighted", "fg:yellow noinherit"),
                ("pointer", "fg:yellow noinherit"),
            ]
        ),
    ).ask()

    if choice is None:
        console.print("\n[red]No research depth selected. Exiting...[/red]")
        exit(1)

    return choice


def select_shallow_thinking_agent(provider) -> str:
    """Select shallow thinking llm engine using an interactive selection."""

    # Define shallow thinking llm engine options with their corresponding
    # model names
    SHALLOW_AGENT_OPTIONS = {
        "openai": [
            ("GPT-4o-mini - Fast and efficient for quick tasks", "gpt-4o-mini"),
            ("GPT-4.1-nano - Ultra-lightweight model for basic operations", "gpt-4.1-nano"),
            ("GPT-4.1-mini - Compact model with good performance", "gpt-4.1-mini"),
            ("GPT-4o - Standard model with solid capabilities", "gpt-4o"),
            ("GPT-5 - Latest model from OpenAI", "gpt-5"),
        ],
        "anthropic": [
            ("Claude Haiku 3.5 - Fast inference and standard capabilities",
             "claude-3-5-haiku-latest"),
            ("Claude Sonnet 3.5 - Highly capable standard model",
             "claude-3-5-sonnet-latest"),
            ("Claude Sonnet 3.7 - Exceptional hybrid reasoning and agentic capabilities",
             "claude-3-7-sonnet-latest"),
            ("Claude Sonnet 4 - High performance and excellent reasoning",
             "claude-sonnet-4-0"),
        ],
        "google": [
            ("Gemini 2.0 Flash-Lite - Cost efficiency and low latency",
             "gemini-2.0-flash-lite"),
            ("Gemini 2.0 Flash - Next generation features, speed, and thinking",
             "gemini-2.0-flash"),
            ("Gemini 2.5 Flash - Adaptive thinking, cost efficiency",
             "gemini-2.5-flash-preview-05-20"),
        ],
        "openrouter": [
            ("Meta: Llama 4 Scout", "meta-llama/llama-4-scout:free"),
            ("Meta: Llama 3.3 8B Instruct - A lightweight and ultra-fast variant of Llama 3.3 70B",
             "meta-llama/llama-3.3-8b-instruct:free"),
            ("google/gemini-2.0-flash-exp:free - Gemini Flash 2.0 offers a significantly faster time to first token",
             "google/gemini-2.0-flash-exp:free"),
        ],
        "ollama": [
            ("llama3.1 local", "llama3.1"),
            ("llama3.2 local", "llama3.2"),
        ]
    }

    choice = questionary.select(
        "Select Your [Quick-Thinking LLM Engine]:",
        choices=[
            questionary.Choice(display, value=value)
            for display, value in SHALLOW_AGENT_OPTIONS[provider.lower()]
        ],
        instruction="\n- Use arrow keys to navigate\n- Press Enter to select",
        style=questionary.Style(
            [
                ("selected", "fg:magenta noinherit"),
                ("highlighted", "fg:magenta noinherit"),
                ("pointer", "fg:magenta noinherit"),
            ]
        ),
    ).ask()

    if choice is None:
        console.print(
            "\n[red]No shallow thinking llm engine selected. Exiting...[/red]"
        )
        exit(1)

    return choice


def select_deep_thinking_agent(provider) -> str:
    """Select deep thinking llm engine using an interactive selection."""

    # Define deep thinking llm engine options with their corresponding model
    # names
    DEEP_AGENT_OPTIONS = {
        "openai": [
            ("GPT-4.1-nano - Ultra-lightweight model for basic operations", "gpt-4.1-nano"),
            ("GPT-4.1-mini - Compact model with good performance", "gpt-4.1-mini"),
            ("GPT-4o - Standard model with solid capabilities", "gpt-4o"),
            ("o4-mini - Specialized reasoning model (compact)", "o4-mini"),
            ("o3-mini - Advanced reasoning model (lightweight)", "o3-mini"),
            ("o3 - Full advanced reasoning model", "o3"),
            ("o1 - Premier reasoning and problem-solving model", "o1"),
            ("GPT-5 - Latest model from OpenAI", "gpt-5"),
        ],
        "anthropic": [
            ("Claude Haiku 3.5 - Fast inference and standard capabilities",
             "claude-3-5-haiku-latest"),
            ("Claude Sonnet 3.5 - Highly capable standard model",
             "claude-3-5-sonnet-latest"),
            ("Claude Sonnet 3.7 - Exceptional hybrid reasoning and agentic capabilities",
             "claude-3-7-sonnet-latest"),
            ("Claude Sonnet 4 - High performance and excellent reasoning",
             "claude-sonnet-4-0"),
            ("Claude Opus 4 - Most powerful Anthropic model", "	claude-opus-4-0"),
        ],
        "google": [
            ("Gemini 2.0 Flash-Lite - Cost efficiency and low latency",
             "gemini-2.0-flash-lite"),
            ("Gemini 2.0 Flash - Next generation features, speed, and thinking",
             "gemini-2.0-flash"),
            ("Gemini 2.5 Flash - Adaptive thinking, cost efficiency",
             "gemini-2.5-flash-preview-05-20"),
            ("Gemini 2.5 Pro", "gemini-2.5-pro-preview-06-05"),
        ],
        "openrouter": [
            ("DeepSeek V3 - a 685B-parameter, mixture-of-experts model",
             "deepseek/deepseek-chat-v3-0324:free"),
            ("Deepseek - latest iteration of the flagship chat model family from the DeepSeek team.",
             "deepseek/deepseek-chat-v3-0324:free"),
        ],
        "ollama": [
            ("llama3.1 local", "llama3.1"),
            ("qwen3", "qwen3"),
        ]
    }

    choice = questionary.select(
        "Select Your [Deep-Thinking LLM Engine]:",
        choices=[
            questionary.Choice(display, value=value)
            for display, value in DEEP_AGENT_OPTIONS[provider.lower()]
        ],
        instruction="\n- Use arrow keys to navigate\n- Press Enter to select",
        style=questionary.Style(
            [
                ("selected", "fg:magenta noinherit"),
                ("highlighted", "fg:magenta noinherit"),
                ("pointer", "fg:magenta noinherit"),
            ]
        ),
    ).ask()

    if choice is None:
        console.print(
            "\n[red]No deep thinking llm engine selected. Exiting...[/red]")
        exit(1)

    return choice


def select_llm_provider() -> tuple[str, str]:
    """Select the OpenAI api url using interactive selection."""
    # Define OpenAI api options with their corresponding endpoints
    BASE_URLS = [
        ("OpenAI", "https://api.openai.com/v1"),
        ("Anthropic", "https://api.anthropic.com/"),
        ("Google", "https://generativelanguage.googleapis.com/v1"),
        ("Openrouter", "https://openrouter.ai/api/v1"),
        ("Ollama", "http://localhost:11434/v1"),
    ]

    choice = questionary.select(
        "Select your LLM Provider:",
        choices=[
            questionary.Choice(display, value=(display, value))
            for display, value in BASE_URLS
        ],
        instruction="\n- Use arrow keys to navigate\n- Press Enter to select",
        style=questionary.Style(
            [
                ("selected", "fg:magenta noinherit"),
                ("highlighted", "fg:magenta noinherit"),
                ("pointer", "fg:magenta noinherit"),
            ]
        ),
    ).ask()

    if choice is None:
        console.print("\n[red]no OpenAI backend selected. Exiting...[/red]")
        exit(1)

    display_name, url = choice
    print(f"You selected: {display_name}\tURL: {url}")

    return display_name, url


def get_trading_mode() -> TradingMode:
    """Prompt the user to select trading mode (Stocks or CFD)."""
    from rich.console import Console
    console = Console()

    choice = questionary.select(
        "Select trading mode:",
        choices=[
            questionary.Choice("📈 Traditional Stocks", TradingMode.STOCKS),
            questionary.Choice("⚡ CFD Trading (Leveraged)", TradingMode.CFD),
        ],
        style=questionary.Style([
            ("question", "fg:green bold"),
            ("answer", "fg:magenta"),
            ("selected", "fg:magenta noinherit"),
            ("highlighted", "fg:magenta noinherit"),
            ("pointer", "fg:magenta noinherit"),
        ]),
    ).ask()

    if choice is None:
        console.print("\n[red]No trading mode selected. Exiting...[/red]")
        exit(1)

    if choice == TradingMode.CFD:
        console.print("\n[yellow]⚠️  CFD Trading Selected:[/yellow]")
        console.print("   • Leveraged positions (up to 30:1)")
        console.print("   • Higher risk/reward potential")
        console.print("   • Margin requirements apply")
        console.print("   • Overnight financing costs")

    return choice


def get_cfd_configuration() -> Dict:
    """Get CFD-specific configuration from user."""
    from rich.console import Console
    console = Console()

    console.print("\n[cyan]CFD Configuration[/cyan]")

    # Get leverage preference
    leverage = questionary.select(
        "Select maximum leverage for CFD trades:",
        choices=[
            questionary.Choice("🟢 Conservative (1:5)", 5),
            questionary.Choice("🟡 Moderate (1:10)", 10),
            questionary.Choice("🟠 Aggressive (1:20)", 20),
            questionary.Choice("🔴 Maximum (1:30)", 30),
        ],
        default=10,
    ).ask()

    if leverage is None:
        leverage = 10

    # Get risk per trade
    risk_per_trade = questionary.select(
        "Maximum risk per trade (% of account):",
        choices=[
            questionary.Choice("🟢 Conservative (0.5%)", 0.005),
            questionary.Choice("🟡 Moderate (1%)", 0.01),
            questionary.Choice("🟠 Aggressive (2%)", 0.02),
            questionary.Choice("🔴 High Risk (3%)", 0.03),
        ],
        default=0.01,
    ).ask()

    if risk_per_trade is None:
        risk_per_trade = 0.01

    return {
        "max_leverage": leverage,
        "default_leverage": min(leverage, 10),  # Use conservative default
        "margin_requirement": 1 / leverage,
        "risk_limits": {
            "max_risk_per_trade": risk_per_trade,
            "max_daily_risk": risk_per_trade * 3,  # 3x single trade risk
            "stop_loss_required": True,
        }
    }


def get_capital_com_configuration() -> CapitalComConfig:
    """Get Capital.com API configuration from user."""
    from rich.console import Console
    console = Console()

    console.print("\n[cyan]Capital.com API Configuration[/cyan]")
    console.print("💡 Set environment variables or enter manually:")
    console.print("   • CAPITAL_COM_API_KEY")
    console.print("   • CAPITAL_COM_USERNAME")
    console.print("   • CAPITAL_COM_PASSWORD")

    # Check environment variables first
    api_key = os.getenv("CAPITAL_COM_API_KEY")
    username = os.getenv("CAPITAL_COM_USERNAME")
    password = os.getenv("CAPITAL_COM_PASSWORD")

    # If env vars not set, prompt user
    if not api_key:
        api_key = questionary.password(
            "Enter Capital.com API Key (or press Enter to skip):",
            default=""
        ).ask() or None

    if not username:
        username = questionary.text(
            "Enter Capital.com Username (or press Enter to skip):",
            default=""
        ).ask() or None

    if not password:
        password = questionary.password(
            "Enter Capital.com Password (or press Enter to skip):",
            default=""
        ).ask() or None

    # Demo mode selection
    demo_mode = questionary.confirm(
        "Use demo mode? (Recommended for testing)",
        default=True
    ).ask()

    if demo_mode is None:
        demo_mode = True

    # Auto-execute selection
    auto_execute = False
    if api_key and username and password:
        auto_execute = questionary.confirm(
            "Enable automatic trade execution? (⚠️  Will place real trades!)",
            default=False
        ).ask() or False

        if auto_execute and not demo_mode:
            console.print("\n[red bold]⚠️  LIVE TRADING ENABLED![/red bold]")
            console.print(
                "[red]This will place real trades with real money![/red]")
            confirm = questionary.confirm(
                "Are you absolutely sure you want to enable live trading?",
                default=False
            ).ask()
            if not confirm:
                auto_execute = False
                console.print(
                    "[green]✅ Auto-execution disabled for safety[/green]")

    return CapitalComConfig(
        api_key=api_key,
        username=username,
        password=password,
        demo_mode=demo_mode,
        auto_execute=auto_execute
    )


def validate_capital_com_config(config: CapitalComConfig) -> bool:
    """Validate Capital.com configuration."""
    if config.auto_execute and not all(
            [config.api_key, config.username, config.password]):
        return False
    return True
