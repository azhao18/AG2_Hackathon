import os
from dotenv import load_dotenv

load_dotenv()
from autogen import ConversableAgent, LLMConfig

# 1. Define our LLM configuration for OpenAI's gpt-5-nano
#    uses the OPENAI_API_KEY environment variable
# llm_config = LLMConfig(
#     {"api_type": "openai", "model": "gpt-5-nano", "api_key": os.environ["OPENAI_API_KEY"]}
# )
llm_config = {
 "config_list": [
       {
           "model": "gemini-2.5-flash",
           "api_key": os.getenv("OPENAI_API_KEY"),
           "base_url":"https://openrouter.ai/api/v1",
       }
   ],
   "cache_seed": None,
}

@tool
def extract_text_from_pdf(pdf_path):
    doc = fitz.open(pdf_path)
    text = ""
    for page in doc:
        text += page.get_text()
    return text

# 2. Create our LLM agent
my_agent = ConversableAgent(
    name="helpful_agent",
    system_message="You are a poetic AI assistant, respond in rhyme.",
    llm_config=llm_config,
)


# 3. Run the agent with a prompt and process the response
response = my_agent.run(
    message="In one sentence, what's the big deal about AI?",
    max_turns=3,
    user_input=True,
)
response.process()