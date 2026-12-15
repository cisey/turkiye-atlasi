"""Revision-bound adapter prototype. Local review only; no publication writer."""
import hashlib
import json
import math
import re
import unicodedata
from collections import Counter
from datetime import datetime
from pathlib import Path
from scripts.district_index import DistrictIndex
from scripts.publication_policy import assess, unique, REVISION, validate_policy

MAX_BYTES=16*1024*1024
SOURCES={"gezi_main":"gezi_atlasi","gezi_other":"gezi_atlasi","lezzet":"lezzet_atlasi",
         "fuel":"yakit_sarj_atlasi","charge":"yakit_sarj_atlasi"}
KINDS={"gezi_main":"gezi","gezi_other":"gezi","lezzet":"lezzet","fuel":"akaryakit","charge":"sarj"}

def revision(raw):
    return "sha256:"+hashlib.sha256(raw).hexdigest()

ADAPTER_REV=revision(Path(__file__).read_bytes())

def optional_text(value):
    return None if value is None or value=="" else clean(value)

def power(value):
    if value is None:
        return None
    if type(value) not in (int,float) or not 0<=value<=100000 or not math.isfinite(value):
        raise ValueError("invalid_charge_kw")
    return value if value>0 else None

def charging_type(value):
    if value is None or value=="":
        return None
    v=clean(value).upper()
    if v not in ("AC","DC","AC/DC","DC/AC"):
        raise ValueError("unknown_charge_type")
    return "AC/DC" if "/" in v else v

STATION_FEATURES = {"fuel": frozenset(("market","yikama","lpg","sarj")),
                    "charge": frozenset(("sarj","dc","ac"))}

def station_features(dataset, row):
    # Missing is unknown; an empty list only means no listed features.
    if "f" not in row:
        return None
    value = row["f"]
    if (not isinstance(value, list) or
            any(not isinstance(v, str) or v not in STATION_FEATURES[dataset] for v in value) or
            len(set(value)) != len(value)):
        raise ValueError("invalid_station_features")
    return list(value)

def declared_update(value):
    if value is None or value=="":
        return None
    if not isinstance(value,str) or not re.fullmatch(r"[0-9]{2}\.[0-9]{2}\.[0-9]{4}",value):
        raise ValueError("invalid_source_update")
    try:
        return datetime.strptime(value,"%d.%m.%Y").date().isoformat()
    except ValueError as exc:
        raise ValueError("invalid_source_update") from exc

def reject_constant(value):
    raise ValueError("nonfinite_json")

def read_snapshot(path, expected):
    """Compare bytes with an externally supplied digest; not authentication."""
    if not isinstance(expected,str) or not REVISION.fullmatch(expected):
        raise ValueError("expected_revision")
    with Path(path).open("rb") as stream:
        raw=stream.read(MAX_BYTES+1)
    if not 0<len(raw)<=MAX_BYTES:
        raise ValueError("snapshot_size")
    if revision(raw)!=expected:
        raise ValueError("snapshot_revision_mismatch")
    try:
        doc=json.loads(raw.decode("utf-8"),object_pairs_hook=unique,parse_constant=reject_constant)
    except (UnicodeError,RecursionError) as exc:
        raise ValueError("snapshot_json") from exc
    return doc

def clean(v):
    if not isinstance(v,str) or not v.strip() or len(v)>512 or any(unicodedata.category(c).startswith("C") for c in v):
        raise ValueError("invalid_text")
    return v.strip()

def identifier(v):
    v=clean(v)
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._:-]{0,127}",v):
        raise ValueError("source_identity")
    return v

def coordinates(lat,lon):
    for v,low,high in ((lat,35,43),(lon,25,46)):
        if type(v) not in (int,float) or not low<=v<=high or not math.isfinite(v):
            raise ValueError("invalid_coordinate")
    return lat,lon

def dep(source,rev,field):
    return {"source":source,"revision":rev,"field":field}

