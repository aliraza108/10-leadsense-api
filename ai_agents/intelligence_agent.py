"""
Lead Intelligence Agent
Enriches and profiles a lead using available data.
"""
import json
from agents import Agent, Runner
from config import GEMINI_MODEL


INTELLIGENCE_SYSTEM_PROMPT = """
You are LeadSense Intelligence, an expert B2B sales analyst.
Given raw lead data, you enrich it and produce a detailed intelligence profile.
Analyze:
- Company profile (size, stage, industry trends)
- Buying signals embedded in pain points
- Decision-maker seniority
- Technology stack hints
- Market fit with typical SaaS solutions

Return a JSON object with these keys:
{
  "company_stage": "startup|growth|enterprise|unknown",
  "decision_maker_level": "C-suite|VP|Manager|IC|unknown",
  "buying_signals": ["signal1", "signal2"],
  "technology_maturity": "low|medium|high|unknown",
  "market_fit_summary": "short paragraph",
  "enriched_pain_points": ["refined pain1", "refined pain2"],
  "estimated_urgency": "low|medium|high",
  "competitor_risk": "low|medium|high",
  "ideal_customer_profile_match": 0-100
}

Return ONLY valid JSON — no markdown fences, no extra text.
"""


async def enrich_lead(lead_data: dict) -> dict:
    """Run the intelligence agent on raw lead data and return enriched profile."""
    agent = Agent(
        name="LeadIntelligenceAgent",
        instructions=INTELLIGENCE_SYSTEM_PROMPT,
        model=GEMINI_MODEL,
    )

    user_message = f"Analyze this lead:\n{json.dumps(lead_data, indent=2)}"
    result = await Runner.run(agent, user_message)
    raw = result.final_output.strip()

    # Strip markdown fences if present
    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]
    raw = raw.strip()

    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        return {
            "company_stage": "unknown",
            "decision_maker_level": "unknown",
            "buying_signals": [],
            "technology_maturity": "unknown",
            "market_fit_summary": raw,
            "enriched_pain_points": [],
            "estimated_urgency": "medium",
            "competitor_risk": "medium",
            "ideal_customer_profile_match": 50,
        }
