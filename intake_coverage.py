"""Check approved fictional intake examples against a human-authored plan."""
import argparse
import json
import re
from pathlib import Path

KEY = re.compile(r"[a-z][a-z0-9_-]{0,49}")


def identifier(value, what):
    if not isinstance(value, str) or not KEY.fullmatch(value):
        raise ValueError(f"invalid {what}")
    return value


def label(value):
    if (not isinstance(value, str) or not value.strip() or value.strip() != value
            or len(value) > 100 or not value.isprintable()):
        raise ValueError("invalid outcome label")
    return value


def fields(value, required):
    if not isinstance(value, dict) or set(value) != set(required):
        raise ValueError("unexpected or missing fields")


def evaluate(payload):
    fields(payload, ("required", "examples"))
    raw_map, examples = payload["required"], payload["examples"]
    if not isinstance(raw_map, dict) or not raw_map or not isinstance(examples, list):
        raise ValueError("expected nonempty required map and examples list")
    rules = {identifier(choice, "choice"): label(outcome) for choice, outcome in raw_map.items()}
    buckets = {choice: [] for choice in rules}
    unknown, seen = [], set()
    for example in examples:
        fields(example, ("id", "choice", "outcome"))
        example_id = identifier(example["id"], "example id")
        choice = identifier(example["choice"], "choice")
        outcome = label(example["outcome"])
        if example_id in seen:
            raise ValueError("duplicate example id")
        seen.add(example_id)
        if choice not in rules:
            unknown.append({"id": example_id, "choice": choice})
        else:
            buckets[choice].append((example_id, outcome))

    choices = []
    for choice, expected in sorted(rules.items()):
        observations = sorted(buckets[choice])
        wrong = [{"id": key, "observed": observed} for key, observed in observations if observed != expected]
        status = "MISSING" if not observations else "REVIEW" if wrong else "COVERED"
        choices.append({"choice": choice, "status": status, "expected": expected,
                        "matching_ids": [key for key, val in observations if val == expected],
                        "mismatches": wrong})
    unknown.sort(key=lambda row: row["id"])
    totals = {state: sum(row["status"] == state for row in choices)
              for state in ("COVERED", "MISSING", "REVIEW")}
    return {"verdict": "PASS" if totals["COVERED"] == len(rules) and not unknown else "HOLD",
            "counts": totals, "choices": choices, "unplanned": unknown}


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON field")
        result[key] = value
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("fixture", type=Path)
    args = parser.parse_args()
    try:
        result = evaluate(json.loads(args.fixture.read_text(encoding="utf-8"), object_pairs_hook=unique_object))
    except (OSError, ValueError) as error:
        parser.exit(2, f"Invalid fixture: {error}\n")
    print(json.dumps(result, indent=2, ensure_ascii=True))
    return int(result["verdict"] != "PASS")


if __name__ == "__main__":
    raise SystemExit(main())
