import csv
import json
import re
import time
from typing import List, Dict
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

BASE_URL = "https://www.signingsavvy.com/sentences/all"
HEADERS = {
    "User-Agent": "Mozilla/5.0"
}


def clean_text(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def looks_like_gloss(text: str) -> bool:
    letters = [ch for ch in text if ch.isalpha()]
    if not letters:
        return False
    uppercase_ratio = sum(ch.isupper() for ch in letters) / len(letters)
    return uppercase_ratio > 0.65 or any(x in text for x in ["#", "CL:", "GO-TO", "WHY?", "WHAT?"])


def split_english_and_gloss(text: str):
    text = clean_text(text)

    for match in re.finditer(r"([.!?])\s+", text):
        split_idx = match.end()
        english = text[:split_idx].strip()
        gloss = text[split_idx:].strip()

        if gloss and looks_like_gloss(gloss):
            return english, gloss

    return None, None


def scrape():
    r = requests.get(BASE_URL, headers=HEADERS, timeout=30)
    r.raise_for_status()

    soup = BeautifulSoup(r.text, "html.parser")
    rows = []
    seen = set()

    for a in soup.find_all("a", href=True):
        raw_text = clean_text(a.get_text(" ", strip=True))
        href = urljoin(BASE_URL, a["href"])

        english, gloss = split_english_and_gloss(raw_text)
        if not english or not gloss:
            continue

        key = (english, gloss)
        if key in seen:
            continue
        seen.add(key)

        rows.append({
            "english": english,
            "gloss": gloss,
            "raw_text": raw_text,
            "detail_url": href,
            "source_url": BASE_URL
        })

    return rows


def save_csv(rows, path="data/evaluation/signingsavvy_sentences.csv"):
    """Save in the same format as dev_sentences.csv (english_sentence,expected_gloss)."""
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["english_sentence", "expected_gloss"])
        for row in rows:
            writer.writerow([row["english"], row["gloss"]])


def save_json(rows, path="data/evaluation/signingsavvy_sentences.json"):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(rows, f, indent=2, ensure_ascii=False)


if __name__ == "__main__":
    import os
    # Change to project root directory
    script_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(script_dir)
    os.chdir(project_root)
    
    time.sleep(1)
    data = scrape()
    print(f"Collected {len(data)} rows")
    save_csv(data)
    save_json(data)
    print(f"Saved to data/evaluation/signingsavvy_sentences.csv")
    print(f"Saved to data/evaluation/signingsavvy_sentences.json")