# Implementation Plan

## Overview
This document outlines the phased approach for developing the Geopolitical News Risk Detection pipeline. The development is divided into sequential phases to ensure smooth integration and testing at each step.

## Phase 1: Project Setup and I/O
* **Goal:** Establish the repository structure, configure static variables, and ensure data flows correctly from input CSV to output CSV.
* **Tasks:**
  * Create file structure (`main.py`, `config.py`, `triage.py`, etc.).
  * Define keyword sets in `config.py` based on the 5 event taxonomies.
  * Implement CSV reading and writing functions in `io_csv.py`.
  * Set up CLI arguments using `argparse` in `main.py`.

## Phase 2: Stage 1 - Triage (Deterministic)
* **Goal:** Build the filtering mechanism to reduce noise and isolate candidate articles.
* **Tasks:**
  * Implement keyword matching logic in `triage.py`.
  * Tag articles that bypass the LLM with `risk_score = 0.0` and `confidence = high`.

## Phase 3: Stage 2 - LLM Classification (OpenAI API)
* **Goal:** Integrate the OpenAI API using Structured Outputs to extract exact event labels, rationale, and component scores.
* **Tasks:**
  * Define the JSON Schema (Pydantic model) for the API response.
  * Draft the system prompt in `prompt_builder.py`.
  * Implement the API call logic in `classifier.py`.

## Phase 4: Scoring and Post-Processing
* **Goal:** Calculate final risk and confidence metrics based on the provided formulas.
* **Tasks:**
  * Implement the risk score formula: `0.45*physical + 0.35*escalation + 0.20*evidence`.
  * Implement the confidence score formula and mapping logic (`low`, `medium`, `high`).
  * Ensure edge cases (like score bounding between 0.0 and 1.0) are handled in `utils.py`.

## Phase 5: Pipeline Integration and Testing
* **Goal:** Connect all modules and validate the final outputs.
* **Tasks:**
  * Orchestrate the full flow in `main.py` (I/O -> Triage -> Classifier -> Scorer).
  * Run a test batch of articles to ensure the output CSV generates correctly and matches the required schema.