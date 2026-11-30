#!/usr/bin/env python3
"""Set up a Tax-<year> document folder and crosscheck it against the Document Checklist.

Three commands:

  plan   Print the folder layout for this household as JSON: which subfolders to make
         and which needed documents go in each. Claude uses this to create folders in
         Google Drive or OneDrive through a connector.

  setup  Create the folders on this computer:
             <parent>/Tax-<year>/01 Personal & Prior Year, 02 Income, ...
         The Tax-<year> root gets "00 READ ME FIRST - How to use this folder.txt", and
         with --workbook, a copy of the organizer named "00 START HERE - Tax Organizer
         <year> (<household>).xlsx", so both sort above the subfolders. Each subfolder
         gets a short "What goes here.txt". Existing folders and files are left alone.

  check  Compare the files in the Tax-<year> folder with the needed documents and
         report each one as Received or Missing. Also flags files in the wrong
         subfolder, likely duplicates, files dated a different year, and files it could
         not recognise. Works on a local folder (--folder) or on a file listing that
         Claude got from a cloud connector (--listing, a JSON list of relative paths).

Privacy: by default this script reads file and folder NAMES (and sizes, for spotting
duplicates) only. It never opens a document unless you pass --peek, which the person
must agree to first. --peek reads the first page of unrecognised local PDFs and text
files with pypdf (if it is already installed; nothing is installed) to spot the form
number, and reports only which checklist document it looks like. It never prints,
stores, or returns any text from inside a document. The script makes no network calls.

Examples:
  python3 crosscheck_folder.py plan  --year 2026 --profile profile.json
  python3 crosscheck_folder.py setup --year 2026 --profile profile.json --parent ~/Documents
  python3 crosscheck_folder.py check --year 2026 --profile profile.json \\
      --folder ~/Documents/Tax-2026 \\
      --workbook ~/Documents/Tax-2026/"00 START HERE - Tax Organizer 2026.xlsx"
  python3 crosscheck_folder.py check --year 2026 --profile profile.json --listing listing.json
"""
import argparse
import json
import re
import shutil
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sections  # noqa: E402

CONFIG_DIR = Path(__file__).resolve().parent.parent / "config"
# Federal checklist plus, once load_state() runs, the state module's documents.
DOCUMENTS = list(sections.DOCUMENTS)

IGNORE_NAMES = {".ds_store", "desktop.ini", "thumbs.db", "icon\r", "what goes here.txt"}
COPY_MARKERS = re.compile(r"(\s*\(\d+\)|\s*-\s*copy(\s*\d+)?|\s+copy(\s*\d+)?|_copy\d*)$", re.I)
YEAR_RE = re.compile(r"(?<!\d)(20\d{2})(?!\d)")


def compact(text):
    return re.sub(r"[^a-z0-9&]", "", text.lower())


# --------------------------------------------------------------------------------------
# Which documents are needed, and where they go
# --------------------------------------------------------------------------------------
def needed_documents(profile, all_docs=False):
    answers = profile.get("answers", {})
    out = []
    for d in DOCUMENTS:
        if all_docs or d["needs"] == "always":
            out.append(d)
            continue
        vals = [answers.get(q) for q in d["needs"]]
        # Unanswered counts as possibly needed, like "Not sure".
        if any(v in (None, "Yes", "Not sure") for v in vals):
            out.append(d)
    return out


def folder_map():
    return {f["id"]: f for f in sections.FOLDERS}


def plan(year, profile, all_docs=False):
    docs = needed_documents(profile, all_docs)
    used = {d["folder"] for d in docs} | {"unsorted"}
    folders = []
    for f in sections.FOLDERS:
        if f["id"] not in used:
            continue
        folders.append({
            "id": f["id"],
            "name": f["name"],
            "holds": f["holds"],
            "documents": [d["doc"] for d in docs if d["folder"] == f["id"]],
        })
    return {
        "root": f"Tax-{year}",
        "start_files": {
            "workbook": workbook_name(year, profile),
            "guide": sections.START_FILES["guide"],
            "guide_text": guide_text(year, profile, folders),
        },
        "folders": folders,
    }


