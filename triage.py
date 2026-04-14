import config
import json
import re


def run_triage(data_list):
    print("Starting deterministic triage...")
    
    # Gather ALL keywords from the config and make them lowercase
    all_keywords = []
    for category_keywords in config.EVENT_KEYWORDS.values():
        for keyword in category_keywords:
            all_keywords.append(keyword.lower())

    # Loop through every article
    for article_i, article in enumerate(data_list):
        
        # Get the content and make it lowercase
        content_lower = article.get("content", "").lower()

        # Check for keywords
        found_words = []
        for keyword in all_keywords:
            # \b means "word boundary". re.escape makes sure characters like "/" don't break the code.
            if re.search(rf"\b{re.escape(keyword)}\b", content_lower):
                found_words.append(keyword)

        # Mark the dictionary based on the result
        if len(found_words) > 0:
            # Mark it as a candidate for the LLM
            article["needs_llm"] = True
            article["keywords_detected"] = json.dumps(found_words)
        else:
            # Bypass the LLM and fill in the default values required by the output CSV
            article["needs_llm"] = False
            article["event_labels"] = "[]" 
            article["risk_score"] = 0.0
            article["confidence"] = "high"
            article["rationale"] = "Bypassed by triage: No geopolitical keywords detected."
            article["keywords_detected"] = "[]"
            
    print("Triage complete!")
    return data_list