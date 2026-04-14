# prompt_builder.py
import config

def build_prompt_inputs(article_content):
    
    # We dynamically build a formatted string that explains each category 
    # using the keywords from our config file.
    taxonomy_rubric = ""
    for category, keywords in config.EVENT_KEYWORDS.items():
        # Joins the keywords into a readable comma-separated list
        keyword_string = ", ".join(keywords)
        taxonomy_rubric += f"- {category}: Look for concepts related to {keyword_string}.\n"

    developer_instructions = f"""
    You are an expert geopolitical risk analyst. 
    Your task is to analyze the provided news article and identify events related to 
    geopolitical escalation involving Iran, the US, and Israel.
    
    You must extract the exact event labels from the official taxonomy below. 
    DO NOT invent your own labels. If no events match, return an empty list.
    
    Official Taxonomy & Definitions:
    {taxonomy_rubric}
    
    Provide a concise rationale, and evaluate the operational reality by scoring 
    the following from 0.0 to 1.0:
    - physical_score: Measures real/imminent disruption of energy/shipping.
    - escalation_score: Measures expansion into regional/multinational confrontation.
    - evidence_score: Measures factual reporting vs speculation.
    - signal_score: Measures internal consistency of the article (no contradictions).
    """
    
    return [
        {"role": "developer", "content": developer_instructions},
        {"role": "user", "content": f"Analyze this article:\n\n{article_content}"}
    ]