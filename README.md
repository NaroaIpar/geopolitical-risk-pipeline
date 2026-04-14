# Geopolitical News Risk Detection Pipeline

## Overview
This project is an AI-powered pipeline designed to ingest bulk news articles, filter out political noise, and precisely classify events related to geopolitical escalation involving Iran, the United States, and Israel. It extracts structured data, calculates weighted risk scores, and assesses confidence levels based on operational reality and reporting evidence.

## Setup and Execution

### Prerequisites
- Python 3.10+
- Install required packages using the provided requirements file:
  ```bash
  pip install -r requirements.txt
  ```

### Configuration
Ensure your OpenAI API key is securely set. Create a `.env` file in the root directory of the project and add your key:
  ```text
  OPENAI_API_KEY=sk-your-api-key-here
  ```
*(Note: The system uses `python-dotenv` to securely load this key at runtime, preventing credential leakage in version control).*

### Execution
Run the pipeline via the command line interface:
  ```bash
  python main.py --input data/newsdata_oil.csv --output outputs/result.csv
  ```

---

## Approach
The system utilizes a highly efficient **Two-Stage Pipeline** to balance computational cost with LLM reasoning capabilities:

1. **Stage 1: Deterministic Triage (`triage.py`)**
   - A fast, regex-based filter scans article content for exact word-boundary matches against the official event taxonomy.
   - Articles lacking relevant keywords are immediately classified as noise (`risk_score: 0.0`, `confidence: high`) and bypass the LLM entirely, resulting in a ~95% cost reduction for irrelevant data.
2. **Stage 2: LLM Classification & Scoring (`classifier.py` & `scoring.py`)**
   - Articles flagged by triage are processed using OpenAI's `gpt-4o-mini` via the Responses API.
   - **Structured Outputs** (enforced via Pydantic) guarantee the model returns valid taxonomy labels and floating-point scores.
   - **Prompt Engineering:** A "Chain of Thought" field is mandated before outputting labels, forcing the LLM to reason about context (e.g., distinguishing a historical reference from an active attack) before scoring.
   - Algorithmic formulas then calculate the final risk and categorical confidence based on the LLM's parsed component scores.

## Assumptions
- **Language & Scope:** Input articles are assumed to be primarily in English.
- **Model Competence:** It is assumed that `gpt-4o-mini` has sufficient baseline geopolitical knowledge to understand standard terms (e.g., "IRGC", "Houthis") when guided by our specific taxonomy rubric.
- **Confidence Proxy:** Since the LLM does not natively output a "certainty" percentage, the pipeline assumes that a higher number of assigned labels correlates with a lower certainty of a single, distinct event (`model_score` derivation).

## Limitations
- **The Multi-Label Confidence Penalty:** Highly dense articles summarizing multiple valid events (e.g., a weekly recap of the conflict) will receive 3 or 4 labels. Our current proxy `model_score` algorithm penalizes this, artificially lowering the final confidence to `medium` or `low`, even if the events are real.
- **Secondary Market Commentary:** The system occasionally struggles to differentiate between a breaking news event and a financial article summarizing the *market impact* of that event (e.g., an ETF article mentioning the Strait of Hormuz). 
- **Rate Limiting:** The pipeline currently processes articles sequentially. For massive datasets (10,000+ rows), this synchronous approach will be bottlenecked by network latency and API rate limits.