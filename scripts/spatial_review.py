"""Synthetic spatial integration, not a production boundary adapter or permission grant."""
from scripts.geo_validation import BoundaryIndex, validate_location
from scripts.source_ingestion import read_snapshot, dep, reference_dependencies

class SpatialReview:
    def __init__(self, path, revision):
        doc=read_snapshot(path,revision)
        if not isinstance(doc,dict) or set(doc)!={"provinces","districts"}:
            raise ValueError("boundary_snapshot_shape")
        if not all(isinstance(doc[k],list) for k in doc):
            raise ValueError("boundary_snapshot_shape")
        self.provinces=BoundaryIndex(doc["provinces"])
        self.districts=BoundaryIndex(doc["districts"])
        self.revision=revision
        # The fixture namespace cannot be confused with the actual Topografya source.
        self.source="demo_boundary"
        for sid,parent in zip(self.districts.ids,self.districts.parents):
            if not sid.startswith("demo-") or parent not in self.provinces.by_id:
                raise ValueError("fixture_boundary_identity")

    def boundary_dependencies(self):
        return [dep(self.source,self.revision,"geometry")]

    def check(self, record, lineage, reference, ref_rev):
        result=validate_location(self.provinces,self.districts,record["lat"],record["lon"],
                                 record["province_code"],record["district_id"])
        status=result["status"]
        if status not in ("spatial_match","district_missing"):
            raise ValueError(status)
        did=result["district"]["id"]
        ref=reference.districts.get(did)
        if ref is None or ref[0]!=record["province_code"]:
            raise ValueError("spatial_reference_unverified")
        if status=="district_missing":
            record["district_id"]=did
            record["district_name"]=ref[1]
            status="district_derived"
            for field in ("district_id","district_name"):
                lineage[field].extend(reference_dependencies(reference,ref_rev,("province_code","district_name","district_id")))
                for coord in ("lat","lon"):
                    for dependency in lineage[coord]:
                        if dependency not in lineage[field]:
                            lineage[field].append(dependency.copy())
        # Boundary is an additional dependency, not proof of venue identity.
        for field in ("province_code","district_id","district_name","lat","lon"):
            lineage[field].extend(self.boundary_dependencies())
        return status
