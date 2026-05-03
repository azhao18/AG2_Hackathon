import asyncio
import os
import fitz  # PyMuPDF
from dotenv import load_dotenv

load_dotenv()

from autogen.beta import Agent, tool, Context
from autogen.beta.config import OpenAIConfig

# PDF extraction function
# Note: This is used as a helper function in this script.
@tool
async def extract_text_from_pdf(pdf: str, context: Context) ->str:
    doc = fitz.open(pdf)
    text = ""
    for page in doc:
        text += page.get_text()
    return text

config = OpenAIConfig(
    model="google/gemini-2.5-flash",
    streaming=True,
    api_key=os.environ["OPENAI_API_KEY"],
    base_url="https://openrouter.ai/api/v1",
    max_completion_tokens=1024,
    temperature=0.2,  # Lower temperature for more consistent financial analysis
)

# Prompt template
SYSTEM_PROMPT = """
You are an expert research assistant. Read the PDF file, which is a research paper text, and extract:
- Research question
- Key findings
- Assumptions
- Hypothesis
- General findings

If any element is not explicitly stated, respond "Not specified." Do not invent information.

Summarize your findings in a concise paragraph.
"""

async def main():
    pdf_path = "paper1.pdf"  # Ensure this file exists
    
    if not os.path.exists(pdf_path):
        print(f"Error: {pdf_path} not found.")
        return

    # 1. Extract text from PDF
    # Get the Agent to load this with their tool
    # paper_text = await extract_text_from_pdf(pdf=pdf_path)
    
    # 2. Format instructions with truncated text (to stay within context limits)
    # instructions = SYSTEM_PROMPT.format(paper_text=paper_text[:15000])

    # 3. Initialize the Agent
    cherry = Agent(
        config=config,
        name="cherry",
        prompt = SYSTEM_PROMPT, # The agent can open the PDF and read it as part of their tool call, no need to inject
        tools =[extract_text_from_pdf],

    )

    # 4. Run the analysis
    response = await cherry.ask(f"Please analyze the provided research paper text located at {pdf_path}")
    print(response.body)

if __name__ == "__main__":
    asyncio.run(main())