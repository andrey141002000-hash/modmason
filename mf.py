"""ModMason Studio CLI.

Examples:
  python mf.py doctor
  python mf.py list
  python mf.py texture <project> item my_gem --primary #7c5cff
  python mf.py scaffold <target_dir> mymod "My Mod" com.mymod
  python mf.py build <project>
  python mf.py serve
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from modmason import studio, scaffold  # noqa: E402


def main():
    ap = argparse.ArgumentParser(prog="mf", description="ModMason Studio CLI")
    sub = ap.add_subparsers(dest="cmd", required=True)

    sub.add_parser("doctor")
    sub.add_parser("list")

    t = sub.add_parser("texture")
    t.add_argument("project")
    t.add_argument("kind", choices=["item", "block", "mob"])
    t.add_argument("name")
    t.add_argument("--primary", default="#888888")
    t.add_argument("--secondary", default="")
    t.add_argument("--accent", default="")
    t.add_argument("--eye", default="")
    t.add_argument("--ru", default="")
    t.add_argument("--en", default="")

    s = sub.add_parser("scaffold")
    s.add_argument("target")
    s.add_argument("mod_id")
    s.add_argument("name")
    s.add_argument("pkg")
    s.add_argument("--item", default="ruby")
    s.add_argument("--block", default="ruby_block")
    s.add_argument("--item-color", default="#e040fb")
    s.add_argument("--block-color", default="#7b1fa2")
    s.add_argument("--donor", default="")
    s.add_argument("--preset", default="classic",
                   choices=list(scaffold.codegen.PRESETS.keys()))

    b = sub.add_parser("build")
    b.add_argument("project")

    sub.add_parser("serve")

    args = ap.parse_args()
    ws = studio.default_workspace()

    if args.cmd == "doctor":
        print(json.dumps(studio.doctor(ws), ensure_ascii=False, indent=2))
    elif args.cmd == "list":
        for m in studio.list_mods(ws):
            print(f"{m['name']:<24} {m['path']}")
    elif args.cmd == "texture":
        r = studio.export_texture(args.project, args.kind, args.name,
                                  args.primary, args.secondary, args.accent,
                                  args.eye, args.ru, args.en)
        print("OK", r["mod_id"])
        for w in r["written"]:
            print("  ", w)
    elif args.cmd == "scaffold":
        donor = args.donor or None
        if donor is None:
            for cand in ("echo-hunt-mod", "abyss-elevator-mod"):
                p = os.path.join(ws, cand)
                if os.path.exists(os.path.join(p, "gradlew.bat")):
                    donor = p
                    break
        info = scaffold.scaffold(args.target, args.mod_id, args.name, args.pkg,
                                 args.item, args.block, args.item_color,
                                 args.block_color, donor, preset=args.preset)
        print("CREATED", json.dumps(info, ensure_ascii=False, indent=2))
    elif args.cmd == "build":
        r = studio.build_project(args.project)
        print("SUCCESS" if r["success"] else "FAILED", "jar:", r.get("jar"))
        print(r["tail"])
    elif args.cmd == "serve":
        import app
        app.main()


if __name__ == "__main__":
    main()
