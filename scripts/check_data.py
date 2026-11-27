"""Check published artifacts using only the Python standard library."""
import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/cleaned"

ARTIFACT_PATTERNS = [
    ("searching_for", re.compile(r"Searching for:", re.I)),
    ("generating_answers", re.compile(r"Generating answers for you", re.I)),
    ("broken_sup_link", re.compile(r"</a>\[<sup>")),
    ("zwsp", re.compile(r"&#x200B;|\u200b")),
    ("oct_30_template", re.compile(r"Sun, 30 Oct 2022")),
]


def read(path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def check():
    summary = json.loads((DATA / "summary.json").read_text(encoding="utf-8"))
    original_path = ROOT / "data/original/conversations.jsonl"
    assert hashlib.sha256(original_path.read_bytes()).hexdigest() == summary["original_sha256"]

    original = read(original_path)
    clean = read(DATA / "conversations.jsonl")
    selfchecker = read(DATA / "selfchecker-general.jsonl")
    persona = read(DATA / "persona-candidates.jsonl")
    repaired = read(DATA / "repaired.jsonl")
    augmented = read(DATA / "conversations-augmented.jsonl")
    review = read(DATA / "review.jsonl")
    excluded = read(DATA / "excluded.jsonl")
    audit = read(DATA / "audit.jsonl")
    repair_audit = read(DATA / "repair-audit.jsonl")

    for rows, key in [
        (original, "input_records"),
        (clean, "cleaned_records"),
        (selfchecker, "selfchecker_general_records"),
        (persona, "persona_candidates"),
        (repaired, "repaired_records"),
        (augmented, "augmented_records"),
        (review, "review_records"),
        (excluded, "excluded_records"),
        (repair_audit, "repair_candidates_reviewed"),
    ]:
        assert len(rows) == summary[key], key
        assert len({r["id"] for r in rows}) == len(rows), key

    original_ids = {r["id"] for r in original}
    clean_ids = {r["id"] for r in clean}
    partition = [r["id"] for rows in (clean, selfchecker, review, excluded) for r in rows]
    assert len(partition) == len(original) and set(partition) == original_ids
    assert len(audit) == len(original) and {r["id"] for r in audit} == original_ids

    assert persona == [r for r in clean if r["category"] in ("persona", "mixed")]
    assert augmented == [{**r, "synthetic": False} for r in clean] + repaired
    assert len({json.dumps(r["messages"], sort_keys=True) for r in augmented}) == len(augmented)

    for row in augmented + selfchecker:
        messages = row["messages"]
        assert messages and len(messages) % 2 == 0, row["id"]
        for i, message in enumerate(messages):
            assert message["role"] == ("user" if i % 2 == 0 else "assistant"), row["id"]
            assert isinstance(message["content"], str) and message["content"].strip(), row["id"]

    for row in clean + repaired:
        joined = "\n".join(m["content"] for m in row["messages"])
        for name, pat in ARTIFACT_PATTERNS:
            assert not pat.search(joined), f"{row['id']} matched {name}"

    for row in repaired:
        assert row["synthetic"] is True
        assert row["original_id"] in original_ids
        assert row["original_id"] not in clean_ids
        assert row["augmentation"]["model"] in ("gpt-6.1-sol", "gemini-v2-repair")

    print(
        f"OK: {len(original)} original, {len(clean)} clean ({len(persona)} persona), "
        f"{len(selfchecker)} selfchecker, {len(repaired)} repaired, {len(augmented)} augmented."
    )


if __name__ == "__main__":
    check()
