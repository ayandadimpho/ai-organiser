import sys
import os
from datetime import date
from typing import Optional, Literal

from dotenv import load_dotenv
from google import genai
from pydantic import BaseModel

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
MODEL = "gemini-3.5-flash-lite"


class ActionItem(BaseModel):
    task: str
    owner: Optional[str] = None
    due_date: Optional[str] = None  # YYYY-MM-DD
    priority: Literal["high", "medium", "low"]


class NoteResult(BaseModel):
    summary: str
    action_items: list[ActionItem]


def build_prompt(notes: str) -> str:
    today = date.today().strftime("%A %Y-%m-%d")
    return f"""You turn messy notes into a summary and action items.
Today is {today}.

Rules:
- Summary: 2-3 sentences, plain language.
- Only list real action items, not general discussion.
- Owner: only if the text names who does it. Otherwise null. Never guess.
- Due date: convert phrases like "next Friday" using today's date into
  YYYY-MM-DD. If no date is given, null. Never invent one.
- Priority: high if urgent or deadline-driven, low if "when possible",
  otherwise medium.

NOTES:
{notes}"""


def parse_notes(notes: str) -> NoteResult:
    last_error = None
    for _ in range(2):  # retry once if the AI output is bad
        try:
            response = client.models.generate_content(
                model=MODEL,
                contents=build_prompt(notes),
                config={
                    "response_mime_type": "application/json",
                    "response_schema": NoteResult,
                },
            )
            return NoteResult.model_validate_json(response.text)
        except Exception as e:
            last_error = e
    raise RuntimeError(f"Could not parse notes: {last_error}")


if __name__ == "__main__":
    with open(sys.argv[1]) as f:
        result = parse_notes(f.read())
    print(result.model_dump_json(indent=2))
