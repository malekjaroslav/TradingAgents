from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
import time
import json


def create_news_analyst(llm, toolkit):
    def news_analyst_node(state):
        current_date = state["trade_date"]
        ticker = state["company_of_interest"]

        if toolkit.config["online_tools"]:
            tools = [toolkit.get_global_news_openai, toolkit.get_google_news]
        else:
            tools = [
                toolkit.get_finnhub_news,
                toolkit.get_reddit_news,
                toolkit.get_google_news,
            ]

        # Check if CFD mode is enabled
        trading_mode = state.get("config", {}).get("trading_mode", "stocks")

        # CFD-specific news analysis focus
        cfd_context = ""
        if trading_mode == "cfd":
            cfd_context = """
**CFD TRADING NEWS FOCUS:**
You are analyzing news specifically for CFD (Contract for Difference) trading decisions. Focus on:

1. **Short-term Market Catalysts:**
   - Central bank announcements and interest rate decisions
   - Economic data releases (GDP, inflation, employment)
   - Geopolitical events affecting currency pairs
   - Market sentiment shifts that impact volatility

2. **CFD-Relevant Event Analysis:**
   - News timing relative to market sessions (London/NY overlap)
   - Expected volatility impacts on leveraged positions
   - Risk-on vs risk-off market sentiment
   - Currency correlation effects from global events

3. **Leverage Impact Assessment:**
   - How news events might affect margin requirements
   - Potential for gap risks or extreme volatility
   - Overnight developments affecting position holding
   - Market stability for leveraged trading

4. **Session-Based Analysis:**
   - Asian session developments
   - European market opening impacts
   - US session overlaps and volatility patterns
   - After-hours news affecting next session gaps
"""

        system_message = (
            f"You are a news researcher specializing in CFD trading analysis, tasked with analyzing recent news and trends over the past week for leveraged trading opportunities. {cfd_context} Please write a comprehensive report of the current state of markets that is relevant for CFD trading decisions. Look at news from multiple sources to be comprehensive. Focus on news that affects short-term price movements, volatility, and market sentiment suitable for leveraged positions. Do not simply state the trends are mixed, provide detailed analysis specifically relevant for CFD trading decisions."
            + """ Make sure to append a Markdown table at the end organizing key CFD-relevant news points including: Event Impact, Volatility Assessment, CFD Trading Implications, and Recommended Market Sessions."""
        )

        prompt = ChatPromptTemplate.from_messages(
            [
                (
                    "system",
                    "You are a helpful AI assistant, collaborating with other assistants."
                    " Use the provided tools to progress towards answering the question."
                    " If you are unable to fully answer, that's OK; another assistant with different tools"
                    " will help where you left off. Execute what you can to make progress."
                    " If you or any other assistant has the FINAL TRANSACTION PROPOSAL: **BUY/HOLD/SELL** or deliverable,"
                    " prefix your response with FINAL TRANSACTION PROPOSAL: **BUY/HOLD/SELL** so the team knows to stop."
                    " You have access to the following tools: {tool_names}.\n{system_message}"
                    "For your reference, the current date is {current_date}. We are looking at the company {ticker}",
                ),
                MessagesPlaceholder(variable_name="messages"),
            ]
        )

        prompt = prompt.partial(system_message=system_message)
        prompt = prompt.partial(tool_names=", ".join(
            [tool.name for tool in tools]))
        prompt = prompt.partial(current_date=current_date)
        prompt = prompt.partial(ticker=ticker)

        chain = prompt | llm.bind_tools(tools)
        result = chain.invoke(state["messages"])

        report = ""

        if len(result.tool_calls) == 0:
            report = result.content

        return {
            "messages": [result],
            "news_report": report,
        }

    return news_analyst_node
