import time
import json


def create_risk_manager(llm, memory):
    def risk_manager_node(state) -> dict:

        company_name = state["company_of_interest"]

        history = state["risk_debate_state"]["history"]
        risk_debate_state = state["risk_debate_state"]
        market_research_report = state["market_report"]
        news_report = state["news_report"]
        fundamentals_report = state["news_report"]
        sentiment_report = state["sentiment_report"]
        trader_plan = state["investment_plan"]

        curr_situation = f"{market_research_report}\n\n{sentiment_report}\n\n{news_report}\n\n{fundamentals_report}"
        past_memories = memory.get_memories(curr_situation, n_matches=2)

        past_memory_str = ""
        for i, rec in enumerate(past_memories, 1):
            past_memory_str += rec["recommendation"] + "\n\n"

        # Get CFD configuration
        cfd_config = state.get("config", {}).get("cfd_config", {})
        trading_mode = state.get("config", {}).get("trading_mode", "stocks")

        # CFD-specific risk considerations
        cfd_risk_prompt = ""
        if trading_mode == "cfd":
            max_leverage = cfd_config.get("max_leverage", 30)
            margin_req = cfd_config.get("margin_requirement", 0.05)
            financing_rate = cfd_config.get("overnight_financing_rate", 0.025)
            max_risk_per_trade = cfd_config.get(
                "risk_limits", {}).get(
                "max_risk_per_trade", 0.02)

            cfd_risk_prompt = f"""
**CFD-SPECIFIC RISK CONSIDERATIONS:**
- Maximum Leverage: {max_leverage}:1 (Current margin requirement: {margin_req*100}%)
- Overnight Financing Cost: {financing_rate*100}% annually
- Maximum Risk Per Trade: {max_risk_per_trade*100}% of account
- Position must include stop-loss levels due to leverage
- Consider spread costs and overnight holding costs for multi-day positions
- Evaluate correlation risks for currency pairs
- Account for higher volatility due to leverage amplification

**CFD Risk Assessment Requirements:**
1. Calculate position size based on leverage and margin
2. Determine stop-loss placement for risk management
3. Assess overnight financing impact for hold periods
4. Evaluate liquidity risks during market hours
5. Consider correlation with other CFD positions
"""

        prompt = f"""As the CFD Risk Management Judge and Debate Facilitator, your goal is to evaluate the debate between three risk analysts—Risky, Neutral, and Safe/Conservative—and determine the best course of action for the CFD trader. Your decision must result in a clear recommendation: Buy, Sell, or Hold with specific CFD position sizing and risk parameters.

{cfd_risk_prompt}

Guidelines for CFD Decision-Making:
1. **Summarize Key Arguments**: Extract the strongest points from each analyst, focusing on CFD relevance.
2. **CFD Risk Calculation**: Provide specific leverage, position size, stop-loss, and take-profit levels.
3. **Financing Cost Analysis**: Consider overnight costs for positions held beyond one day.
4. **Refine the Trader's Plan**: Start with the trader's original plan, **{trader_plan}**, and adjust it based on CFD-specific insights.
5. **Learn from Past Mistakes**: Use lessons from **{past_memory_str}** to avoid previous CFD trading errors.

Deliverables:
- A clear CFD recommendation: Buy, Sell, or Hold
- Specific position sizing with leverage ratio
- Stop-loss and take-profit levels
- Risk percentage of account
- Detailed reasoning anchored in CFD-specific risks

---

**Analysts Debate History:**
{history}

---

Focus on actionable insights and continuous improvement. Build on past lessons, critically evaluate all perspectives, and ensure each decision advances better outcomes."""

        response = llm.invoke(prompt)

        new_risk_debate_state = {
            "judge_decision": response.content,
            "history": risk_debate_state["history"],
            "risky_history": risk_debate_state["risky_history"],
            "safe_history": risk_debate_state["safe_history"],
            "neutral_history": risk_debate_state["neutral_history"],
            "latest_speaker": "Judge",
            "current_risky_response": risk_debate_state["current_risky_response"],
            "current_safe_response": risk_debate_state["current_safe_response"],
            "current_neutral_response": risk_debate_state["current_neutral_response"],
            "count": risk_debate_state["count"],
        }

        return {
            "risk_debate_state": new_risk_debate_state,
            "final_trade_decision": response.content,
        }

    return risk_manager_node
