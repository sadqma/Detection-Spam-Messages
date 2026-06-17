#!/usr/bin/env python3
"""
Build curated UI examples: clean text + only messages the model classifies confidently.
Outputs: data/curated-examples.json, web/dataset-examples.json
"""

import json
import random
import re
import sys
from pathlib import Path

import joblib
import pandas as pd

import sys
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "ml"))
from train_model import extract_features

ROOT = Path(__file__).resolve().parent.parent
CSV_PATH = ROOT / "data" / "spam.csv"
MODEL_PATH = ROOT / "ml" / "artifacts" / "spam_model.pkl"
CURATED_PATH = ROOT / "data" / "curated-examples.json"
WEB_PATH = ROOT / "web" / "dataset-examples.json"

HAM_DOMAINS = [
    "gmail.com", "outlook.com", "yahoo.com", "icloud.com",
    "proton.me", "university.edu", "company.co.uk",
]
SPAM_DOMAINS = [
    "free-msg.com", "promo-winner.net", "prize-alert.biz",
    "txt-reward.co", "mob-offers.info", "claim-now.ru", "urgent-notify.xyz",
]
HAM_USERS = ["alex.m", "sam.k", "maria.l", "john.doe", "team.updates", "mom", "office"]
SPAM_USERS = ["winner", "promo", "freegift", "alert", "prize.claim", "notify", "urgent"]

MIN_PROB = 0.68
WEB_SAMPLES = 150


def clean_text(text: str) -> str | None:
    if not isinstance(text, str):
        return None

    s = text.replace("\x00", "")
    # Common latin-1 / UTF-8 mojibake for pound sign and similar
    replacements = {
        "å£": "£",
        "Ã‚Â£": "£",
        "Ã£": "£",
        "â‚¬": "€",
        "Ã©": "é",
        "Ã": "",
    }
    for old, new in replacements.items():
        s = s.replace(old, new)

    s = s.replace("\\", "")
    s = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", "", s)
    s = re.sub(r"\s+", " ", s).strip()

    if len(s) < 20 or len(s) > 280:
        return None
    if s.startswith("0A$"):
        return None
    if s.count('"') > 2:
        return None
    if re.search(r"[^\x20-\x7E£€]", s):
        # Drop messages with unusual symbols (keep basic Latin + £ €)
        return None

    return s


def random_sender(label: str) -> str:
    users = HAM_USERS if label == "ham" else SPAM_USERS
    domains = HAM_DOMAINS if label == "ham" else SPAM_DOMAINS
    return f"{random.choice(users)}@{random.choice(domains)}"


def main() -> None:
    if not MODEL_PATH.exists():
        print("Train model first: python ml/train_model.py", file=sys.stderr)
        sys.exit(1)

    model = joblib.load(MODEL_PATH)
    df = pd.read_csv(CSV_PATH, encoding="latin-1")[["v1", "v2"]]
    df.columns = ["label", "text"]

    pools: dict[str, list[str]] = {"ham": [], "spam": []}
    seen: dict[str, set[str]] = {"ham": set(), "spam": set()}

    for _, row in df.iterrows():
        label = row["label"]
        if label not in pools:
            continue
        text = clean_text(row["text"])
        if not text or text in seen[label]:
            continue

        proba = model.predict_proba([text])[0]
        class_idx = 1 if label == "spam" else 0
        if proba[class_idx] < MIN_PROB:
            continue

        seen[label].add(text)
        pools[label].append(text)

    if len(pools["ham"]) < 50 or len(pools["spam"]) < 50:
        print(
            f"Warning: small curated pools ham={len(pools['ham'])} spam={len(pools['spam'])}",
            file=sys.stderr,
        )

    CURATED_PATH.write_text(
        json.dumps(pools, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(f"Curated pools: {len(pools['ham'])} ham, {len(pools['spam'])} spam -> {CURATED_PATH.name}")

    web = {
        "ham": [
            {"text": t, "domain": random_sender("ham")}
            for t in random.choices(pools["ham"], k=min(WEB_SAMPLES, len(pools["ham"])))
        ],
        "spam": [
            {"text": t, "domain": random_sender("spam")}
            for t in random.choices(pools["spam"], k=min(WEB_SAMPLES, len(pools["spam"])))
        ],
    }
    WEB_PATH.write_text(json.dumps(web, ensure_ascii=False), encoding="utf-8")
    print(f"Web fallback: {len(web['ham'])} ham, {len(web['spam'])} spam -> {WEB_PATH.name}")


if __name__ == "__main__":
    main()
