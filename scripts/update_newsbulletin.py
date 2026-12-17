#!/usr/bin/env python3
"""Create concise, content-specific Danish Nyhedsbulletin stories."""
from __future__ import annotations
import argparse, json, re, subprocess
from datetime import datetime, timezone
from pathlib import Path
import yaml
from bulletin_describe import describe

ROOT=Path(__file__).resolve().parents[1]
CONTENT=ROOT/"content"
ACTIVITY=CONTENT/"activity.md"

def parse_record(text):
    match=re.match(r"\A---\s*\n(.*?)\n---\s*\n?(.*)\Z",text,re.S)
    if not match:
        return {}, ""
    return (yaml.safe_load(match.group(1)) or {}), match.group(2).strip()

def read_meta(path):
    file=ROOT/path
    if not file.is_file():
        return {}
    return parse_record(file.read_text(encoding="utf-8"))[0]

def git_text(ref,path):
    if not ref or set(ref)=={"0"}:
        return ""
    result=subprocess.run(["git","show",f"{ref}:{path}"],cwd=ROOT,text=True,capture_output=True)
    return result.stdout if result.returncode==0 else ""

def changed_paths(before,after):
    if not before or set(before)=={"0"}:
        return []
    return subprocess.check_output(["git","diff","--name-only","--diff-filter=AMRT",before,after],cwd=ROOT,text=True).splitlines()

def add_entry(target,path,kind):
    meta=read_meta(path)
    ident=str(meta.get("id") or Path(path).stem)
    label=str(meta.get("name") or meta.get("title") or meta.get("label") or Path(path).stem.replace("-"," ").replace("_"," "))
    target[kind][ident]={"id":ident,"label":label,"path":path}

def enrichment_changes(path,before,kind,entries):
    field="people" if kind=="people" else "claims"
    newmeta,_=parse_record((ROOT/path).read_text(encoding="utf-8"))
    newmap=newmeta.get(field) or {}
    oldmeta,_=parse_record(git_text(before,path))
    oldmap=oldmeta.get(field) or {}
    changed=[str(k) for k in set(newmap)|set(oldmap) if newmap.get(k)!=oldmap.get(k)]
    folder="people" if kind=="people" else "claims"
    for ident in changed:
        record=f"content/{folder}/{ident}.md"
        if (ROOT/record).is_file():
            add_entry(entries,record,kind)

def prior_counts(before):
    counts={}
    for folder in ("people","claims","sources","places","media"):
        if not before or set(before)=={"0"}:
            counts[folder]=0
            continue
        output=subprocess.check_output(["git","ls-tree","-r","--name-only",before,"--",f"content/{folder}"],cwd=ROOT,text=True)
        counts[folder]=sum(1 for p in output.splitlines() if p.endswith(".md"))
    return counts

def prior_date(before):
    if not before or set(before)=={"0"}:
        return datetime.now(timezone.utc).date().isoformat()
    value=subprocess.check_output(["git","show","-s","--format=%cs",before],cwd=ROOT,text=True).strip()
    return value or datetime.now(timezone.utc).date().isoformat()

def load_bulletins(raw):
    bulletin_start=raw.find("bulletins:")
    front_matter_end=raw.find("\n---", raw.find("---")+3)
    if bulletin_start < 0 or front_matter_end < 0:
        raise SystemExit("activity.md bulletins field/front matter not found; refusing to overwrite")
    bulletin_value_start=raw.find("[", bulletin_start)
    if bulletin_value_start < 0 or bulletin_value_start > front_matter_end:
        raise SystemExit("activity.md bulletins JSON array not found; refusing to overwrite")
    return json.loads(raw[bulletin_value_start:front_matter_end].strip())

def write_bulletins(raw,bulletins,snapshot=None):
    if snapshot is not None:
        raw=re.sub(r"(?m)^stats_snapshot:.*\n","",raw)
    replacement=("stats_snapshot: "+json.dumps(snapshot,ensure_ascii=False,separators=(",",":"))+"\n" if snapshot is not None else "")
    replacement+="bulletins: "+json.dumps(bulletins,ensure_ascii=False,separators=(",",":"))
    bulletin_start=raw.find("bulletins:")
    front_matter_end=raw.find("\n---", raw.find("---")+3)
    if bulletin_start < 0 or front_matter_end < 0:
        raise SystemExit("Could not locate activity front matter safely")
    ACTIVITY.write_text(raw[:bulletin_start]+replacement+raw[front_matter_end:],encoding="utf-8")

GENERIC=("Redaktionel ændring i slægtshistorien","Der er tilføjet nyt historisk materiale","Kildegrundlag og åbne spørgsmål fremgår af de berørte poster","Se de berørte poster")

def rewrite_all():
    """Re-describe every stored bulletin from its recorded paths (current file contents)."""
    raw=ACTIVITY.read_text(encoding="utf-8")
    bulletins=load_bulletins(raw)
    kept=[];rewritten=dropped=0
    for item in bulletins:
        if not isinstance(item,dict):
            continue
        story=describe(item.get("paths") or [])
        if story:
            for key in ("title","body","label","links","more","images","people"):
                item.pop(key,None)
            item.update(story)
            rewritten+=1
            kept.append(item)
        elif any(g in str(item.get("title",""))+str(item.get("body","")) for g in GENERIC):
            dropped+=1
        else:
            kept.append(item)
    write_bulletins(raw,kept)
    print(f"Rewrote {rewritten} bulletins, dropped {dropped} with nothing concrete, kept {len(kept)}.")

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--before",default="")
    ap.add_argument("--after",default="HEAD")
    ap.add_argument("--rewrite-all",action="store_true",help="re-describe every stored bulletin")
    args=ap.parse_args()
    if args.rewrite_all:
        rewrite_all()
        return
    paths=changed_paths(args.before,args.after)
    paths=[p for p in paths if p!="content/activity.md"]
    research=[p for p in paths if p.startswith("content/") and p not in ("content/activity.md","content/STATUS.md","content/README.md")]
    media=[p for p in paths if p.startswith(("images/","media/files/"))]
    if not research and not media:
        print("No substantive public research/media changes; bulletin unchanged.")
        return

    raw=ACTIVITY.read_text(encoding="utf-8")
    bulletins=load_bulletins(raw)
    commit=args.after if args.after and set(args.after)!={"0"} else subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip()
    if any(isinstance(x,dict) and x.get("commit")==commit for x in bulletins):
        print("Bulletin already exists for this commit.")
        return
    expanded=list(research)
    for path,kind in (("content/person-enrichment.md","people"),("content/research-enrichment.md","claims")):
        if path in research:
            found={"people":{},"claims":{},"sources":{},"places":{},"media":{}}
            enrichment_changes(path,args.before,kind,found)
            expanded+=[x["path"] for x in found[kind].values()]
    story=describe(expanded+media)
    if not story:
        print("Nothing concrete to describe; no bulletin added.")
        return
    now=datetime.now(timezone.utc)
    item={
      "date":now.date().isoformat(),
      "date_label":now.strftime("%d.%m.%Y"),
      "created_at":now.isoformat(timespec="seconds").replace("+00:00","Z"),
      "paths":list(dict.fromkeys(expanded+media)),"commit":commit,**story
    }
    bulletins.insert(0,item)

    snapshot=prior_counts(args.before)
    snapshot["date"]=prior_date(args.before)
    write_bulletins(raw,bulletins,snapshot)
    print(f"Added content-specific Nyhedsbulletin story for {commit}.")

if __name__=="__main__":
    main()
