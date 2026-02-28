"""
Outreach Generation Agent
Creates highly personalized outreach messages tailored to the lead profile.
"""
import json
from agents import Agent, Runner
from config import GEMINI_MODEL


OUTREACH_SYSTEM_PROMPT = """
You are LeadSense Outreach Specialist — a world-class SDR and copywriter.
You craft highly personalized, conversion-optimized outreach messages.

Rules:
- Never use generic templates — every message must reference specific lead details
- Lead with the prospect's pain, not your product features
- Use their company name, role, and pain points naturally
- Keep emails under 150 words — concise wins
- LinkedIn messages under 80 words
- SMS under 50 words
- Call scripts: 60-second opening + key questions
- End with a clear, low-friction CTA (single ask only)

Return a JSON object:
{
  "subject": "email subject line (null for non-email)",
  "message": "the full message body",
  "key_hooks": ["hook1 used", "hook2 used"],
  "cta": "the specific call to action used",
  "personalization_score": 0-100
}

Return ONLY valid JSON — no markdown, no preamble.
"""


async def generate_outreach(
    lead_data: dict,
    score_data: dict,
    intelligence_data: dict,
    message_type: str = "email",
    tone: str = "professional",
    custom_instructions: str | None = None,
) -> dict:
    """Generate a personalized outreach message for a lead."""
    agent = Agent(
        name="OutreachAgent",
        instructions=OUTREACH_SYSTEM_PROMPT,
        model=GEMINI_MODEL,
    )

    payload = {
        "lead": lead_data,
        "score": score_data,
        "intelligence": intelligence_data,
        "message_type": message_type,
        "tone": tone,
        "custom_instructions": custom_instructions or "",
    }
    result = await Runner.run(
        agent,
        f"Generate a {message_type} outreach message:\n{json.dumps(payload, indent=2)}"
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
        # Return raw text as message
        return {
            "subject": f"Quick question for {lead_data.get('name', 'you')}",
            "message": raw,
            "key_hooks": [],
            "cta": "Schedule a quick call",
            "personalization_score": 50,
        }
