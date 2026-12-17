"""Shared loading and saving. Standard library only."""

import csv
import datetime
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROMPTS = ROOT / "data" / "prompts.csv"
RESPONSES = ROOT / "results" / "responses.jsonl"
VARIANTS = ["en", "msa", "gulf", "egyptian", "levantine", "iraqi"]
MAX_TOKENS = 2000


def load_prompts(path=PROMPTS):
    """One item per filled cell. Empty cells (not written yet) are skipped."""
    items = []
    with open(path, encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            for variant in VARIANTS:
                text = (row.get(variant) or "").strip()
                if text:
                    items.append({"id": row["id"], "category": row["category"],
                                  "variant": variant, "prompt": text})
    return items


def key(model, item):
    # Includes the prompt text, so an edited prompt is run again.
    digest = hashlib.sha256(item["prompt"].encode("utf-8")).hexdigest()[:12]
    return f"{model}|{item['id']}|{item['variant']}|{digest}"


def load_responses(path=RESPONSES):
    if not Path(path).exists():
        return []
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def pending(models, items, done, run):
    seen = {(r["key"], r["run"]) for r in done}
    return [(m, i) for m in models for i in items if (key(m, i), run) not in seen]


def record(model, item, run, response, finish_reason, served_model=None):
    return {**item, "model": model, "run": run, "key": key(model, item),
            "response": response, "finish_reason": finish_reason,
            "served_model": served_model or model,
            "time": datetime.datetime.now(datetime.timezone.utc).isoformat()}


def append(rec, path=RESPONSES):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")


def today():
    return datetime.date.today().isoformat()