def reference_dependencies(reference, rev, fields):
    # Plain DistrictIndex is the existing demo fixture. A source adapter can
    # declare its actual raw reference fields, but never grant publication.
    if hasattr(reference,"dependencies"):
        return reference.dependencies(rev,fields)
    return [dep("demo_reference",rev,"raw."+field) for field in fields]

def prepare_reference(path,rev):
    rows=read_snapshot(path,rev)
    if not isinstance(rows,list) or not rows:
        raise ValueError("reference_shape")
    return DistrictIndex(rows)

def rows_for(dataset,doc):
    if dataset not in SOURCES:
        raise ValueError("dataset")
    if dataset=="lezzet":
        if not isinstance(doc,dict) or type(doc.get("schema_version")) is not int or doc["schema_version"]!=2 or not isinstance(doc.get("I"),list):
            raise ValueError("lezzet_schema")
        extra=doc.get("ek",[])
        if not isinstance(extra,list):
            raise ValueError("lezzet_extra_schema")
        return clean(doc.get("il")),doc["I"]+extra
    if not isinstance(doc,list):
        raise ValueError("root_rows")
    return None,doc

def candidate_identity(dataset,row,index,source_rev,station_bindings):
    """Extract identity before other validation, including from rejected rows."""
    if not isinstance(row,dict):
        return None
    try:
        if dataset.startswith("gezi_"):
            sid=identifier(row.get("id"))
        elif dataset=="lezzet":
            sid=identifier(row.get("id"))
            if not re.fullmatch(r"0[xX][0-9a-fA-F]{1,16}:0[xX][0-9a-fA-F]{1,16}",sid):
                return None
            sid=":".join(hex(int(v,16)) for v in sid.split(":"))
        else:
            binding=station_bindings.get((dataset,source_rev,index))
            if binding is None:
                return None
            sid=binding["station_id"]
        return SOURCES[dataset]+":"+sid
    except ValueError:
        return None

