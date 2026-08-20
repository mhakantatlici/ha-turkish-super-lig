#!/usr/bin/env python3
"""Update Turkish Süper Lig season/team data for ha-turkish-super-lig."""

from __future__ import annotations

import json
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

FIXTURE_URL = "https://fixturedownload.com/feed/json/super-lig-2026"
SPORTSDB_SEARCH = "https://www.thesportsdb.com/api/v1/json/123/searchteams.php?t={team}"
OUT_DIR = Path("data")
SEASON_FILE = OUT_DIR / "2026-27.json"
TEAMS_FILE = OUT_DIR / "teams.json"

# Normalize FixtureDownload names to the canonical display names we want in HA.
NAME_MAP = {
    "Besiktas": "Beşiktaş",
    "Fenerbahçe": "Fenerbahçe",
    "Galatasaray": "Galatasaray",
    "Trabzonspor": "Trabzonspor",
    "Istanbul Basaksehir": "İstanbul Başakşehir",
    "Kasimpasa": "Kasımpaşa",
    "Gençlerbirligi": "Gençlerbirliği",
    "Gaziantep": "Gaziantep FK",
    "Çaykur Rizespor": "Çaykur Rizespor",
    "Göztepe": "Göztepe",
    "Kocaelispor": "Kocaelispor",
    "Konyaspor": "Konyaspor",
    "Samsunspor": "Samsunspor",
    "Alanyaspor": "Alanyaspor",
    "Amedspor": "Amedspor",
    "Çorum": "Çorum FK",
    "Erzurumspor": "Erzurumspor FK",
    "Eyüpspor": "Eyüpspor",
}

# Better search aliases for TheSportsDB where canonical/display names may differ.
SEARCH_MAP = {
    "Beşiktaş": "Besiktas",
    "İstanbul Başakşehir": "Istanbul Basaksehir",
    "Kasımpaşa": "Kasimpasa",
    "Gençlerbirliği": "Genclerbirligi",
    "Gaziantep FK": "Gaziantep",
    "Çorum FK": "Corum",
    "Erzurumspor FK": "Erzurumspor",
}


def get_json(url: str):
    req = urllib.request.Request(
        url,
        headers={
            "Accept": "application/json",
            "User-Agent": "ha-turkish-super-lig-updater/0.1",
        },
    )
    with urllib.request.urlopen(req, timeout=30) as response:
        return json.load(response)


def canonical(name: str) -> str:
    return NAME_MAP.get(name, name)


def resolve_team_id(name: str) -> str | None:
    query = SEARCH_MAP.get(name, name)
    url = SPORTSDB_SEARCH.format(team=urllib.parse.quote(query))
    payload = get_json(url)
    teams = payload.get("teams") or []

    # Prefer Turkish soccer clubs and exact-ish names.
    candidates = []
    for team in teams:
        if str(team.get("strSport") or "").lower() != "soccer":
            continue
        if str(team.get("strCountry") or "").lower() != "turkey":
            continue
        candidates.append(team)

    if not candidates:
        return None

    def norm(s: str) -> str:
        return (
            s.lower()
            .replace("ı", "i")
            .replace("ş", "s")
            .replace("ğ", "g")
            .replace("ü", "u")
            .replace("ö", "o")
            .replace("ç", "c")
            .replace("İ", "i")
        )

    target = norm(name)
    candidates.sort(
        key=lambda t: (
            0 if target in norm(str(t.get("strTeam") or "")) else 1,
            str(t.get("strTeam") or ""),
        )
    )
    return str(candidates[0].get("idTeam")) if candidates[0].get("idTeam") else None


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    print(f"Downloading fixture feed:\n  {FIXTURE_URL}")
    raw = get_json(FIXTURE_URL)
    if not isinstance(raw, list) or not raw:
        raise RuntimeError("Fixture feed returned no matches")

    matches = []
    team_names = set()

    for item in raw:
        home = canonical(str(item.get("HomeTeam") or "").strip())
        away = canonical(str(item.get("AwayTeam") or "").strip())
        if not home or not away:
            continue

        team_names.update([home, away])

        date_utc = str(item.get("DateUtc") or "").strip()
        # Convert "2026-08-16 18:30:00Z" -> ISO format.
        date_iso = date_utc.replace(" ", "T") if date_utc else None

        matches.append({
            "match_number": item.get("MatchNumber"),
            "round": item.get("RoundNumber"),
            "event_id": None,
            "date": date_iso,
            "home": home,
            "away": away,
            "competition": "Turkish Super Lig",
            "venue": item.get("Location"),
            "home_score": item.get("HomeTeamScore"),
            "away_score": item.get("AwayTeamScore"),
            "winner": item.get("Winner") or None,
        })

    matches.sort(key=lambda m: (m.get("round") or 999, m.get("date") or "", m.get("match_number") or 9999))

    print(f"Parsed {len(matches)} league matches.")
    print(f"Found {len(team_names)} clubs.")

    teams = []
    for name in sorted(team_names):
        print(f"Resolving TheSportsDB team ID: {name} ... ", end="", flush=True)
        try:
            team_id = resolve_team_id(name)
        except Exception as err:
            print(f"ERROR: {err}")
            team_id = None
        else:
            print(team_id or "NOT FOUND")
        teams.append({"id": team_id, "name": name})
        time.sleep(0.15)

    SEASON_FILE.write_text(
        json.dumps(matches, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    TEAMS_FILE.write_text(
        json.dumps(teams, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    print()
    print(f"Wrote {SEASON_FILE} ({len(matches)} matches)")
    print(f"Wrote {TEAMS_FILE} ({len(teams)} teams)")

    unresolved = [t["name"] for t in teams if not t["id"]]
    if unresolved:
        print("WARNING: unresolved team IDs:")
        for name in unresolved:
            print(f"  - {name}")
        print("The schedule is still valid; those IDs can be filled manually.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
