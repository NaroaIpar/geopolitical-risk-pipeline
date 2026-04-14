# SPEC.md

## Objective
Build a Python script that processes a CSV of news articles and identifies events related to potential geopolitical escalation involving Iran, the US, and Israel. The system must distinguish between general political noise and events with potential macroeconomic impact.

The system should prioritize **high precision**.

---

## Input
- Format: CSV file
- Language: English

### Schema (fixed):
- `pubDate`: publication datetime
- `link`: article URL
- `content`: full text of the news article
- `source_id`: source identifier

---

## Output
- Format: CSV (same rows as input, enriched with new columns)

### Required output fields:
- `event_labels`: list of detected event types (multi-label)
- `risk_score`: float between 0 and 1
- `confidence`: categorical (`low`, `medium`, `high`)
- `rationale`: short textual explanation
- `keywords_detected`: list of matched keywords

---

## Event Taxonomy
The system must classify news into the following predefined categories:

1. **Hormuz Closure**
   - Keywords:
     - Hormuz, Strait of Hormuz
     - mine, naval mine, mining
     - tanker attack, vessel attack, ship attack
     - shipping halt, transit halt, blockade
     - war risk insurance, insurance spike
     - naval incident, IRGC navy

2. **Kharg/Khark Attack or Seizure**
   - Keywords:
     - Kharg, Khark
     - oil terminal, export terminal
     - landing, amphibious landing
     - seize, takeover, capture
     - export halt, loading stop
     - offshore facilities, loading jetty

3. **Critical Gulf Infrastructure Attacks**
   - Keywords:
     - refinery, oil facility, processing plant
     - gas plant, LNG terminal
     - desalination, water plant
     - pipeline, pumping station
     - Saudi, UAE, Fujairah, Abqaiq, Ras Tanura
     - drone strike, missile strike, sabotage

4. **Direct Entry of Saudi/UAE/Coalition Forces**
   - Keywords:
     - coalition, multinational force
     - ground forces, troop deployment
     - amphibious operation
     - Saudi intervention, UAE intervention
     - joint operation, allied response
     - escalation, regional war

5. **Red Sea / Bab el-Mandeb Escalation**
   - Keywords:
     - Houthis, Houthi attacks
     - Red Sea
     - Bab el-Mandeb
     - merchant vessels, cargo ships
     - shipping reroute, diversion
     - naval escort, convoy

Each event is defined by:
- specific keywords
- macroeconomic relevance (supply disruption, escalation risk)

Multi-label classification is allowed.

---

## System Design (Required Approach)

### Two-stage pipeline

#### Stage 1: Triage (Filtering)
Goal: reduce noise and select candidate articles.

Minimum requirement:
- Rule-based keyword filtering using predefined keyword sets per event

Optional enhancement:
- Embedding-based similarity filtering

Output of this stage:
- subset of articles likely to be relevant

---

#### Stage 2: Structured Classification (LLM)
Goal: perform precise classification and reasoning.

Requirements:
- Use OpenAI API
- Enforce structured output (JSON schema)
- Extract:
  - event labels
  - risk score
  - confidence
  - rationale

The model must:
- distinguish real events vs speculative/political noise
- justify decisions concisely

---

## Risk Scoring
- `risk_score` must be a continuous value between 0.00 and 1.00.
- The score must estimate the probability that the article describes an event with potential to produce a material global macroeconomic shock.
- The score must not be a generic sentiment score.

### Scoring method
The score must be computed from three explicit dimensions, each normalized to the range 0.00 to 1.00:

1. **Physical disruption severity (`physical_score`)**
   - Measures whether the article points to real or imminent disruption of energy flows, export capacity, shipping lanes, or critical infrastructure.
   - Examples of strong signals:
     - confirmed shipping halt
     - mine deployment
     - tanker attack with operational impact
     - export terminal seizure
     - refinery / gas plant damage