def workbook_name(year, profile):
    who = re.sub(r'[\\/:*?"<>|]+', "", profile.get("household_name") or "").strip()
    return sections.START_FILES["workbook"].format(year=year, household=f" ({who})" if who else "")


def guide_text(year, profile, folders):
    who = profile.get("household_name")
    wb = workbook_name(year, profile)
    lines = [
        f"TAX-{year}: HOW TO USE THIS FOLDER",
        f"Prepared for {who}" if who else "",
        "",
        "Everything for this year's tax return goes in this folder. Four steps:",
        "",
        f"1. FILL IN THE ORGANIZER",
        f"   Open \"{wb}\".",
        "   Answer the Screening sheet, then fill in the yellow cells on each sheet it",
        "   points you to. Leave anything that doesn't apply blank.",
        "",
        "2. ADD YOUR DOCUMENTS",
        "   The organizer's Document Checklist sheet lists every document you need and",
        "   which numbered folder it goes in. Save a PDF, photo or download of each one",
        "   there. Each folder has a \"What goes here.txt\" list. Not sure where",
        "   something goes? Put it in 09 Unsorted.",
        "   Name files by form and who sent it, for example \"W-2 - Acme - You.pdf\".",
        "",
        "3. ASK CLAUDE TO CHECK",
        "   Say \"check my tax folder\". Claude tells you what's received, what's still",
        "   missing, and what's in the wrong folder, and ticks off the checklist.",
        "   Claude goes by file names and doesn't open your documents unless you agree.",
        "",
        "4. SEND IT TO YOUR PREPARER",
        "   When everything is in, share this folder or upload its files to your",
        "   preparer through their secure portal.",
        "",
        "FOLDERS",
    ]
    lines += [f"  {f['name']}: {f['holds']}" for f in folders]
    lines += [
        "",
        "PRIVACY",
        "  Don't put full Social Security numbers, bank account numbers or passwords",
        "  in the organizer or in file names. Give those to your preparer securely.",
        "  The organizer collects information; it is not tax advice.",
    ]
    return "\n".join(l for i, l in enumerate(lines) if l or i != 1) + "\n"


def readme_text(year, folder):
    lines = [f"Tax-{year} / {folder['name']}", "", folder["holds"] + ".", ""]
    if folder["documents"]:
        lines.append("Documents for this folder:")
        lines += [f"  - {d}" for d in folder["documents"]]
        lines.append("")
    lines += [
        "Tip: name files with the form and who sent it, for example",
        "  'W-2 - Employer name - You.pdf' or '1099-INT - Bank name.pdf'.",
        "Don't put passwords or full account numbers in file names.",
    ]
    return "\n".join(lines) + "\n"


def setup(year, profile, parent, all_docs=False, workbook=None):
    p = plan(year, profile, all_docs)
    root = Path(parent).expanduser() / p["root"]
    root.mkdir(parents=True, exist_ok=True)
    made = []
    guide = root / p["start_files"]["guide"]
    if not guide.exists():
        guide.write_text(p["start_files"]["guide_text"])
        made.append(guide.name)
    if workbook:
        dest = root / p["start_files"]["workbook"]
        src = Path(workbook).expanduser()
        if not dest.exists():
            shutil.copyfile(src, dest)
            made.append(dest.name)
    for f in p["folders"]:
        sub = root / f["name"]
        if not sub.exists():
            sub.mkdir()
            made.append(f["name"])
        readme = sub / "What goes here.txt"
        if not readme.exists():
            readme.write_text(readme_text(year, f))
    return root, made, p


# --------------------------------------------------------------------------------------
# Matching file names to checklist documents
# --------------------------------------------------------------------------------------
def build_matchers():
    kw = []
    for d in DOCUMENTS:
        for k in d.get("match", []):
            kw.append((compact(k), d["doc"]))
    kw.sort(key=lambda x: -len(x[0]))
    return kw


MATCHERS = build_matchers()
DOC_BY_NAME = {d["doc"]: d for d in DOCUMENTS}


