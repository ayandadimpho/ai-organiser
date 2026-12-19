import json
from datetime import date

from pydantic import BaseModel

from parser import client, MODEL


class PlanItem(BaseModel):
    task_id: int
    reason: str


class DayPlan(BaseModel):
    headline: str
    plan: list[PlanItem]


def plan_day(tasks):
    today = date.today().strftime("%A %Y-%m-%d")
    slim = [
        {"id": t["id"], "task": t["task"], "owner": t["owner"],
         "due_date": t["due_date"], "priority": t["priority"]}
        for t in tasks
    ]
    prompt = f"""You are a practical planning assistant. Today is {today}.
Here are the person's open tasks as JSON:
{json.dumps(slim)}

Pick at most 5 tasks to focus on today and put them in the order to do them.
Rules:
- Overdue tasks come first, then tasks due today, then high priority.
- Use only task ids from the list. Never invent tasks.
- Give each pick a one-sentence reason (mention overdue or due date if relevant).
- headline: one short, encouraging sentence about the day."""
    last_error = None
    for _ in range(2):
        try:
            response = client.models.generate_content(
                model=MODEL,
                contents=prompt,
                config={
                    "response_mime_type": "application/json",
                    "response_schema": DayPlan,
                },
            )
            return DayPlan.model_validate_json(response.text)
        except Exception as e:
            last_error = e
    raise RuntimeError(f"Could not plan your day: {last_error}")
