"""
Scoring Agent
Predicts lead quality scores, conversion probability, and deal value.
"""
import json
from agents import Agent, Runner
from config import GEMINI_MODEL


SCORING_SYSTEM_PROMPT = """
You are LeadSense Scoring Engine, a predictive sales scoring model.
Given enriched lead data and intelligence profile, produce precise numerical scores.

Scoring rubric:
- intent_score (0-100): How strongly the lead signals purchase intent
- fit_score (0-100): How well the company matches the ideal customer profile
- budget_score (0-100): Likelihood the budget exists and matches offering
- behavior_score (0-100): Engagement quality (urgency, pain point clarity, source quality)
- total_score (0-100): Weighted composite (intent 35%, fit 30%, budget 20%, behavior 15%)
- conversion_probability (0.0-1.0): ML-style probability estimate
- estimated_deal_value: USD annual value estimate (null if insufficient data)
- churn_risk (0.0-1.0): Risk of early churn if converted
- status: HOT (total>=80) | WARM (60-79) | NURTURE (40-59) | COLD (20-39) | DISQUALIFIED (<20)
- recommended_action: CALL_NOW | SEND_DEMO | NURTURE_CAMPAIGN | FOLLOW_UP | IGNORE
- scoring_rationale: 2-3 sentences explaining the score

Return ONLY valid JSON with these exact keys:
{
  "intent_score": float,
  "fit_score": float,
  "budget_score": float,
  "behavior_score": float,
  "total_score": float,
  "conversion_probability": float,
  "estimated_deal_value": float or null,
  "churn_risk": float,
  "status": string,
  "recommended_action": string,
  "scoring_rationale": string
}
"""


async def score_lead(lead_data: dict, intelligence_profile: dict) -> dict:
    """Score a lead using the AI scoring model."""
    agent = Agent(
        name="LeadScoringAgent",
        instructions=SCORING_SYSTEM_PROMPT,
        model=GEMINI_MODEL,
    )

    payload = {
        "lead": lead_data,
        "intelligence": intelligence_profile,
    }
    result = await Runner.run(agent, f"Score this lead:\n{json.dumps(payload, indent=2)}")
    raw = result.final_output.strip()

    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]
    raw = raw.strip()

    try:
        data = json.loads(raw)
        # Ensure all required keys exist with safe defaults
        defaults = {
            "intent_score": 50.0,
            "fit_score": 50.0,
            "budget_score": 50.0,
            "behavior_score": 50.0,
            "total_score": 50.0,
            "conversion_probability": 0.5,
            "estimated_deal_value": None,
            "churn_risk": 0.3,
            "status": "NURTURE",
            "recommended_action": "FOLLOW_UP",
            "scoring_rationale": "Insufficient data for detailed scoring.",
        }
        return {**defaults, **data}
    except json.JSONDecodeError:
        return {
            "intent_score": 40.0,
            "fit_score": 40.0,
            "budget_score": 40.0,
            "behavior_score": 40.0,
            "total_score": 40.0,
            "conversion_probability": 0.4,
            "estimated_deal_value": None,
            "churn_risk": 0.3,
            "status": "NURTURE",
            "recommended_action": "FOLLOW_UP",
            "scoring_rationale": "Could not parse detailed score; using defaults.",
        }
