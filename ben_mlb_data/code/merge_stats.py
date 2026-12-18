import csv
import re
import sys
import unicodedata
from pathlib import Path

import pyreadr
 
FOLDER = Path(__file__).resolve().parent
SCRAPED, FINAL = FOLDER / "scraped_3yr.csv", FOLDER / "my_contracts_3yr.csv"
PEOPLE = FOLDER / "Lahman" / "data" / "People.RData"  # from github.com/cdalzell/Lahman
# offseason: the season before it, which is where its stats come from
SEASONS = {"2024-25": 2024, "2025-26": 2025}
 
MIN_TOTAL_M = 0  # leave out contracts worth less than this many millions of dollars (0 keeps all)
 
COLUMNS = [
    "id", "offseason", "stats_season", "player", "nationality", "pos", "age", "team_prev", "new_team",
    "contract_years", "total_value_usd_m", "aav_usd_m",
    "war_prev", "war_type", "games_prev", "pa_or_ip_prev",
    "obp_prev", "ops_prev", "hr_prev", "so_prev", "era_prev", "sv_prev",
    "source_id", "source_url", "contract_note",
]
# our column: the Baseball-Reference column it comes from. hr and so mean home runs hit and strikeouts
# for batters, and home runs allowed and strikeouts for pitchers (war_type says which).
BATTER_STATS = {"obp_prev": "OBP", "ops_prev": "OPS", "hr_prev": "HR", "so_prev": "SO"}
PITCHER_STATS = {"era_prev": "ERA", "sv_prev": "SV", "hr_prev": "HR", "so_prev": "SO"}
RATE_STATS = ("OBP", "OPS", "ERA")  # cannot be added up across teams
 
# Baseball-Reference position codes: 1=P 2=C 3=1B 4=2B 5=3B 6=SS 7=LF 8=CF 9=RF D=DH H=PH R=PR
POSITIONS = {"1": "P", "2": "C", "3": "1B", "4": "2B", "5": "3B", "6": "SS",
             "7": "LF", "8": "CF", "9": "RF", "D": "DH", "H": "PH", "R": "PR"}
 
 
 
# ---------- helpers ----------
 
def clean(name):
    """'Gary Sánchez*' and 'Gary Sanchez' count as the same player."""
    name = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode()
    return " ".join(re.sub(r"[^a-z ]", "", name.lower()).split())
 
 
def num(text):
    try:
        return float(str(text).replace(",", ""))
    except ValueError:
        return None
 
 
def read_csv(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))
 
 
def write_csv(path, fields, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields, restval="", extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)
 
 
def read_export(path, kind):
    """{clean name: [rows]} for one Baseball-Reference export (kind is 'batting' or 'pitching')."""
    with open(path, newline="", encoding="utf-8-sig") as f:
        lines = list(csv.reader(f))
    start = next((i for i, line in enumerate(lines) if "Name" in line or "Player" in line), None)
    if start is None:
        sys.exit(f"{path.name}: no header row with 'Name' or 'Player'. Re-export the Baseball-Reference table.")
    header = ["Name" if c == "Player" else c for c in lines[start]]
    table = {}
    for line in lines[start + 1:]:
        row = dict(zip(header, line))
        if row.get("Name") and row["Name"] != "Name":
            row["kind"] = kind
            table.setdefault(clean(row["Name"]), []).append(row)
    return table
 
 
def team_of(row):
    return row.get("Team") or row.get("Tm") or ""
 
 
def position_of(row):
    if row["kind"] == "batting":  # the first position code Baseball-Reference lists
        letters = re.sub(r"[^0-9DHR]", "", row.get("Pos", ""))
        return POSITIONS.get(letters[:1], "")
    games, starts = num(row.get("G")), num(row.get("GS"))
    if games and starts is not None:
        return "SP" if starts * 2 >= games else "RP"
    return "P"
 
 
def to_thirds(ip):  # innings like 104.2 mean 104 and two thirds
    whole, _, part = str(ip).partition(".")
    return int(whole or 0) * 3 + int(part or 0)
 
 
def stats_for(key, batting, pitching):
    """Return (stats dict, note). The dict is None when the player cannot be matched."""
    bat, pit = batting.get(key, []), pitching.get(key, [])
    if pit:  # pitchers also appear in the batting export with 0 plate appearances; ignore those
        bat = [r for r in bat if num(r.get("PA"))]
    rows = bat + pit
    if not rows:
        return None, "no MLB row in either export"
    if bat and pit:
        return None, "found in both exports (check by hand)"
    kind = rows[0]["kind"]
    wanted = BATTER_STATS if kind == "batting" else PITCHER_STATS
    combined = [r for r in rows if re.fullmatch(r"\dTM|TOT", team_of(r))]
    if len(rows) == 1 or len(combined) == 1:
        x = rows[0] if len(rows) == 1 else combined[0]
        war, games, volume, team, note = x["WAR"], x.get("G", ""), x.get("PA" if kind == "batting" else "IP", ""), team_of(x), ""
        extra = {col: x.get(src, "") for col, src in wanted.items()}
    elif not combined:  # several team rows and no combined row: add them up
        x = rows[0]
        team = "/".join(team_of(r) for r in rows)
        war = round(sum(num(r["WAR"]) or 0 for r in rows), 1)
        games = int(sum(num(r.get("G")) or 0 for r in rows))
        if kind == "batting":
            volume = int(sum(num(r.get("PA")) or 0 for r in rows))
        else:
            thirds = sum(to_thirds(r.get("IP", "0")) for r in rows)
            volume = f"{thirds // 3}.{thirds % 3}"
        extra = {col: "" if src in RATE_STATS else int(sum(num(r.get(src)) or 0 for r in rows))
                 for col, src in wanted.items()}
        note = f"stats added up across team rows ({team}); rate stats left blank"
    else:
        return None, "several combined rows (check by hand)"
    return {"pos": position_of(x), "age": x.get("Age", ""), "team": team, "war": war, "kind": kind,
            "games": games, "volume": volume, "extra": extra,
            "code": x.get("Pos", "") if kind == "batting" else ""}, note
 
 
