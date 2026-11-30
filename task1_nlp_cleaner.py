import json
import re
from collections import Counter
from pathlib import Path

STOP_WORDS = {
    "the",
    "is",
    "on",
    "and",
    "do",
    "i",
    "my",
    "to",
    "from",
    "or",
    "can",
    "how",
    "what",
    "after",
}


def clean_tickets(tickets: list[dict]) -> list[dict]:
    """Deduplicate tickets by ticket_id, drop empty queries, and strip HTML/whitespace."""
    cleaned = []
    seen_ids = set()

    for ticket in tickets:
        ticket_id = ticket.get("ticket_id")

        # Skipping ticket ids we have already kept
        if ticket_id in seen_ids:
            continue

        raw_query = ticket.get("query")
        if not isinstance(raw_query, str):
            continue

        # Replacing HTML tags (like <br>) with a space so adjacent words don't merge
        no_html = re.sub(r"<[^>]+>", " ", raw_query)
        cleaned_query = " ".join(no_html.split())

        # Skipping tickets whose query is empty or whitespace-only
        if not cleaned_query:
            continue

        # Keeping only the first valid occurrence of each ticket id
        seen_ids.add(ticket_id)

        # Copying the dict so we don't mutate the original input data
        cleaned_ticket = dict(ticket)
        cleaned_ticket["query"] = cleaned_query
        cleaned.append(cleaned_ticket)

    return cleaned


def preprocess_text(text: str, stem: bool = False) -> list[str]:
    """Lowercase text, strip punctuation, tokenize, remove stop words, and optionally stem."""
    lowered = text.lower()
    # Replace\ing punctuation with spaces so hyphenated words like "wi-fi" split into ["wi", "fi"]
    alnum_only = re.sub(r"[^a-z0-9\s]", " ", lowered)
    tokens = alnum_only.split()

    filtered_tokens = [token for token in tokens if token not in STOP_WORDS]

    if not stem:
        return filtered_tokens

    stemmed_tokens = []
    for token in filtered_tokens:
        # Applying simple suffix rules only to longer words to avoid mangling short words
        if token.endswith("ing") and len(token) > 5:
            stemmed_tokens.append(token[:-3])
        elif token.endswith("ed") and len(token) > 4:
            stemmed_tokens.append(token[:-2])
        elif token.endswith("s") and not token.endswith("ss") and len(token) > 3:
            stemmed_tokens.append(token[:-1])
        else:
            stemmed_tokens.append(token)

    return stemmed_tokens


def analyze_tickets(
    cleaned_tickets: list[dict],
    output_path: str = "data/cleaned_tickets.json",
) -> dict:
    """Count categories, print top 5 keywords, and save tokenized tickets to JSON."""
    category_counts: dict[str, int] = {}
    keyword_counts: Counter[str] = Counter()
    records = []

    for ticket in cleaned_tickets:
        category = ticket.get("category", "Unknown")
        category_counts[category] = category_counts.get(category, 0) + 1

        query = ticket["query"]
        tokens = preprocess_text(query)
        stemmed_tokens = preprocess_text(query, stem=True)
        keyword_counts.update(tokens)

        record = dict(ticket)
        record["tokens"] = tokens
        record["stemmed_tokens"] = stemmed_tokens
        records.append(record)

    # Sort by highest count first (-count), then alphabetically (word) for deterministic ties
    top_keywords = sorted(
        keyword_counts.items(),
        key=lambda item: (-item[1], item[0]),
    )[:5]

    print("Tickets per category:", category_counts)
    print("Top 5 keywords:", top_keywords)

    output_file = Path(output_path)
    output_file.parent.mkdir(parents=True, exist_ok=True)
    with output_file.open("w", encoding="utf-8") as file:
        json.dump(records, file, ensure_ascii=False, indent=2)

    return {
        "category_counts": category_counts,
        "top_keywords": top_keywords,
    }


def main() -> None:
    """Load raw support tickets, clean them, and run summary analysis."""
    input_file = Path("data/support_tickets.json")
    with input_file.open("r", encoding="utf-8") as file:
        raw_tickets = json.load(file)

    cleaned_tickets = clean_tickets(raw_tickets)
    print(f"Loaded {len(raw_tickets)} raw tickets -> {len(cleaned_tickets)} valid tickets")

    analyze_tickets(cleaned_tickets)
    print("Saved cleaned tickets to data/cleaned_tickets.json")


if __name__ == "__main__":
    main()