def load_state(year, states):
    """Add the checklist documents of each state module that exists for that year."""
    global MATCHERS, DOC_BY_NAME
    for state in states:
        path = CONFIG_DIR / "states" / str(state).upper() / f"{year}.json"
        if not state or not path.exists():
            continue
        by_name = {d["doc"]: d for d in DOCUMENTS}
        for d in json.loads(path.read_text()).get("documents", []):
            old = by_name.get(d["doc"])
            if old is None:
                DOCUMENTS.append(dict(d))
                by_name[d["doc"]] = DOCUMENTS[-1]
            elif old["needs"] != "always":
                old["needs"] = "always" if d["needs"] == "always" else old["needs"] + [q for q in d["needs"] if q not in old["needs"]]
    MATCHERS = build_matchers()
    DOC_BY_NAME = {d["doc"]: d for d in DOCUMENTS}


def match_name(filename):
    """Return (primary_doc, extra_docs) for a file name, or (None, [])."""
    stem = compact(Path(filename).stem)
    extra = []
    for key, docs in sections.COMBINED_FORMS.items():
        if compact(key) in stem:
            extra = list(docs)
    for key, doc in MATCHERS:
        if key and key in stem:
            return doc, [x for x in extra if x != doc]
    if extra:
        return extra[-1], extra[:-1]
    return None, []


def peek_match(path):
    """Opt-in only. Look at the first page of a local PDF or text file for a form
    number. Returns a checklist document name or None. Never returns document text."""
    text = ""
    suffix = path.suffix.lower()
    try:
        if suffix == ".pdf":
            try:
                import logging
                from pypdf import PdfReader
                logging.getLogger("pypdf").setLevel(logging.CRITICAL)
            except ImportError:
                return None
            reader = PdfReader(str(path))
            if reader.pages:
                text = reader.pages[0].extract_text() or ""
        elif suffix in (".txt", ".csv"):
            text = path.read_text(errors="ignore")
        else:
            return None
    except Exception:
        return None
    body = compact(text[:3000])
    del text
    best = None
    for d in DOCUMENTS:
        for k in d.get("match", []):
            ck = compact(k)
            ck = ck[4:] if ck.startswith("form") else ck
            if not any(ch.isdigit() for ch in ck) or len(ck) < 4:
                continue
            pos = body.find(ck)
            if pos >= 0 and (best is None or (pos, -len(ck)) < (best[0], -best[1])):
                best = (pos, len(ck), d["doc"])
    return best[2] if best else None


def pdf_reader_available():
    try:
        import pypdf  # noqa: F401
        return True
    except ImportError:
        return False


# --------------------------------------------------------------------------------------
# Gathering files
# --------------------------------------------------------------------------------------
def is_start_file(name):
    """The organizer and the how-to guide in the Tax folder root."""
    low = name.lower()
    return low.startswith("00 start here") or low.startswith("00 read me first")


def ignorable(name, workbook_name=None):
    low = name.lower()
    return (low in IGNORE_NAMES or low.startswith(".") or low.startswith("~$")
            or (workbook_name and low == workbook_name.lower()))


def files_from_folder(folder, workbook_name=None):
    root = Path(folder).expanduser()
    if not root.is_dir():
        sys.exit(f"ERROR: folder not found: {root}")
    out = []
    for p in sorted(root.rglob("*")):
        if p.is_dir() or ignorable(p.name, workbook_name):
            continue
        if p.parent == root and is_start_file(p.name):
            continue
        if p.relative_to(root).parts[0].lower() == "00 organizer":  # layout before 0.5.1
            continue
        if any(part.startswith(".") for part in p.relative_to(root).parts):
            continue
        out.append({"path": p.relative_to(root).as_posix(), "size": p.stat().st_size, "abs": p})
    return root, out


def files_from_listing(listing, workbook_name=None):
    data = json.loads(Path(listing).read_text())
    out = []
    for item in data:
        if isinstance(item, str):
            item = {"path": item}
        path = item["path"].strip("/")
        if ignorable(Path(path).name, workbook_name):
            continue
        if "/" not in path and is_start_file(path):
            continue
        if path.lower().startswith("00 organizer/"):  # layout before 0.5.1
            continue
        out.append({"path": path, "size": item.get("size")})
    return out