2. **Escalation breadth (`escalation_score`)**
   - Measures whether the event expands the conflict from bilateral tension to broader regional or multinational confrontation.
   - Examples of strong signals:
     - direct Saudi or UAE entry
     - coalition formation
     - ground or amphibious operations
     - spread to Red Sea / Bab el-Mandeb

3. **Evidence strength (`evidence_score`)**
   - Measures how strongly the article supports the event as a real development rather than speculation, rhetoric, or commentary.
   - High values require reported facts or clear operational consequences.
   - Low values correspond to opinion pieces, political statements, warnings, threats, or hypothetical scenarios.

### Final formula
The final score must be computed as:

`risk_score = 0.45 * physical_score + 0.35 * escalation_score + 0.20 * evidence_score`

The result must be rounded to two decimal places and clipped to `[0.00, 1.00]`.

### Interpretation bands
- `0.00 - 0.19`: background political noise
- `0.20 - 0.39`: relevant tension, but no clear macro shock signal
- `0.40 - 0.59`: credible escalation signal worth monitoring
- `0.60 - 0.79`: high macro-risk event
- `0.80 - 1.00`: severe shock scenario or confirmed major disruption

### Calibration rules
- A high score requires both event relevance and evidence of real-world operational impact.
- Pure rhetoric, diplomatic threats, or commentary should usually remain below `0.40`.
- Articles about one of the five target categories should not automatically receive a high score; they must also demonstrate disruption or credible escalation.
- If the article is ambiguous, the score must be conservative.

### Output requirement
In addition to `risk_score`, the system must expose the three component scores in the intermediate structured output generated by the classifier, even if only the final `risk_score` is written to the CSV.

---

## Confidence
- `confidence` must be a categorical variable with values: `low`, `medium`, `high`.
- It reflects the reliability of the classification and scoring, not the severity of the event.

### Confidence dimensions
Confidence must be derived from three factors:

1. **Evidence clarity (`evidence_score`)**
   - Reuse the same score defined in Risk Scoring.
   - High values indicate factual reporting and operational detail.

2. **Signal consistency (`signal_score`)**
   - Measures internal consistency of the article.
   - High when:
     - multiple sentences support the same event
     - no contradictions
   - Low when:
     - mixed signals or ambiguity
     - unclear whether event actually occurred

3. **Model certainty (`model_score`)**
   - Derived from the LLM classification output.
   - Proxy signals:
     - number of detected event labels (fewer, more precise → higher score)
     - strength of rationale (specific vs generic)

Each component must be normalized to [0.00, 1.00].

### Final rule
Compute:

`confidence_score = 0.5 * evidence_score + 0.3 * signal_score + 0.2 * model_score`

Then map to categories:
- `confidence_score >= 0.70` → `high`
- `0.40 <= confidence_score < 0.70` → `medium`
- `confidence_score < 0.40` → `low`

### Calibration rules
- High confidence requires clear factual reporting and consistent signals.
- Articles dominated by speculation, opinions, or weak sourcing must not be classified as `high`.
- If multiple event labels are assigned with weak justification, confidence should decrease.
- If the system is uncertain between noise and real event, default to `low`.

### Output requirement
- Only the categorical `confidence` is required in the final CSV.
- The intermediate structured output must include the numeric `confidence_score` and its components.

---

## Constraints
- Language: Python
- Input/output: CSV only
- Batch processing (no real-time requirements)
- Intermediate storage allowed (e.g., embeddings cache)

---

## Repository Structure (Expected)

```
├── main.py
├── config.py
├── io_csv.py
├── triage.py
├── prompt_builder.py
├── classifier.py
├── scoring.py
├── utils.py
├── data/
├── outputs/
├── docs/
└── README.md
```

---

## Execution

Example:
```
python main.py --input data/newsdata.csv --output outputs/result.csv
```

---

## Deliverables
- Working script
- Clean, readable code
- CSV output
- README explaining:
  - approach
  - assumptions
  - limitations