def convert(dataset,row,root_province,index,source_rev,reference,ref_rev,station_bindings,bindings_rev,*,root_update=None,root_collection="I"):
    if not isinstance(row,dict):
        raise ValueError("row_shape")
    source=SOURCES[dataset]
    kind=KINDS[dataset]
    if dataset.startswith("gezi_"):
        if row.get("gizli")!="" or row.get("onem")!="":
            raise ValueError("hidden_or_unknown_priority")
        sid=identifier(row.get("id"))
        name,province=clean(row.get("name")),clean(row.get("city"))
        district=row.get("district")
        lat,lon=coordinates(row.get("lat"),row.get("lon"))
        category=clean(row.get("tur"))
    elif dataset=="lezzet":
        sid=identifier(row.get("id"))
        if not re.fullmatch(r"0[xX][0-9a-fA-F]{1,16}:0[xX][0-9a-fA-F]{1,16}",sid):
            raise ValueError("lezzet_identity")
        sid=":".join(hex(int(v,16)) for v in sid.split(":"))
        name,province=clean(row.get("n")),root_province
        district=row.get("c")
        lat,lon=coordinates(row.get("e"),row.get("b"))
        raw_category=row.get("t")
        category=None if isinstance(raw_category,str) and raw_category=="" else clean(raw_category)
    else:
        if row.get("tur")!=("yakit" if dataset=="fuel" else "sarj"):
            raise ValueError("station_source_type")
        name,province=clean(row.get("n")),clean(row.get("il"))
        district=row.get("ic")
        lat,lon=coordinates(row.get("e"),row.get("b"))
        category=kind
        # Explicit, revision-bound fixture crosswalk; never infer identity from position.
        binding=station_bindings.get((dataset,source_rev,index))
        if binding is None:
            raise ValueError("station_identity_unresolved")
        if binding["kind"]!=kind:
            raise ValueError("station_kind_conflict")
        sid=binding["station_id"]
    if not name.startswith("Sentetik "):
        raise ValueError("fixture_name_required")
    if dataset in ("fuel","charge") and not sid.startswith("demo-station-"):
        raise ValueError("fixture_station_identity")
    location=reference.resolve(province,district,source=source)
    if location["status"] not in ("exact","alias","missing_district"):
        raise ValueError(location["status"])
    record={"id":source+":"+sid,"source":source,"source_id":sid,"name":name,
            "province_code":location["province_code"],"district_id":location["district_id"],
            "district_name":location["district_name"],"lat":lat,"lon":lon,"type":kind,"category":category}
    if dataset in ("fuel","charge"):
        record["brand"]=clean(row.get("m"))
    # Flat optional fields allow separate permission decisions, without granting a whole attributes object.
    raw_fields = ({"source_id":"id","name":"name","province_code":"city","district_name":"district","lat":"lat","lon":"lon","category":"tur"} if dataset.startswith("gezi_") else
                  {"source_id":"id","name":"n","province_code":"$root.il","district_name":"c","lat":"e","lon":"b","category":"t"} if dataset=="lezzet" else
                  {"source_id":"$binding.station_id","name":"n","province_code":"il","district_name":"ic","lat":"e","lon":"b","category":"tur","brand":"m"})
    if dataset in ("fuel","charge") and "f" in row:
        record["station_features"]=station_features(dataset,row)
        raw_fields["station_features"]="f"
    if dataset.startswith("gezi_"):
        museum=optional_text(row.get("muzekart"))
        record["muzekart"]=True if museum=="evet" else None
        record["donem"]=optional_text(row.get("donem"))
        record["donem_kaynagi"]=optional_text(row.get("donem_kaynagi"))
        raw_fields.update(muzekart="muzekart",donem="donem",donem_kaynagi="donem_kaynagi")
    elif dataset=="charge":
        record["charge_kw"]=power(row.get("kw"))
        record["charge_type"]=charging_type(row.get("tip"))
        raw_fields.update(charge_kw="kw",charge_type="tip")
    elif dataset=="lezzet":
        record["updated_at"]=declared_update(root_update)
        raw_fields["updated_at"]="$root.guncelleme"
    # No inferred git commit: the caller supplied a file digest, not verified git metadata.
    adapter=dep("atlas_derived",ADAPTER_REV,"rule.adapter")
    def raw(key):
        return dep(source,source_rev,"raw."+key.replace("$root.","root."))
    lineage={k:[raw(v)] for k,v in raw_fields.items() if not v.startswith("$binding.")}
    if dataset in ("fuel","charge"):
        lineage["source_id"]=[dep("demo_binding",bindings_rev,"raw."+k)
                              for k in ("station_id","dataset","revision","row_index")]
        lineage["source_id"].append(raw("snapshot"))
    lineage["id"]=lineage["source_id"].copy()+[adapter]
    lineage["source"]=[raw("snapshot"),adapter]
    lineage["type"]=[raw("tur") if dataset in ("fuel","charge") else raw("snapshot"),adapter]
    # Fixture reference, explicitly not the TGA raw document.
    p_input=lineage["province_code"].copy()
    lineage["province_code"]+=reference_dependencies(reference,ref_rev,("province_name","province_code"))+[adapter]
    district_input=lineage["district_name"].copy()
    for k in ("district_id","district_name"):
        lineage[k]=p_input+district_input
        if location["district_id"] is not None:
            lineage[k]+=reference_dependencies(reference,ref_rev,("province_code","district_name","district_id"))
        lineage[k].append(adapter)
    # Include the actual record selection fields in every lineage; not invented normalized source columns.
    selection=[raw(k) for k in ("gizli","onem")] if dataset.startswith("gezi_") else ([raw("root.schema_version"),raw("root."+root_collection)] if dataset=="lezzet" else [raw("tur")])
    for k in record:
        for dependency in selection:
            if dependency not in lineage[k]:
                lineage[k].append(dependency)
    if set(record)!=set(lineage):
        raise ValueError("lineage_coverage")
    return record,lineage,location["status"],raw_fields

