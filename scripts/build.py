#!/usr/bin/env python3
"""Build the UAE compliance crosswalk from sources/ and mappings/ into data/.

Run from the repo root:  python3 scripts/build.py
Fails loudly if any control is unmapped or any ISO reference is unknown.
"""
import csv, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC, MAP, OUT = ROOT / "sources", ROOT / "mappings", ROOT / "data"
OUT.mkdir(exist_ok=True)

def rcsv(name):
    with open(MAP / name, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))

def refs(s):
    return [r.strip() for r in (s or "").split(";") if r.strip()]

errors = []

# ---------- ISO/IEC 27001:2022 catalogue ----------
iso = {r["ref"]: r for r in rcsv("iso27001-2022.csv")}
assert sum(1 for r in iso.values() if r["kind"] == "control") == 93, "Annex A must have 93 controls"

# ---------- UAE IA v2.1 (official Annex D mapping, with fixes) ----------
annex = {r["id"]: r for r in json.load(open(SRC / "uae_ia_annexD.json"))}
meta = {r["id"]: r for r in json.load(open(SRC / "uae_ia_controls.json"))}
fixes = {r["control"]: r for r in rcsv("uae-ia-2.1-fixes.csv")}

def parse_annex_iso(s):
    out = []
    s = s.replace("Clause 9 ", "Clause 9.1 ") if s.strip() == "Clause 9" else s
    if s.strip() == "Clause 9":
        return ["C.9.1"]
    for m in re.finditer(r"(Clause\s+)?(\d+(?:\.\d+){0,2})", s):
        num = m.group(2)
        out.append(("C." if m.group(1) else "A.") + num)
    return out

def clean_list(s):
    s = re.sub(r"-\s+(\d)", r"-\1", s or "")
    out = []
    for x in re.split(r",\s*", s):
        x = x.strip()
        if not x or x == "None":
            continue
        out += x.split() if re.fullmatch(r"[\d.]+(\s+[\d.]+)+", x) else [x]
    return out

uae = []
for cid, a in annex.items():
    m = meta.get(cid, {})
    title = a["name"] if len(a["name"]) >= len(m.get("title", "")) else m["title"]
    title = re.sub(r"\s*Table \d+.*$", "", title).replace("off- Premises", "off-Premises").replace("Re- Assessing", "Re-Assessing")
    official = parse_annex_iso(a["iso"]) if a["iso"] != "None" else []
    maps, notes = [], []
    fx = fixes.get(cid)
    if fx and fx["kind"] == "correction":
        maps = [{"ref": r, "source": "corrected"} for r in refs(fx["iso_refs"])]
        notes.append(fx["note"])
    else:
        maps = [{"ref": r, "source": "official"} for r in official]
        if fx and fx["kind"] == "supplement":
            maps += [{"ref": r, "source": "community"} for r in refs(fx["iso_refs"])]
            notes.append(fx["note"])
    if a["iso"].strip() == "Clause 9":
        notes.append("Annex D cites Clause 9 as a whole; mapped to 9.1")
    uae.append({
        "id": cid, "title": title,
        "applicability": (m.get("applicability") or "").capitalize(),
        "iso": maps, "annex_d_iso_raw": a["iso"],
        "nist_800_53_r5": clean_list(a["nist"]), "dubai_isr_v3": clean_list(a["isr"]),
        "notes": notes,
    })
if len(uae) != 134:
    errors.append(f"UAE IA: expected 134 controls, got {len(uae)}")

# ---------- ADHICS v2 ----------
appx = {r["id"]: r for r in json.load(open(SRC / "adhics_appendix.json"))}
TITLE_FIX = {
    "AM 1.1": "Asset Management Policy", "AM 5.2": "Records on Disposal",
    "CO 2.2": "Documented Operating Procedure",
    "AM 4.3": "Access Allocation for Medical Devices",
    "AM 4.4": "Security of Information within Medical Devices",
    "AM 4.5": "Communication Facility for Medical Devices",
    "AC 2.1": "User Registration and De-Registration",
    "DP 1.7": "Data Breach Management",
    "DP 2.1": "Requirement for Appointing Data Protection Officer",
    "TP 2.2": "Monitoring and Review of Third-Party Services",
    "PE 3.2": "Standard Operating Procedure for Equipment",
}
EXTRA = {
    "AC 4.1": {"title": "Review of User Access Rights", "criteria": "Basic", "iar_v1": ["T5.2.4"]},
    "CO 12.1": {"title": "Network Controls", "criteria": "Basic", "iar_v1": ["T4.5.1"]},
}
adh_map = {r["control"]: r for r in rcsv("adhics-v2.csv")}
DOMAINS = {"HR": "Human Resources Security", "AM": "Asset Management", "PE": "Physical and Environmental Security",
           "AC": "Access Control", "CO": "Communications and Operations", "DP": "Data Privacy and Protection",
           "CS": "Cloud Security", "TP": "Third Party Security", "SA": "Information Systems Acquisition, Development and Maintenance",
           "IM": "Information Security Incident Management", "SC": "Information Systems Continuity"}
