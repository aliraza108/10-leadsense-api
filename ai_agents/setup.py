"""
Central place for openai-agents SDK configuration.
Must be imported BEFORE any other agent modules.
"""
import os
from agents import (
    set_default_openai_api,
    set_tracing_disabled,
    AsyncOpenAI,
    set_default_openai_client,
)
from config import GEMINI_API_KEY, GEMINI_BASE_URL

_initialized = False


def init_agents():
    global _initialized
    if _initialized:
        return

    client = AsyncOpenAI(
        base_url=GEMINI_BASE_URL,
        api_key=GEMINI_API_KEY,
    )
    set_default_openai_api("chat_completions")
    set_default_openai_client(client=client)
    set_tracing_disabled(True)
    _initialized = True
