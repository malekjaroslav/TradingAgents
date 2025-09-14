import functools
import time
import json


def create_trader(llm, memory):
    def trader_node(state, name):
        company_name = state["company_of_interest"]
        investment_plan = state["investment_plan"]
        market_research_report = state["market_report"]
        sentiment_report = state["sentiment_report"]
        news_report = state["news_report"]
        fundamentals_report = state["fundamentals_report"]

        curr_situation = f"{market_research_report}\n\n{sentiment_report}\n\n{news_report}\n\n{fundamentals_report}"
        past_memories = memory.get_memories(curr_situation, n_matches=2)

        past_memory_str = ""
        if past_memories:
            for i, rec in enumerate(past_memories, 1):
                past_memory_str += rec["recommendation"] + "\n\n"
        else:
            past_memory_str = "No past memories found."

        # Get CFD configuration
        cfd_config = state.get("config", {}).get("cfd_config", {})
        trading_mode = state.get("config", {}).get("trading_mode", "stocks")

        # CFD-specific context
        cfd_context = ""
        if trading_mode == "cfd":
            max_leverage = cfd_config.get("max_leverage", 30)
            default_leverage = cfd_config.get("default_leverage", 10)
            margin_req = cfd_config.get("margin_requirement", 0.05)
            max_risk = cfd_config.get(
                "risk_limits", {}).get(
                "max_risk_per_trade", 0.02)

            cfd_context = f"""
**CFD TRADING PARAMETERS:**
- Available Leverage: Up to {max_leverage}:1 (Recommended: {default_leverage}:1)
- Margin Requirement: {margin_req*100}%
- Maximum Risk Per Trade: {max_risk*100}% of account balance
- Mandatory stop-loss requirement due to leverage
- Consider overnight financing costs for multi-day positions

**CFD POSITION REQUIREMENTS:**
1. Specify exact leverage ratio to use (1:1 to {max_leverage}:1)
2. Calculate position size based on account risk limit
3. Set precise stop-loss level (pips/percentage from entry)
4. Define take-profit target
5. Estimate overnight financing costs if holding beyond 1 day
6. Consider spread impact on entry/exit"""

        context = {
            "role": "user",
            "content": f"Based on a comprehensive analysis by a team of analysts, here is an investment plan tailored for {company_name}. This plan incorporates insights from current technical market trends, macroeconomic indicators, and social media sentiment. Use this plan as a foundation for evaluating your next CFD trading decision.\n\n{cfd_context}\n\nProposed Investment Plan: {investment_plan}\n\nLeverage these insights to make an informed and strategic CFD decision with specific position sizing.",
        }

        # CFD-specific system message
        system_content = f"""You are a CFD trading agent analyzing market data to make leveraged trading decisions. Based on your analysis, provide a specific recommendation with detailed position management.

{'**CFD TRADING FOCUS:** You must provide specific leverage ratios, position sizes, stop-loss levels, and take-profit targets. Consider overnight financing costs and margin requirements.' if trading_mode == 'cfd' else ''}

REQUIRED OUTPUT FORMAT:
1. Market Analysis Summary
2. Position Details:
   - Leverage Ratio: X:1
   - Position Size: $X or X units
   - Entry Price Target: X
   - Stop-Loss: X (distance in pips/%)
   - Take-Profit: X (target level)
   - Risk Amount: $X (% of account)
   - Estimated Overnight Costs: $X/day (if holding >1 day)

End with: 'FINAL TRANSACTION PROPOSAL: **BUY/HOLD/SELL**'

Learn from past mistakes: {past_memory_str}"""

        messages = [
            {
                "role": "system",
                "content": system_content,
            },
            context,
        ]

        result = llm.invoke(messages)

        return {
            "messages": [result],
            "trader_investment_plan": result.content,
            "sender": name,
        }

    return functools.partial(trader_node, name="Trader")
