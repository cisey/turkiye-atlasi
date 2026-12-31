"""Inventory only successfully completed Local Radar result directories; no raw contents read."""
import argparse,json
from collections import Counter
from pathlib import Path
from stage_converter import completion_paths,norm,private_output
def inventory(events,root,allowed):
    root=root.resolve();latest={}
    for path,(p,d) in events.items():
        key=(norm(p),norm(d));latest[key]=(path,p,d)
    files=[];review=[]
    for key,(raw,p,d) in sorted(latest.items()):
        if key not in allowed:
            review.append({"province":p,"district":d,"reason":"outside_food_atlas_scope"});continue
        path=Path(raw).resolve()
        if not path.is_relative_to(root):
            review.append({"province":p,"district":d,"reason":"source_outside_output_root"});continue
        if "kismi" in norm(path.name) or not path.is_dir():
            review.append({"province":p,"district":d,"reason":"partial_or_missing_directory"});continue
        matches=[f.resolve() for f in path.glob("*_places.json") if f.is_file()]
        if len(matches)!=1 or not matches[0].is_relative_to(root):
            review.append({"province":p,"district":d,"reason":"missing_or_ambiguous_json"});continue
        if "kismi" in norm(matches[0].name):
            review.append({"province":p,"district":d,"reason":"partial_filename"});continue
        files.append({"province":p,"district":d,"file":str(matches[0]),"bytes":matches[0].stat().st_size})
    present={(norm(x["province"]),norm(x["district"])) for x in files}
    missing=sorted(allowed-present)
    return {"format":"konaklama-completed-private-inventory-v1","publication_approved":False,
      "completed_directory_events":len(events),"unique_logged_districts":len(latest),"allowed_food_districts":len(allowed),
      "ready_file_count":len(files),"review_counts":dict(Counter(x["reason"] for x in review)),"missing_food_district_count":len(missing),
      "files":files,"review":review,"missing_food_district_keys":missing}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--completion-log",required=True,type=Path);p.add_argument("--output-root",required=True,type=Path)
    p.add_argument("--food-districts",required=True,type=Path);p.add_argument("--output",required=True,type=Path)
    a=p.parse_args()
    a.output=private_output(a.output)
    if a.output.exists():raise SystemExit("Inventory already exists; choose new file.")
    d=json.loads(a.food_districts.read_text(encoding="utf-8-sig"));allowed={(norm(x["il"]),norm(x["ilce"])) for x in d["rehberler"] if x.get("il") and x.get("ilce")}
    events=completion_paths(a.completion_log.read_text(encoding="utf-8").splitlines())
    r=inventory(events,a.output_root,allowed);a.output.write_text(json.dumps(r,ensure_ascii=False,indent=2)+"\n",encoding="utf-8");print(json.dumps({k:v for k,v in r.items() if k not in {"files","review","missing_food_district_keys"}},ensure_ascii=True))
if __name__=="__main__":main()