# --------------------------------------------------------------------------------------
# Crosscheck
# --------------------------------------------------------------------------------------
def crosscheck(year, profile, files, all_docs=False, peek=False):
    fmap = folder_map()
    name_to_fid = {f["name"].lower(): f["id"] for f in sections.FOLDERS}
    docs = needed_documents(profile, all_docs)
    needed_names = {d["doc"] for d in docs}
    found = defaultdict(list)
    misplaced, unrecognised, wrong_year, not_needed = [], [], [], []

    for f in files:
        parts = f["path"].split("/")
        top = parts[0].lower() if len(parts) > 1 else None
        in_fid = name_to_fid.get(top) if top else None
        doc, extra = match_name(parts[-1])
        how = "name"
        if doc is None and peek and f.get("abs"):
            doc = peek_match(f["abs"])
            how = "peek" if doc else how
        if doc is None:
            unrecognised.append({"file": f["path"], "folder": in_fid})
            continue
        f["doc"], f["how"] = doc, how
        for dn in [doc] + extra:
            found[dn].append(f["path"])
        if doc not in needed_names:
            not_needed.append({"file": f["path"], "looks_like": doc})
        want = DOC_BY_NAME[doc]["folder"]
        if in_fid != want:
            misplaced.append({
                "file": f["path"], "looks_like": doc,
                "now_in": fmap[in_fid]["name"] if in_fid else (parts[0] if top else "(top of Tax folder)"),
                "move_to": fmap[want]["name"],
            })
        if want != "personal":
            years = {int(y) for y in YEAR_RE.findall(parts[-1])}
            if years and not years & {year, year + 1}:
                wrong_year.append({"file": f["path"], "years_in_name": sorted(years)})

    # Duplicates: same cleaned-up name and same size (size only when known).
    groups = defaultdict(list)
    for f in files:
        p = Path(f["path"])
        stem = COPY_MARKERS.sub("", p.stem).strip().lower()
        groups[(compact(stem), p.suffix.lower(), f.get("size"))].append(f["path"])
    duplicates = [sorted(v) for v in groups.values() if len(v) > 1]

    checklist = []
    for d in docs:
        hits = found.get(d["doc"], [])
        checklist.append({
            "doc": d["doc"],
            "folder": fmap[d["folder"]]["name"],
            "status": "Received" if hits else "Missing",
            "files": hits,
        })
    return {
        "tax_year": year,
        "summary": {
            "needed": len(checklist),
            "received": sum(c["status"] == "Received" for c in checklist),
            "missing": sum(c["status"] == "Missing" for c in checklist),
            "files_seen": len(files),
            "unrecognised": len(unrecognised),
            "misplaced": len(misplaced),
            "duplicate_groups": len(duplicates),
            "content_peek_used": bool(peek),
            "peek_pdf_reader_available": pdf_reader_available() if peek else None,
        },
        "checklist": checklist,
        "misplaced": misplaced,
        "duplicates": duplicates,
        "wrong_year": wrong_year,
        "not_on_checklist": not_needed,
        "unrecognised": unrecognised,
    }


def print_report(rep):
    s = rep["summary"]
    print(f"Tax-{rep['tax_year']} crosscheck: {s['received']} of {s['needed']} needed documents received, "
          f"{s['missing']} missing. {s['files_seen']} files looked at "
          f"({'names and first-page form numbers' if s['content_peek_used'] else 'names only'}).")
    if s["content_peek_used"] and not s["peek_pdf_reader_available"]:
        print("Note: pypdf is not installed, so PDFs were checked by name only. Nothing was installed.")
    print("\nRECEIVED")
    for c in rep["checklist"]:
        if c["status"] == "Received":
            print(f"  [x] {c['doc']}  ({len(c['files'])} file{'s' if len(c['files']) != 1 else ''})")
    print("\nMISSING")
    for c in rep["checklist"]:
        if c["status"] == "Missing":
            print(f"  [ ] {c['doc']}  -> save in {c['folder']}")
    sections_out = [
        ("IN THE WRONG FOLDER", rep["misplaced"], lambda m: f"  {m['file']}  looks like {m['looks_like']}; move to {m['move_to']}"),
        ("POSSIBLE DUPLICATES", rep["duplicates"], lambda g: "  " + "  |  ".join(g)),
        ("DATED A DIFFERENT YEAR", rep["wrong_year"], lambda w: f"  {w['file']}  (name says {', '.join(map(str, w['years_in_name']))})"),
        ("NOT ON THIS HOUSEHOLD'S CHECKLIST", rep["not_on_checklist"], lambda n: f"  {n['file']}  looks like {n['looks_like']}; check your Screening answers"),
        ("NOT RECOGNISED FROM THE NAME", rep["unrecognised"], lambda u: f"  {u['file']}"),
    ]
    for title, items, fmt in sections_out:
        if items:
            print(f"\n{title}")
            for it in items:
                print(fmt(it))


