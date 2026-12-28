#!/usr/bin/env python3
"""
Rebuild /workspace/aviation-job-finder-demo/data/operators.json from the two split
master spreadsheets:
  - /workspace/canavjobs-data/air_operators_702_705.csv
  - /workspace/canavjobs-data/flight_schools_406.csv

Preserves CCAR-derived fields (recent90dSample, engineTypes, full fleet list)
from operators_app_ready.json while applying every curated column from both CSVs.
"""
import csv, json, re, os

DATA_DIR = "/workspace/canavjobs-data"
AIR_CSV = os.path.join(DATA_DIR, "air_operators_702_705.csv")
FTU_CSV = os.path.join(DATA_DIR, "flight_schools_406.csv")
BASE_JSON = os.path.join(DATA_DIR, "operators_app_ready.json")
OUT_JSON = "/workspace/aviation-job-finder-demo/data/operators.json"

def split_list(v):
    if not v:
        return []
    return [x.strip() for x in re.split(r"[|;,]", str(v)) if x.strip()]

def truthy(v):
    return str(v or "").strip().lower() in ("yes", "true", "1", "y")

def clean(v):
    s = str(v or "").strip()
    return s if s else None

def main():
    base_data = json.load(open(BASE_JSON, encoding="utf-8"))
    base_ops = base_data["operators"] if isinstance(base_data, dict) else base_data
    by_id = {o["id"]: dict(o) for o in base_ops}

    merged = []

    # 1. Air Operators (702 / 703 / 704 / 705)
    with open(AIR_CSV, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            op = by_id.get(r["id"], {"id": r["id"]})
            op["name"] = r["name"] or op.get("name", "")
            op["legalName"] = r.get("legal_name") or op.get("legalName", "")
            op["prov"] = r.get("province") or op.get("prov", "")
            op["city"] = r.get("city") or op.get("city", "")
            op["address"] = r.get("address") or op.get("address", "")
            op["primaryBase"] = r.get("primary_base") or op.get("primaryBase", "")
            if r.get("bases"):
                op["bases"] = split_list(r["bases"])
            op["subpart"] = r.get("subpart") or op.get("subpart", "703")
            if truthy(r.get("subpart_verified")):
                op["subpartSource"] = "TC CAS-SAC Verified"
            op["callsign"] = clean(r.get("callsign"))
            op["missionTypes"] = split_list(r.get("mission_types"))
            op["ftuPrograms"] = []
            seats = []
            if truthy(r.get("direct_ca")): seats.append("Direct CA")
            if truthy(r.get("direct_fo")): seats.append("FO")
            if truthy(r.get("ramp_to_flight")): seats.append("Ramp-to-Flight")
            if truthy(r.get("second_officer")): seats.append("Second Officer")
            op["entrySeats"] = seats
            op["status"] = clean(r.get("hiring_status")) or op.get("status") or "Unverified"
            op["careersUrl"] = clean(r.get("careers_url"))
            op["applyMethod"] = clean(r.get("application_method"))
            op["walkInFriendly"] = clean(r.get("walkin_friendly"))
            op["minHoursFo"] = clean(r.get("min_hours_fo"))
            op["minHoursCa"] = clean(r.get("min_hours_ca"))
            op["reqRatings"] = clean(r.get("required_ratings"))
            op["foPayCad"] = clean(r.get("fo_pay_cad"))
            op["caPayCad"] = clean(r.get("ca_pay_cad"))
            op["bondCad"] = clean(r.get("bond_cad"))
            op["bondMonths"] = clean(r.get("bond_months"))
            op["upgradeMonths"] = clean(r.get("upgrade_months"))
            op["rotation"] = clean(r.get("rotation"))
            op["housingPerDiem"] = clean(r.get("housing_per_diem"))
            op["lastVerified"] = clean(r.get("last_verified"))
            merged.append(op)

    # 2. Flight Schools (406 FTUs)
    with open(FTU_CSV, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            op = by_id.get(r["id"], {"id": r["id"]})
            op["name"] = r["name"] or op.get("name", "")
            op["legalName"] = r.get("legal_name") or op.get("legalName", "")
            op["prov"] = r.get("province") or op.get("prov", "")
            op["city"] = r.get("city") or op.get("city", "")
            op["address"] = r.get("address") or op.get("address", "")
            if r.get("airport_icao"):
                op["primaryBase"] = r["airport_icao"]
            op["subpart"] = "406"
            if truthy(r.get("subpart_verified")):
                op["subpartSource"] = "TC CAS-SAC Verified"
            op["ftuPrograms"] = split_list(r.get("ftu_programs"))
            op["missionTypes"] = []
            seats = []
            if truthy(r.get("hiring_instructors")): seats.append("Instructor Jobs")
            op["entrySeats"] = seats
            op["status"] = "HIRING" if truthy(r.get("hiring_instructors")) else (op.get("status") or "Unverified")
            op["hiringInstructors"] = clean(r.get("hires_own_grads")) or clean(r.get("hiring_instructors"))
            op["integratedProgram"] = clean(r.get("integrated_college"))
            op["inHouseDfte"] = clean(r.get("dfte_in_house"))
            op["simType"] = clean(r.get("simulators_ftd"))
            op["careersUrl"] = clean(r.get("admissions_url")) or clean(r.get("website_url"))
            op["ftuC172SoloCad"] = clean(r.get("c172_solo_cad"))
            op["ftuC172DualCad"] = clean(r.get("c172_dual_cad"))
            op["ftuMultiDualCad"] = clean(r.get("multi_dual_cad"))
            op["instructorRateCad"] = clean(r.get("instructor_rate_cad"))
            op["cplEstCad"] = clean(r.get("est_0_to_cpl_cad"))
            op["waitlist"] = clean(r.get("waitlist_booking"))
            op["lastVerified"] = clean(r.get("last_verified"))
            merged.append(op)

    out_obj = dict(base_data) if isinstance(base_data, dict) else {"operators": merged}
    out_obj["operators"] = merged
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(out_obj, f)

    print(f"Rebuilt {OUT_JSON}: {len(merged)} operators ({sum(1 for x in merged if x['subpart']!='406')} Air Ops + {sum(1 for x in merged if x['subpart']=='406')} FTUs)")

if __name__ == "__main__":
    main()
