# main.py
import argparse
import json


# Import our custom modules
from io_csv import read_csv_to_dict, write_dict_to_csv
from triage import run_triage
from classifier import analyze_article
from scoring import calculate_risk_score, calculate_confidence

def main():
    # 1. Setup the terminal commands
    parser = argparse.ArgumentParser(description="Geopolitical News Risk Detection Pipeline")
    parser.add_argument('--input', type=str, required=True, help="Path to the input CSV file")
    parser.add_argument('--output', type=str, required=True, help="Path to save the output CSV file")
    args = parser.parse_args()

    print(f"Starting pipeline...")
    print(f"Reading data from: {args.input}")

    # 2. Read the raw data
    data_list = read_csv_to_dict(args.input)

    # 3. Stage 1: Deterministic Triage
    triaged_data = run_triage(data_list)

    # 4. Stage 2: LLM Classification & Scoring
    print("Processing candidate articles through OpenAI... (This might take a few minutes)")
    
    for article_i, article in enumerate(triaged_data):
        # Only process articles flagged by our triage system
        if article.get("needs_llm"):
            print(f"  -> Analyzing article {article_i + 1}/{len(triaged_data)}...")
            
            try:
                # Ask OpenAI to analyze the text
                llm_result = analyze_article(article["content"])
                
                # Calculate final scores using our formulas
                final_risk = calculate_risk_score(
                    llm_result.physical_score, 
                    llm_result.escalation_score, 
                    llm_result.evidence_score
                )
                
                final_confidence = calculate_confidence(
                    llm_result.evidence_score, 
                    llm_result.signal_score, 
                    llm_result.event_labels
                )
                
                # Save the results back into the article dictionary
                # (We convert the list of labels to a JSON string so it saves nicely in the CSV)
                article["event_labels"] = json.dumps(llm_result.event_labels)
                article["risk_score"] = final_risk
                article["confidence"] = final_confidence
                article["rationale"] = llm_result.rationale
                
            except Exception as e:
                # If the API fails for one article, we don't want the whole program to crash
                print(f"  -> Error processing article {article_i + 1}: {e}")
                article["event_labels"] = "[]"
                article["risk_score"] = 0.0
                article["confidence"] = "low"
                article["rationale"] = "API Error occurred during processing."

        # Clean up the temporary 'needs_llm' flag before saving to CSV
        if "needs_llm" in article:
            del article["needs_llm"]

    # 5. Save the final results
    print(f"Saving results to: {args.output}")
    write_dict_to_csv(triaged_data, args.output)
    print("Pipeline finished successfully!")

if __name__ == "__main__":
    main()