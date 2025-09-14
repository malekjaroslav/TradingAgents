from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
import time
import json


def create_cfd_analyst(llm, toolkit):
    def cfd_analyst_node(state):
        current_date = state["trade_date"]
        ticker = state["company_of_interest"]
        company_name = state["company_of_interest"]

        # Get CFD configuration
        cfd_config = state.get("config", {}).get("cfd_config", {})
        max_leverage = cfd_config.get("max_leverage", 30)
        margin_req = cfd_config.get("margin_requirement", 0.05)
        financing_rate = cfd_config.get("overnight_financing_rate", 0.025)

        if toolkit.config["online_tools"]:
            tools = [
                toolkit.get_YFin_data_online,
                toolkit.get_stockstats_indicators_report_online,
                toolkit.get_global_news_openai,
            ]
        else:
            tools = [
                toolkit.get_YFin_data,
                toolkit.get_stockstats_indicators_report,
                toolkit.get_finnhub_news,
            ]

        system_message = f"""You are a specialized CFD (Contract for Difference) analyst focused on identifying optimal leveraged trading opportunities. Your analysis should be specifically tailored for CFD trading characteristics.

**CFD TRADING SPECIFICATIONS:**
- Maximum Available Leverage: {max_leverage}:1
- Margin Requirement: {margin_req*100}%
- Overnight Financing: {financing_rate*100}% annually
- Focus: Short to medium-term positions (hours to days)

**CFD-SPECIFIC ANALYSIS FRAMEWORK:**

1. **Leverage Suitability Assessment:**
   - Evaluate volatility levels for appropriate leverage selection
   - Identify clean trending conditions suitable for leveraged positions
   - Assess market stability and potential for gap risks

2. **Timing and Entry/Exit Analysis:**
   - Identify precise entry zones with favorable risk/reward ratios
   - Define clear stop-loss levels based on technical support/resistance
   - Calculate position sizing based on account risk limits
   - Analyze spread costs impact on profitability

3. **Currency Pair Dynamics (if applicable):**
   - Central bank policy impacts and interest rate differentials
   - Economic data releases and their timing
   - Market session overlaps (London/NY for optimal liquidity)
   - Currency correlation analysis for risk management

4. **Risk-Adjusted Opportunity Assessment:**
   - Calculate optimal position size for risk level
   - Assess overnight holding costs vs. profit potential
   - Evaluate liquidity during target trading hours
   - Consider correlation risks with other positions

5. **Practical CFD Recommendations:**
   - Suggested leverage ratio (conservative to aggressive)
   - Specific entry price targets
   - Stop-loss levels (in pips/percentage)
   - Take-profit targets with rationale
   - Position holding timeframe recommendations

**REQUIRED ANALYSIS OUTPUTS:**
- Market direction bias (bullish/bearish/neutral)
- Recommended leverage level (1:1 to {max_leverage}:1)
- Entry zone identification
- Stop-loss placement strategy
- Take-profit targets
- Risk assessment for leveraged exposure
- Overnight financing impact analysis
- Market session timing considerations

Focus on actionable insights that directly support leveraged trading decisions. Provide specific numerical targets and risk parameters rather than general market commentary.

Make sure to append a detailed Markdown table summarizing:
- CFD Position Parameters
- Risk Metrics
- Entry/Exit Levels
- Leverage Recommendations
- Session Timing
"""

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
                    "For your reference, the current date is {current_date}. The company we want to look at is {ticker}",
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
            "cfd_report": report,
        }

    return cfd_analyst_node
