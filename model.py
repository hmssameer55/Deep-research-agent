import os
from dotenv import load_dotenv
from openai import AsyncOpenAI
from agents import OpenAIChatCompletionsModel, set_tracing_export_api_key

# Load API keys from the .env file into environment variables
load_dotenv(override=True)

# Traces are always uploaded to OpenAI (platform.openai.com/traces),
# so give the tracer the OpenAI key even though the agents use DeepSeek
tracing_export_api_key = os.getenv("OPENAI_API_KEY")

set_tracing_export_api_key(tracing_export_api_key)

# DeepSeek speaks the same API as OpenAI, so we reuse the OpenAI client
# and just point it at DeepSeek's URL with DeepSeek's key
deepseek_client = AsyncOpenAI(
    base_url="https://api.deepseek.com",
    api_key=os.getenv("DEEPSEEK_API_KEY")
)

# Wrap the client into a model object the Agents SDK understands.
# Every agent in this project imports and uses this one model.
deepseek_model = OpenAIChatCompletionsModel(
    model="deepseek-chat",
    openai_client=deepseek_client,
)