def update_workbook(path, rep):
    """Mark received documents 'Yes' in the Have it? column. Never downgrades an entry."""
    from openpyxl import load_workbook
    wb = load_workbook(path)
    if "Document Checklist" not in wb.sheetnames:
        sys.exit("ERROR: workbook has no Document Checklist sheet")
    ws = wb["Document Checklist"]
    status = {c["doc"]: c for c in rep["checklist"]}
    changed = 0
    for row in ws.iter_rows(min_row=1):
        a, e, f = row[0], row[4] if len(row) > 4 else None, row[5] if len(row) > 5 else None
        c = status.get(a.value)
        if not c or e is None or c["status"] != "Received":
            continue
        if e.value in (None, "", "No", "Requested"):
            e.value = "Yes"
            changed += 1
        if f is not None and not f.value:
            n = len(c["files"])
            f.value = f"Found {n} file{'s' if n != 1 else ''} in Tax folder"
    wb.save(path)
    return changed


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("plan", "setup", "check"):
        sp = sub.add_parser(name)
        sp.add_argument("--year", type=int, required=True)
        sp.add_argument("--profile", help="Profile JSON (answers decide which documents are needed)")
        sp.add_argument("--all-docs", action="store_true", help="Treat every checklist document as needed")
        sp.add_argument("--state", help="Two-letter home state code (default: the profile's state); the profile's other_states are added too")
        if name == "setup":
            sp.add_argument("--parent", required=True, help="Folder to create Tax-<year> in")
            sp.add_argument("--workbook", help="Organizer .xlsx to copy into the Tax folder root as the START HERE file")
        if name == "check":
            g = sp.add_mutually_exclusive_group(required=True)
            g.add_argument("--folder", help="Local Tax-<year> folder")
            g.add_argument("--listing", help="JSON list of relative file paths from a cloud folder")
            sp.add_argument("--workbook", help="Organizer .xlsx to mark received documents in (local only)")
            sp.add_argument("--peek", action="store_true",
                            help="OPT-IN: read first page of unrecognised local PDFs/text files for a form number")
            sp.add_argument("--json", help="Also write the full report to this JSON file")
    a = ap.parse_args()
    profile = json.loads(Path(a.profile).read_text()) if a.profile else {}
    if not a.profile and not a.all_docs:
        print("NOTE: no profile given, so every document counts as needed.", file=sys.stderr)
        a.all_docs = True
    load_state(a.year, [a.state or profile.get("state")] + profile.get("other_states", []))

    if a.cmd == "plan":
        print(json.dumps(plan(a.year, profile, a.all_docs), indent=2))
    elif a.cmd == "setup":
        root, made, p = setup(a.year, profile, a.parent, a.all_docs, a.workbook)
        print(f"Tax folder: {root}")
        print("Created: " + (", ".join(made) if made else "nothing new (folders already existed)"))
        for f in p["folders"]:
            print(f"  {f['name']}: {len(f['documents'])} document(s)")
    else:
        wb_name = Path(a.workbook).name if a.workbook else None
        if a.folder:
            _, files = files_from_folder(a.folder, wb_name)
        else:
            if a.peek:
                print("NOTE: --peek works on local folders only; ignored for a listing.", file=sys.stderr)
                a.peek = False
            files = files_from_listing(a.listing, wb_name)
        rep = crosscheck(a.year, profile, files, a.all_docs, a.peek)
        print_report(rep)
        if a.json:
            Path(a.json).write_text(json.dumps(rep, indent=2))
        if a.workbook:
            n = update_workbook(a.workbook, rep)
            print(f"\nWorkbook: marked {n} document(s) as received on the Document Checklist.")


if __name__ == "__main__":
    main()
