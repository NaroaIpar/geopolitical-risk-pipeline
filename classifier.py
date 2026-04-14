# classifier.py
from openai import OpenAI
from pydantic import BaseModel
from typing import Literal # Import Literal to enforce strict options
import config
from prompt_builder import build_prompt_inputs

# Define the exact strings allowed
AllowedLabels = Literal[
    "Hormuz Closure",
    "Kharg/Khark Attack or Seizure",
    "Critical Gulf Infrastructure Attacks",
    "Direct Entry of Saudi/UAE/Coalition Forces",
    "Red Sea / Bab el-Mandeb Escalation"
]

class GeopoliticalEvent(BaseModel):
    chain_of_thought: str # The LLM will write its logic here first.
    event_labels: list[AllowedLabels] 
    rationale: str
    physical_score: float
    escalation_score: float
    evidence_score: float
    signal_score: float

client = OpenAI(api_key=config.OPENAI_API_KEY)

def analyze_article(article_content):
    """
    Sends the article to OpenAI using the Responses API and forces 
    the output into the GeopoliticalEvent schema.
    """
    # Get our properly formatted developer/user inputs
    api_inputs = build_prompt_inputs(article_content)

    # Use the new Responses API with .parse()
    response = client.responses.parse(
        model="gpt-4o-mini", 
        input=api_inputs,
        text_format=GeopoliticalEvent, # This forces the JSON structure
    )
    
    # Extract the beautifully parsed Python object
    parsed_result = response.output_parsed
    
    return parsed_result