# System Evaluation & Performance Audit

## Overview
To ensure the Geopolitical News Risk Detection pipeline meets the precision and robustness requirements outlined in the Whitehole specification, a manual audit was conducted on the full `result.csv` output batch. 

The pipeline's two-stage architecture (Deterministic Triage $\rightarrow$ LLM Contextualization $\rightarrow$ Algorithmic Scoring) proved highly effective at filtering noise and extracting structured data. However, the audit also revealed specific edge cases in how the proxy confidence scoring handles dense reporting.

---

## Part 1: System Strengths

### 1. High-Efficiency Noise Filtering (True Negative via Triage)
* **Sample:** *Indian Express* - "FPIs looking at Indian equity market... war in West Asia..."
* **System Output:** Bypassed LLM | `risk_score`: 0.0 | `confidence`: High
* **Analysis:** The deterministic triage system successfully evaluated this article as background macroeconomic noise. Because the article only used broad terms like "West Asia" and "war" without hitting our strict word-boundary keywords (like "Hormuz" or "Kharg"), it bypassed the API entirely. This proves the Stage 1 filter is highly cost-efficient.

### 2. Contextual Disambiguation (False Positive Prevention via LLM)
* **Sample:** *Standard UK* - "Sofia Rodriguez art exhibition... capture the imagination..."
* **System Output:** `keywords_detected`: ["capture"] | `event_labels`: [] | `risk_score`: 0.20 | `confidence`: High
* **Analysis:** This showcases the necessity of the two-stage pipeline. The Stage 1 Triage flagged the word "capture" (a valid keyword for Kharg Seizure). However, the Stage 2 LLM read the context, realized it was metaphorically describing an art exhibition, and confidently rejected it. The system correctly scored it as noise rather than blindly relying on the keyword match.

### 3. Complex Multi-Threat Detection (True Positive)
* **Sample:** *National Post* - "Iran war escalation enters fifth week as Houthi enter the fray..."
* **System Output:** `event_labels`: ["Hormuz Closure", "Critical Gulf Infrastructure Attacks", "Direct Entry...", "Red Sea Escalation"]
* **Analysis:** The system successfully parsed a highly dense, complex geopolitical update. It accurately mapped a sprawling narrative (tanker threats, US troop deployments, Houthi missile strikes) to the strict taxonomy provided in the Prompt Rubric, proving excellent classification recall.

---

## Part 2: Failure Cases & Algorithmic Blind Spots

### 1. The Multi-Label Confidence Penalty
* **Sample:** *National Post* (referenced above).
* **System Output:** `risk_score`: 0.83 | `confidence`: Medium
* **Analysis:** While the classification was accurate, the system assigned a "Medium" confidence to a definitive global crisis. This is a flaw in the `derive_model_score` heuristic. Currently, the script assumes that returning $\ge 3$ labels implies LLM uncertainty or hallucination, artificially dragging the final confidence score down. In reality, dense summary articles genuinely contain multiple overlapping events.
* **Proposed Fix:** Adjust the `derive_model_score` function to evaluate the *ratio* of detected labels to article length, or iterate the prompt to have the LLM output an explicit "certainty percentage" natively.

### 2. Market Commentary vs. Active Events
* **Sample:** *Yahoo Finance* - "Vanguard Energy Index Fund ETF... Disruption of shipping through the Strait of Hormuz..."
* **System Output:** Frequently flags as an active event with moderate physical scores.
* **Analysis:** The LLM struggles to distinguish between an article reporting a *new* attack and an article summarizing the *market impact* of an ongoing/past disruption. Because the ETF article explicitly discusses the Strait of Hormuz and war risk insurance, the LLM flags it as an active geopolitical event rather than secondary financial commentary.
* **Proposed Fix:** Update the `prompt_builder.py` Developer Instructions with a negative constraint: *"Do not classify secondary market commentary or ETF performance summaries as active geopolitical events, even if they reference taxonomy keywords."*