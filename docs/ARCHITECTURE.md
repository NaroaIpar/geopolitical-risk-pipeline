# System Architecture

## High-Level Design
The pipeline is designed with strict separation of concerns, ensuring that I/O operations, algorithmic math, deterministic filtering, and AI network calls are entirely decoupled. This modularity allows for easy iteration (e.g., swapping the LLM provider or updating the math formulas) without breaking the rest of the system.

## Data Flow
1. **Ingestion:** `main.py` parses CLI arguments and calls `io_csv.py` to load the CSV into memory as a list of dictionaries.
2. **Filtering:** Data passes through `triage.py`. Articles receive a `needs_llm` boolean flag based on regex keyword matching.
3. **Prompt Generation:** For flagged articles, `prompt_builder.py` dynamically injects the taxonomy from `config.py` into a strict Developer/User message array.
4. **AI Inference:** `classifier.py` sends the prompt to the OpenAI Responses API, utilizing `gpt-4o-mini` and Structured Outputs to return a strongly-typed Pydantic object.
5. **Post-Processing:** `scoring.py` extracts the raw numbers from the Pydantic object, calculates the final `risk_score` and categorical `confidence`, bounded by rules in `utils.py`.
6. **Export:** `main.py` cleans temporary internal variables and delegates the final save to `io_csv.py`.

## Module Breakdown

* `main.py`: The orchestrator. Handles CLI execution, sequential looping, and error handling (try/except fallbacks for API timeouts).
* `config.py`: The central source of truth for static variables, containing the `EVENT_KEYWORDS` taxonomy.
* `io_csv.py`: Handles safe reading and writing of CSV files, including `newline=''` handling for multi-line text blocks.
* `triage.py`: Implements `O(N)` deterministic filtering using word-boundary Regular Expressions to minimize false positives.
* `prompt_builder.py`: Constructs the context window, explicitly defining the rubric for the LLM to prevent taxonomy hallucination.
* `classifier.py`: Manages the external network call. Defines the `GeopoliticalEvent` Pydantic schema using `Literal` typing to physically enforce output constraints.
* `scoring.py`: Houses the mathematical formulas defined in the specification. Translates proxy signals (label count) into `model_score`.
* `utils.py`: Contains minor helper functions, such as `clip_and_round` to ensure all scores remain strictly within `[0.00, 1.00]`.


