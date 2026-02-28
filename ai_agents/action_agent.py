"""
Action Recommendation Agent
Determines the optimal next sales action for a lead.
"""
import json
from agents import Agent, Runner
from config import GEMINI_MODEL


ACTION_SYSTEM_PROMPT = """
You are LeadSense Action Intelligence, a senior sales strategist.
Given a scored lead profile, determine the optimal next action and full playbook.

Return a JSON object:
{
  "primary_action": "CALL_NOW | SEND_DEMO | NURTURE_CAMPAIGN | FOLLOW_UP | IGNORE",
  "action_reason": "1-2 sentence rationale",
  "timing": "immediate | within 24h | within 1 week | within 1 month | skip",
  "channel": "phone | email | linkedin | sms | none",
  "talking_points": ["point1", "point2", "point3"],
  "objection_handlers": {
    "price": "response to price objection",
    "timing": "response to timing objection",
    "competitor": "response to competitor objection"
  },
  "nurture_sequence": [
    {"day": 1, "action": "...", "channel": "..."},
    {"day": 3, "action": "...", "channel": "..."},
    {"day": 7, "action": "...", "channel": "..."}
  ],
  "disqualify_reason": null or "reason if disqualifying"
}

Return ONLY valid JSON.
"""


async def recommend_action(lead_data: dict, score_data: dict, intelligence_data: dict) -> dict:
    """Recommend the best sales action for a given lead."""
    agent = Agent(
        name="ActionRecommendationAgent",
        instructions=ACTION_SYSTEM_PROMPT,
        model=GEMINI_MODEL,
    )

    payload = {
        "lead": lead_data,
        "score": score_data,
        "intelligence": intelligence_data,
    }
    result = await Runner.run(
        agent,
        f"Recommend the best action for this lead:\n{json.dumps(payload, indent=2)}"
    )
    raw = result.final_output.strip()

    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]
    raw = raw.strip()

    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        return {
            "primary_action": "FOLLOW_UP",
            "action_reason": "Insufficient data for detailed recommendation.",
            "timing": "within 24h",
            "channel": "email",
            "talking_points": [],
            "objection_handlers": {},
            "nurture_sequence": [],
            "disqualify_reason": None,
        }
