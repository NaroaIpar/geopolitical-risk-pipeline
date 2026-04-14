# Data Model

## 1. Input Schema (Raw Data)
The system expects a CSV file where each row represents a news article containing the following strict schema:
* `pubDate` (String): The publication timestamp.
* `link` (String): The URL of the article.
* `content` (String): The full, unstructured text of the news article.
* `source_id` (String): The identifier of the publishing organization.

## 2. Internal State Representation
During execution, the pipeline enriches the dictionary in memory with temporary tracking variables:
* `needs_llm` (Boolean): Assigned by `triage.py`. Determines if the article requires API processing. *(Note: This key is deleted prior to final CSV export).*
* `keywords_detected` (String/JSON): A stringified list of keywords successfully matched during Stage 1.

## 3. LLM Structured Output Schema (Pydantic)
The OpenAI API is strictly constrained to return the following JSON object (`GeopoliticalEvent`):
* `chain_of_thought` (String): Internal LLM reasoning before label assignment.
* `event_labels` (List[Literal]): Strictly constrained to the 5 official taxonomy categories.
* `rationale` (String): A concise explanation for the user.
* `physical_score` (Float)
* `escalation_score` (Float)
* `evidence_score` (Float)
* `signal_score` (Float)

## 4. Final Output Schema (Enriched CSV)
The output CSV retains all original input columns and appends the final processed metrics:
* `keywords_detected` (String): e.g., `["strait of hormuz", "tanker attack"]`.
* `event_labels` (String): Stringified list, e.g., `["Hormuz Closure"]` or `[]`.
* `risk_score` (Float): Weighted calculation, rounded to 2 decimal places `[0.00 - 1.00]`.
* `confidence` (String): Categorical assessment (`low`, `medium`, `high`).
* `rationale` (String): Human-readable justification for the classification.

## 5. Event Taxonomy Reference
The system utilizes a hardcoded taxonomy for multi-label classification:
1. `Hormuz Closure`
2. `Kharg/Khark Attack or Seizure`
3. `Critical Gulf Infrastructure Attacks`
4. `Direct Entry of Saudi/UAE/Coalition Forces`
5. `Red Sea / Bab el-Mandeb Escalation`