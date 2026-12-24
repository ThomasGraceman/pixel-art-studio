"""Command line for the Pixel Art Studio Plus scene production framework.

Run from the fork root (pixel-art-studio-plus):
  python -m framework.cli profiles [--ref profile=path[;path]] [--only name]
  python -m framework.cli decompose --description "..." [--ref 6.png ...] [--project DIR]
  python -m framework.cli generate [--only id1,id2] [--project DIR]
  python -m framework.cli export [--project DIR]
  python -m framework.cli manifest [--project DIR]
  python -m framework.cli refresh [--project DIR]
  python -m framework.cli status [--project DIR]
  python -m framework.cli all [--description ...] [--ref ...] [--project DIR]
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
FORK = HERE.parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import pipeline  # noqa: E402

DEFAULT_DESCRIPTION = ("A dark-fantasy cathedral interior at morning service: a high priest in ivory and gold vestments raises both arms in blessing "
                       "behind an elevated altar with candles, flowers and banners, before a congregation of believers, clergy and guards, "
                       "beneath a monumental stained-glass window with a golden radial motif. Top-left objective panel, top-right piety/faith/influence "
                       "statistics, lower-left character portrait, bottom toolbar with five icons.")


def _resolve_project(arg) -> Path:
    if arg:
        return Path(arg)
    return pipeline.DEFAULT_PROJECT


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="framework.cli", description="Pixel Art Studio Plus scene production pipeline")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("profiles", help="extract independent style profiles from references")
    p.add_argument("--ref", action="append", default=[], help="profile=path1;path2 override")
    p.add_argument("--only", default="", help="comma separated profile names")

    p = sub.add_parser("decompose", help="description/references -> scene plan + dependency graph")
    p.add_argument("--description", default=DEFAULT_DESCRIPTION)
    p.add_argument("--ref", action="append", default=[])
    p.add_argument("--archetype", default="auto")
    p.add_argument("--project", default="")

    p = sub.add_parser("generate", help="generate assets into the Godot project")
    p.add_argument("--only", default="", help="comma separated asset ids (single asset regeneration)")
    p.add_argument("--project", default="")

    for name, hlp in (("export", "copy scripts, Godot MCP project tools, addon and settings"), ("manifest", "inspect assets and write the production manifest"), ("refresh", "refresh Godot status from QA reports"), ("status", "print pipeline status")):
        p = sub.add_parser(name, help=hlp)
        p.add_argument("--project", default="")

    p = sub.add_parser("all", help="profiles (if missing) -> decompose -> generate -> export -> manifest")
    p.add_argument("--description", default=DEFAULT_DESCRIPTION)
    p.add_argument("--ref", action="append", default=[])
    p.add_argument("--project", default="")
    p.add_argument("--only", default="")

    args = ap.parse_args(argv)
    project = _resolve_project(getattr(args, "project", ""))

    if args.cmd == "profiles":
        overrides = {}
        for r in args.ref:
            k, _, v = r.partition("=")
            overrides[k] = [s for s in v.split(";") if s]
        only = [s for s in args.only.split(",") if s] or None
        idx = pipeline.stage_profiles(overrides, only)
        print(json.dumps(idx, indent=2))
        return 0
    if args.cmd == "decompose":
        plan = pipeline.stage_decompose(args.description, args.ref, project, archetype=args.archetype)
        print(f"archetype: {plan['archetype']} ({plan['archetype_label']})")
        print(f"elements: {len(plan['elements'])}  ->  {project / 'data' / 'scene' / 'scene_plan.json'}")
        for el in plan["elements"]:
            print(f"  [{el['group']:<15}] {el['id']:<26} {el['asset_class']:<22} x{el['quantity']}  <- {el['generator']}")
        return 0
    if args.cmd == "generate":
        only = [s for s in args.only.split(",") if s.strip()] or None
        written = pipeline.stage_generate(project, only)
        print(f"generated {len(written)} files in {project}")
        for w in written:
            print("  ", w)
        return 0
    if args.cmd == "export":
        res = pipeline.stage_export(project)
        print(json.dumps(res, indent=2))
        return 0
    if args.cmd == "manifest":
        man = pipeline.stage_manifest(project)
        s = man["status_summary"] if "status_summary" in man else None
        import manifest as mf
        s = mf.status_summary(man)
        print(json.dumps({"assets": s["assets_total"], "passed": s["passed"], "failed": s["failed_inspection"], "by_category": s["by_category"], "placed_in_scene": s["placed_in_scene"], "validation": man["validation"], "stages": s["stages"]}, indent=2))
        return 0 if man["validation"]["ok"] else 1
    if args.cmd == "refresh":
        print(json.dumps(pipeline.refresh_godot_status(project), indent=2))
        return 0
    if args.cmd == "status":
        print(json.dumps(pipeline.stage_status(project), indent=2))
        return 0
    if args.cmd == "all":
        if not (FORK / "measurements" / "styles" / "dark_fantasy_environment.json").exists():
            pipeline.stage_profiles()
        pipeline.stage_decompose(args.description, args.ref, project)
        only = [s for s in args.only.split(",") if s.strip()] or None
        pipeline.stage_generate(project, only)
        pipeline.stage_export(project)
        man = pipeline.stage_manifest(project)
        print(json.dumps({"assets": len(man["assets"]), "validation": man["validation"], "sheets": man["contact_sheets"]}, indent=2))
        return 0 if man["validation"]["ok"] else 1
    return 2


if __name__ == "__main__":
    sys.exit(main())
