#!/usr/bin/env python3
"""Parse qui-suis-je-spec.md and write assets/database.json.

Union rules:
- Keep the first anime list in full.
- Add a second-list work only when its title is absent from the first list.
- Do not invent characters.
- Fix the spec typo Aliéner d'Aquitaine -> Aliénor d'Aquitaine.
"""

from __future__ import annotations

import json
import re
import unicodedata
from pathlib import Path

SPEC = Path("/cursor/stores/bc-067e9793-44e1-40d1-b101-66afff7f9704/internal/qui-suis-je-spec.md")
OUT = Path("/agent/app/src/main/assets/database.json")

# Scientists listed under "Informatique, Tech & Sciences".
# Used only as a filter tag; the card itself is not duplicated.
SCIENCE_NAMES = {
    "Demis Hassabis",
    "Yann LeCun",
    "Geoffrey Hinton",
    "Fei-Fei Li",
    "Thomas Pesquet",
    "Neil deGrasse Tyson",
    "Brian Cox",
    "Jane Goodall",
    "Jennifer Doudna",
    "Emmanuelle Charpentier",
    "Cédric Villani",
    "Aurélien Barrau",
}

# Business figures inside the politics / public section.
BUSINESS_NAMES = {
    "Bernard Arnault",
    "Warren Buffett",
    "Aliko Dangote",
}


def slug(text: str) -> str:
    normalized = unicodedata.normalize("NFKD", text)
    ascii_text = "".join(ch for ch in normalized if not unicodedata.combining(ch))
    ascii_text = ascii_text.lower()
    ascii_text = re.sub(r"[^a-z0-9]+", "-", ascii_text).strip("-")
    return ascii_text or "item"


def unique_id(prefix: str, name: str, used: set[str]) -> str:
    base = f"{prefix}-{slug(name)}"
    candidate = base
    n = 2
    while candidate in used:
        candidate = f"{base}-{n}"
        n += 1
    used.add(candidate)
    return candidate


def split_names(blob: str) -> list[str]:
    names = [part.strip().rstrip(".") for part in blob.split(",")]
    return [name for name in names if name]


def parse_work_line(line: str) -> tuple[str, list[str]] | None:
    if " : " not in line:
        return None
    title, rest = line.split(" : ", 1)
    title = title.strip()
    chars = split_names(rest)
    if not title or not chars:
        return None
    return title, chars


def normalize_title(title: str) -> str:
    return slug(title)