adhics = []
for cid in adh_map:
    a = appx.get(cid) or EXTRA.get(cid)
    if not a:
        errors.append(f"ADHICS: {cid} missing from source"); continue
    mp = adh_map[cid]
    adhics.append({
        "id": cid, "title": TITLE_FIX.get(cid, a["title"]), "domain": DOMAINS[cid[:2]],
        "criteria": a["criteria"],
        "iso": [{"ref": r, "source": "community"} for r in refs(mp["iso_refs"])],
        "uae_iar_v1_refs": a.get("iar_v1", []),
        "notes": [mp["note"]] if mp["note"] else [],
    })
missing = set(appx) | set(EXTRA)
missing -= set(adh_map)
if missing: errors.append(f"ADHICS unmapped: {sorted(missing)}")
if len(adhics) != 131: errors.append(f"ADHICS: expected 131, got {len(adhics)}")

# ---------- DFSA and CBUAE ----------
def reg(name):
    out = []
    for r in rcsv(name):
        out.append({"id": r["control"], "title": r["title"], "summary": r["summary"],
                    "iso": [{"ref": x, "source": "community"} for x in refs(r["iso_refs"])],
                    "coverage": r["coverage"], "notes": [r["note"]] if r["note"] else []})
    return out
dfsa, cbuae = reg("dfsa-gen-5.5.csv"), reg("cbuae-c1-2026-art8.csv")

FW = [
    {"key": "uaeia", "name": "UAE IA", "full": "UAE Information Assurance Regulation", "version": "v2.1",
     "publisher": "UAE Cyber Security Council", "controls": uae,
     "mapping_basis": "Official: the standard's own Annex D maps each control to ISO 27001/27002:2022. Corrected and supplemented where noted."},
    {"key": "adhics", "name": "ADHICS", "full": "Abu Dhabi Healthcare Information and Cyber Security Standard", "version": "v2",
     "publisher": "Department of Health Abu Dhabi", "controls": adhics,
     "mapping_basis": "Community mapping by control intent. ADHICS's own Appendix 2 references UAE IA v1 numbering, kept as uae_iar_v1_refs."},
    {"key": "cbuae", "name": "CBUAE", "full": "CBUAE Operational Risk Management Regulation, Article 8 ICT and Cybersecurity Management", "version": "C 1/2026 (in force 14 Sep 2026)",
     "publisher": "Central Bank of the UAE", "controls": cbuae,
     "mapping_basis": "Community mapping of the cyber provisions of Article 8. Summaries are paraphrased; read the rulebook text."},
    {"key": "dfsa", "name": "DFSA", "full": "DFSA Rulebook GEN 5.5 Cyber Risk Management", "version": "VER62/01-24 (RMI361/2023)",
     "publisher": "Dubai Financial Services Authority", "controls": dfsa,
     "mapping_basis": "Community mapping of Rules 5.5.2 to 5.5.19. Summaries are paraphrased; read the rulebook text."},
]

# ---------- validate refs ----------
for fw in FW:
    for c in fw["controls"]:
        if not c["iso"]:
            errors.append(f"{fw['name']} {c['id']}: no ISO mapping")
        for m in c["iso"]:
            if m["ref"] not in iso:
                errors.append(f"{fw['name']} {c['id']}: unknown ISO ref {m['ref']}")
if errors:
    print("\n".join(errors)); sys.exit(1)

# ---------- outputs ----------
bundle = {
    "name": "UAE Compliance Crosswalk", "version": "0.1.0", "pivot": "ISO/IEC 27001:2022",
    "iso27001": [{"ref": k, **{x: v[x] for x in ("kind", "theme", "title")}} for k, v in iso.items()],
    "frameworks": FW,
}
json.dump(bundle, open(OUT / "crosswalk.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
for fw in FW:
    json.dump({k: v for k, v in fw.items()}, open(OUT / f"{fw['key']}.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)

with open(OUT / "crosswalk.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["framework", "version", "control_id", "control_title", "iso_ref", "iso_title", "mapping_source", "coverage", "notes"])
    for fw in FW:
        for c in fw["controls"]:
            for m in c["iso"]:
                w.writerow([fw["name"], fw["version"], c["id"], c["title"], m["ref"], iso[m["ref"]]["title"],
                            m["source"], c.get("coverage", ""), " | ".join(c["notes"])])

with open(OUT / "matrix.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["iso_ref", "iso_title"] + [fw["name"] for fw in FW])
    for ref, r in iso.items():
        cells = []
        for fw in FW:
            ids = [c["id"] for c in fw["controls"] if any(m["ref"] == ref for m in c["iso"])]
            cells.append("; ".join(ids))
        w.writerow([ref, r["title"]] + cells)

n = sum(len(fw["controls"]) for fw in FW)
links = sum(len(c["iso"]) for fw in FW for c in fw["controls"])
print(f"OK: {n} controls, {links} ISO links -> data/")
for fw in FW:
    src = {}
    for c in fw["controls"]:
        for m in c["iso"]: src[m["source"]] = src.get(m["source"], 0) + 1
    print(f"  {fw['name']:7} {len(fw['controls']):4} controls  {src}")

# ---------- page ----------
tpl = (ROOT / "site" / "template.html").read_text(encoding="utf-8")
blob = json.dumps(bundle, separators=(",", ":"), ensure_ascii=False).replace("</", "<\\/")
assert "/*__DATA__*/null" in tpl
(ROOT / "index.html").write_text(tpl.replace("/*__DATA__*/null", blob), encoding="utf-8")
print("  index.html written")
