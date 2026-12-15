"""Compare pinned atlas sources to public main branches; propose a reviewed update.
No automatic writes, no source data copied. Use --apply only after reviewing candidates."""
import argparse
import json
import re
from pathlib import Path
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "docs/contracts/existing-sources-v1.json"
APP = ROOT / "yerel-atlas.html"
REPOS = {"gezi": "gezi-atlasi", "lezzet": "lezzet-atlasi", "station": "yakit-sarj-atlasi"}
SHA = re.compile(r"[a-f0-9]{40}")

def read_json(url):
    with urlopen(Request(url, headers={"User-Agent": "Turkiye-Atlasi-source-review"}), timeout=40) as r:
        return json.loads(r.read(25_000_001))

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--apply", nargs=3, metavar=("GEZI_SHA", "LEZZET_SHA", "STATION_SHA"))
    args = p.parse_args()
    doc = json.loads(MANIFEST.read_text(encoding="utf-8"))
    html = APP.read_text(encoding="utf-8")
    pattern = r"(const \\$=id=>document\\.getElementById\\(id\\), config=)(.*?)(, types=)"
    match = re.search(pattern, html)
    if not match:
        raise SystemExit("Embedded config not found")
    embedded = json.loads(match.group(2))
    pins = doc["source_revisions"]
    if embedded["source_revisions"] != pins:
        raise SystemExit("Manifest and application pins differ")
    heads = {k: read_json(f"https://api.github.com/repos/cisey/{repo}/branches/main")["commit"]["sha"] for k, repo in REPOS.items()}
    if not all(SHA.fullmatch(v) for v in heads.values()):
        raise SystemExit("Unexpected revision")
    for k in REPOS:
        print(k, pins[k], "->", heads[k], "UNCHANGED" if pins[k] == heads[k] else "REVIEW REQUIRED")
    if not args.apply:
        print("No files changed. Review changed source schemas, counts and identity before --apply.")
        return
    target = dict(zip(REPOS, args.apply))
    if target != heads:
        raise SystemExit("Reviewed SHAs do not match current heads; inspect again.")
    if target == pins:
        print("Already current.")
        return
    # Validate basic published document shapes; this is not a full source audit.
    for k, repo in REPOS.items():
        if target[k] == pins[k]:
            continue
        base = f"https://raw.githubusercontent.com/cisey/{repo}/{target[k]}/"
        paths = (["data/yerler.json", "data/yerler_diger.json"] if k == "gezi" else
                 ["istasyonlar_yakit.json", "istasyonlar_sarj.json"] if k == "station" else
                 [x["file"] for x in doc["provinces"]] + ["data/ilce_listesi.json"])
        for path in paths:
            data = read_json(base + path)
            ok = (isinstance(data, list) if k != "lezzet" else
                  isinstance(data, dict) and (isinstance(data.get("rehberler"), list) if path.endswith("ilce_listesi.json") else data.get("schema_version") == 2 and isinstance(data.get("I"), list)))
            if not ok:
                raise SystemExit(f"Unexpected document shape: {k}/{path}")
    doc["source_revisions"] = embedded["source_revisions"] = target
    # Counts describe the reviewed historical snapshot, not new source totals.
    doc["notes"] += " Kaynak pinleri güncellendi; source_counts önceki denetim envanteridir."
    embedded["notes"] = doc["notes"]
    APP.write_text(html[:match.start(2)] + json.dumps(embedded, ensure_ascii=False, separators=(",", ":")) + html[match.end(2):], encoding="utf-8")
    MANIFEST.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("Updated two local files. Review git diff; commit/push manually.")

if __name__ == "__main__":
    main()