def main() -> None:
    lines = SPEC.read_text(encoding="utf-8").splitlines()

    anime_primary: list[tuple[str, list[str]]] = []
    anime_extra: list[tuple[str, list[str]]] = []
    history: list[tuple[str, str, list[str]]] = []
    celebs: list[tuple[str, str, list[str]]] = []

    section = None
    current_group = None
    history_ids = {
        "1. Antiquité": ("antiquite", "Antiquité"),
        "2. Moyen Âge": ("moyen-age", "Moyen Âge"),
        "3. Renaissance & Temps Modernes": ("renaissance", "Renaissance & Temps Modernes"),
        "4. XIXe siècle": ("xixe", "XIXe siècle"),
        "5. XXe siècle": ("xxe", "XXe siècle"),
    }
    celeb_ids = {
        "1. Informatique, Tech & Sciences": ("tech", "Informatique & Tech"),
        "2. Cinéma & Séries": ("cinema", "Cinéma & Séries"),
        "3. Musique": ("musique", "Musique"),
        "4. Sport": ("sport", "Sport"),
        "5. Internet, YouTube, Streaming & Humour": ("internet", "Internet & Créateurs"),
        "6. Politique, Affaires & Personnalités Publiques": ("public", "Politique & Personnalités"),
    }

    for raw in lines:
        line = raw.strip()
        if line.startswith("CATÉGORIE 1"):
            section = "anime1"
            continue
        if line.startswith("Œuvres supplémentaires"):
            section = "anime2"
            continue
        if line.startswith("CATÉGORIE 2"):
            section = "history"
            continue
        if line.startswith("CATÉGORIE 3"):
            section = "celebs"
            continue
        if line.startswith("Note UI") or line.startswith("5. Qualité"):
            section = None
            continue
        if not line or section is None:
            continue

        if section == "anime1":
            parsed = parse_work_line(line)
            if parsed:
                anime_primary.append(parsed)
            continue
        if section == "anime2":
            parsed = parse_work_line(line)
            if parsed:
                anime_extra.append(parsed)
            continue
        if section == "history":
            if line in history_ids:
                current_group = history_ids[line]
                continue
            if current_group and not line[0].isdigit():
                history.append((current_group[0], current_group[1], split_names(line)))
            continue
        if section == "celebs":
            if line in celeb_ids:
                current_group = celeb_ids[line]
                continue
            if current_group:
                celebs.append((current_group[0], current_group[1], split_names(line)))
            continue

    primary_titles = {normalize_title(title) for title, _ in anime_primary}
    added_extra = []
    skipped_overlap = []
    for title, chars in anime_extra:
        if normalize_title(title) in primary_titles:
            skipped_overlap.append(title)
        else:
            added_extra.append((title, chars))

    used_ids: set[str] = set()
    works = []
    for title, chars in anime_primary + added_extra:
        work_id = unique_id("anime", title, used_ids)
        characters = []
        for name in chars:
            characters.append(
                {
                    "id": unique_id(work_id, name, used_ids),
                    "name": name,
                    "imageQuery": name,
                    "wikiTitle": name,
                }
            )
        works.append({"id": work_id, "title": title, "characters": characters})

    periods = []
    history_by_id: dict[str, dict] = {}
    for period_id, period_title, names in history:
        bucket = history_by_id.setdefault(
            period_id, {"id": period_id, "title": period_title, "characters": []}
        )
        for name in names:
            fixed = "Aliénor d'Aquitaine" if name == "Aliéner d'Aquitaine" else name
            bucket["characters"].append(
                {
                    "id": unique_id(f"hist-{period_id}", fixed, used_ids),
                    "name": fixed,
                    "imageQuery": fixed,
                    "wikiTitle": fixed.split(" (")[0],
                }
            )
    for period_id, _title in history_ids.values():
        periods.append(history_by_id[period_id])

    themes = []
    celeb_by_id: dict[str, dict] = {}
    for theme_id, theme_title, names in celebs:
        bucket = celeb_by_id.setdefault(
            theme_id, {"id": theme_id, "title": theme_title, "characters": []}
        )
        for name in names:
            tags = [theme_id]
            if theme_id == "tech" and name not in SCIENCE_NAMES:
                tags.append("informatique")
            if name in SCIENCE_NAMES or (theme_id == "public" and name not in BUSINESS_NAMES):
                tags.append("sciences-politique")
            if name in BUSINESS_NAMES or name in {
                "Elon Musk",
                "Bill Gates",
                "Jeff Bezos",
                "Mark Zuckerberg",
            }:
                tags.append("affaires")
            bucket["characters"].append(
                {
                    "id": unique_id(f"celeb-{theme_id}", name, used_ids),
                    "name": name,
                    "imageQuery": name,
                    "wikiTitle": name.split(" (")[0],
                    "tags": tags,
                }
            )
    for theme_id, _title in celeb_ids.values():
        themes.append(celeb_by_id[theme_id])

    # Home filters. Cards stay unique; filters only point at existing ids.
    filters = [
        {"id": "informatique", "title": "Informatique & Tech", "match": "informatique"},
        {"id": "cinema", "title": "Cinéma & Séries", "match": "cinema"},
        {"id": "musique", "title": "Musique", "match": "musique"},
        {"id": "sport", "title": "Sport", "match": "sport"},
        {"id": "internet", "title": "Internet & Créateurs", "match": "internet"},
        {"id": "affaires", "title": "Affaires", "match": "affaires"},
        {"id": "sciences-politique", "title": "Sciences & Politique", "match": "sciences-politique"},
    ]

    database = {
        "anime": {"works": works},
        "history": {"periods": periods},
        "celebrities": {"themes": themes, "filters": filters},
    }

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(database, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    anime_chars = sum(len(w["characters"]) for w in works)
    hist_chars = sum(len(p["characters"]) for p in periods)
    celeb_chars = sum(len(t["characters"]) for t in themes)
    print(f"primary works: {len(anime_primary)}")
    print(f"extra works in second list: {len(anime_extra)}")
    print(f"skipped overlapping works: {skipped_overlap}")
    print(f"added extra works: {len(added_extra)}")
    print(f"total works: {len(works)}")
    print(f"anime characters: {anime_chars}")
    print(f"history characters: {hist_chars}")
    print(f"celebrity characters: {celeb_chars}")
    print(f"total characters: {anime_chars + hist_chars + celeb_chars}")
    print(f"unique ids: {len(used_ids)}")
    alienor = [
        c["name"]
        for p in periods
        for c in p["characters"]
        if "Ali" in c["name"] and "quitaine" in c["name"]
    ]
    print(f"alienor: {alienor}")


if __name__ == "__main__":
    main()
