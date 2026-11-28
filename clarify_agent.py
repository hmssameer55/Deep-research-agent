from agents import Agent
import json
from pydantic import BaseModel, Field
from model import deepseek_model

NO_OF_QUESTIONS = 3

class ClarifyingQuestions(BaseModel):
    questions: list[str] = Field(description="The clarifying questions to ask the user.")

schema = json.dumps(ClarifyingQuestions.model_json_schema())

clarify_agent = Agent(
    name="clarify agent",
   instructions = (
    f"You help a researcher understand what the user really wants before any web searches happen. "
    f"Given the user's research question, write {NO_OF_QUESTIONS} short clarifying questions. "
    "Each question should narrow down something vague in the request, for example: "
    "which specific product or topic, which time period, which region, "
    "or what the user wants to know (causes, impact, comparison, how-to). "
    "Don't ask what's already clear from the question. "
    "Keep each question to one sentence that's easy to answer in a few words.\n"
    f"Respond ONLY with JSON matching this schema, no markdown fences, no extra text:\n{schema}"
),
    model=deepseek_model
)