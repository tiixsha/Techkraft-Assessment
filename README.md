# Techkraft take home Assessment

Pre-hiring technical assessment for the AI Intern role covering Python data cleaning & basic NLP, public API integration with error handling, and LLM/RAG/AI safety concepts.

## Project Structure
```text
.
├── .github/
│   └── workflows/
│       └── ci.yml
├── data/
│   ├── support_tickets.json
│   └── cleaned_tickets.json
├── tests/
│   └── test_tasks.py
├── .gitignore
├── ANSWERS.md
├── README.md
├── requirements.txt
├── task1_nlp_cleaner.py
└── task2_api_client.py
```

## Setup
```bash
git clone https://github.com/tiixsha/Techkraft-Assessment.git
cd Techkraft-Assessment
python -m venv venv
# Windows PowerShell:
.\venv\Scripts\Activate.ps1
# macOS/Linux:
# source venv/bin/activate
pip install -r requirements.txt
```

## How to Run
```bash
# Part 1: Clean, preprocess, and analyze support tickets
python task1_nlp_cleaner.py

# Part 2: Fetch sample posts with logging and fallback handling
python task2_api_client.py

# Run unit tests
pytest
```

Sample output from `python task1_nlp_cleaner.py`:
```text
Loaded 9 raw tickets -> 6 valid tickets
Tickets per category: {'IT': 3, 'HR': 2, 'Finance': 1}
Top 5 keywords: [('days', 2), ('vpn', 2), ('cannot', 1), ('company', 1), ('connect', 1)]
Saved cleaned tickets to data/cleaned_tickets.json
```

## Notes on Implementation

- **Deterministic Top-5 Tie-Break:** In task1_nlp_cleaner.py, several keywords appear only once, so analyze_tickets sorts keyword frequencies by (-count, word) (highest count first, then alphabetical order) to ensure reproducible output.
- **Offline/Error Fallback:** In task2_api_client.py, fetch_posts(url, timeout) accepts a url parameter so fallback behavior can be demonstrated with an unreachable URL.

## Assumptions & Challenges

**Assumptions:**

- **First valid duplicate wins:** If a ticket_id appears more than once, clean_tickets assumes the first valid occurrence is the one to keep.
- **English/alphanumeric text:** preprocess_text assumes English queries ([a-z0-9\s], English stop words, and -ing/-ed/-s suffixes).
- **Expected API fields:** task2_api_client.py assumes each JSONPlaceholder post contains id, title, and body fields.

**Challenges:**

- **Punctuation vs. compound words:** Removing punctuation with an empty string would merge Wi-Fi into wifi, so replacing punctuation with a space was needed to split it into [wi, fi].
- **Top-5 keyword ties:** Several words only appear once, so sorting by (-count, word) was needed to get a repeatable Top-5 list.
- **Avoiding over-stemming:** Simple suffix rules can break short words (like pass → pas), so length checks and not endswith(ss) guards were needed.
- **Testing API failures:** Making url a parameter in fetch_posts and mocking requests.get in pytest made it possible to test timeouts and offline fallbacks reliably.