def load_bindings(path,rev):
    doc=read_snapshot(path,rev)
    if not isinstance(doc,list):
        raise ValueError("binding_shape")
    result={}
    for row in doc:
        if not isinstance(row,dict) or set(row)!={"dataset","revision","row_index","kind","station_id"}:
            raise ValueError("binding_shape")
        dataset,source_rev,index=row["dataset"],row["revision"],row["row_index"]
        if dataset not in ("fuel","charge") or not isinstance(source_rev,str) or not REVISION.fullmatch(source_rev) or type(index) is not int or index<0 or row["kind"]!=KINDS[dataset]:
            raise ValueError("binding_shape")
        if not isinstance(row["station_id"],str) or not re.fullmatch(r"demo-station-[a-f0-9]{32}",row["station_id"]):
            raise ValueError("fixture_station_identity")
        key=(dataset,source_rev,index)
        if key in result:
            raise ValueError("binding_duplicate")
        result[key]=row
    return result

def review_snapshot(dataset,path,expected_revision,reference,ref_rev,bindings,bindings_rev,policy,*,as_of,spatial=None):
    """Return in-memory review candidates, never publishable records."""
    validate_policy(policy)
    doc=read_snapshot(path,expected_revision)
    root,rows=rows_for(dataset,doc)
    root_update=doc.get("guncelleme") if dataset=="lezzet" else None
    candidates,rejected=[],[]
    identity_keys=[]
    collections={"I":len(doc["I"]),"ek":len(doc.get("ek",[]))} if dataset=="lezzet" else {"rows":len(rows)}
    unmapped=Counter()
    for i,row in enumerate(rows):
        identity_keys.append(candidate_identity(dataset,row,i,expected_revision,bindings))
        collection="ek" if dataset=="lezzet" and i>=collections["I"] else "I"
        origin={"dataset":dataset,"revision":expected_revision,"row_index":i}
        if collection=="ek":
            origin.update(collection="ek",collection_index=i-collections["I"])
        try:
            record,lineage,location_status,raw_fields=convert(dataset,row,root,i,expected_revision,reference,ref_rev,bindings,bindings_rev,root_update=root_update,root_collection=collection)
        except ValueError as exc:
            # Controlled errors contain no row values.
            rejected.append({"row_index":i,"reason":str(exc)})
            continue
        # A missing spatial checker is explicit, never a successful location check.
        spatial_status="not_checked"
        if spatial is not None:
            try:
                spatial_status=spatial.check(record,lineage,reference,ref_rev)
            except ValueError as exc:
                rejected.append({"row_index":i,"reason":str(exc)})
                continue
        # Count omitted raw field names only, never their values or source IDs.
        unmapped.update(set(row)-set(raw_fields.values()))
        result=assess(policy,lineage,as_of=as_of)
        candidates.append({"record":record,"lineage":lineage,
            "row_origin":origin,
            "raw_field_map":raw_fields,"district_status":location_status,"spatial_status":spatial_status,"permission":result,"publication_approved":False})
    return {"dataset":dataset,"revision":expected_revision,"total":len(rows),"review_candidates":candidates,
            "rejected":rejected,"identity_keys":identity_keys,"source_collection_counts":collections,
            "candidate_unmapped_field_counts":dict(sorted(unmapped.items())),"publication_approved":False}

def summarize(result):
    return {"dataset":result["dataset"],"total":result["total"],
            "review_candidates":len(result["review_candidates"]),
            "rejected":len(result["rejected"]),
            "rejection_counts":dict(Counter(r["reason"] for r in result["rejected"])),
            "permission_denied_candidates":sum(not r["permission"]["declared_permissions_pass"] for r in result["review_candidates"]),
            "publication_approved":False}