def read_people():
    people = list(pyreadr.read_r(str(PEOPLE)).values())[0]
    people["key"] = (people.nameFirst.fillna("") + " " + people.nameLast.fillna("")).map(clean)
    return people


def birth_country(people, name, season):
    """Birth country when exactly one recent player has this name; otherwise blank, to check by hand."""
    recent = people.finalGame.isna() | (people.finalGame.astype(str).str[:4] >= str(season))
    found = people[(people.key == clean(name)) & recent]
    return found.birthCountry.iloc[0] if len(found) == 1 else ""


def build():
    for path in (SCRAPED, PEOPLE):
        if not path.exists():
            sys.exit(f"{path} was not found")
    people, exports = read_people(), {}
    for season in SEASONS.values():
        paths = FOLDER / f"batting_{season}.csv", FOLDER / f"pitching_{season}.csv"
        if all(p.exists() for p in paths):
            exports[season] = read_export(paths[0], "batting"), read_export(paths[1], "pitching")
        else:
            print(f"{season}: exports not saved yet, stats left blank")
 
    rows, seen, left_out, duplicates, below_minimum, trades = [], set(), [], [], 0, 0
    for s in read_csv(SCRAPED):
        if s["flag"] == "trade_not_a_signing":
            trades += 1
            continue
        if not (s["flag"] == "ok" or s["flag"].lower().startswith("fixed")):
            left_out.append(f"unresolved flag ({s['flag']}): {s['player'] or s['check_text_start'][:60]}")
            continue
        if "extension" in s["note"] or "minor-league" in s["note"]:
            left_out.append(f"extension or minor-league deal: {s['player']} ({s['offseason']})")
            continue
        if (s["offseason"], clean(s["player"])) in seen:
            duplicates.append(f"{s['player']} ({s['source_id']})")
            continue
        seen.add((s["offseason"], clean(s["player"])))
        years, total, note = num(s["years"]), num(s["total_value_usd_m"]), s["note"]
        if total is not None and total < MIN_TOTAL_M:
            below_minimum += 1
            continue
        if years is None or total is None:
            note = (note + "; " if note else "") + "years and/or value missing; major-league status unconfirmed"
        rows.append({
            "offseason": s["offseason"], "stats_season": SEASONS[s["offseason"]], "source_url": s["source_url"],
            "player": s["player"], "new_team": s["team"], "contract_years": int(years) if years is not None else "",
            "total_value_usd_m": total if total is not None else "",
            "aav_usd_m": round(total / years, 2) if years and total is not None else "",
            "contract_note": note, "source_id": s["source_id"],
        })
    rows.sort(key=lambda r: -(r["total_value_usd_m"] if r["total_value_usd_m"] != "" else -1))
 
    not_filled = []
    for number, r in enumerate(rows, 1):
        r["id"] = f"FA{number:03d}"
        season = r["stats_season"]
        r["nationality"] = birth_country(people, r["player"], season)
        if season in exports:
            stats, note = stats_for(clean(r["player"]), *exports[season])
        else:
            stats, note = None, "exports not saved"
        if stats is None:
            r["contract_note"] = (r["contract_note"] + "; " if r["contract_note"] else "") + f"{season} stats not filled: " + note
            not_filled.append(f"{r['id']} {r['player']}: {note}")
            continue
        extra = [note] if note else []
        if stats["code"]:
            extra.append(f"BR position code {stats['code']}")
        if extra:
            r["contract_note"] = (r["contract_note"] + "; " if r["contract_note"] else "") + "; ".join(extra)
        r.update({"pos": stats["pos"], "age": stats["age"], "team_prev": stats["team"], "war_prev": stats["war"],
                  "war_type": stats["kind"], "games_prev": stats["games"], "pa_or_ip_prev": stats["volume"],
                  "war_source": f"Baseball-Reference {season} value " + stats["kind"], **stats["extra"]})
 
    write_csv(FINAL, COLUMNS, rows)
    print(f"wrote {len(rows)} rows to {FINAL.name}  |  stats filled for {len(rows) - len(not_filled)}")
    if not_filled:
        print("no stats (no MLB season that year, or exports not saved):")
        for line in not_filled:
            print("  ", line)
    blank = [r["player"] for r in rows if not r["nationality"]]
    if blank:
        print("nationality to fill in by hand:", ", ".join(blank))
    if below_minimum:
        print(f"left out because total value is under ${MIN_TOTAL_M}M: {below_minimum}")
    if trades:
        print(f"left out because the slide is a trade, not a signing: {trades}")
    if duplicates:
        print(f"listed in more than one source, kept once (first source wins): {len(duplicates)}")
    if left_out:
        print(f"left out {len(left_out)}:")
        for line in left_out:
            print("  ", line)
 
 
if __name__ == "__main__":
    build()
