"""Workspace helpers: environment doctor, mod discovery, texture export, build."""
import os
import sys
import json
import shutil
import subprocess
from . import pngutil


def default_workspace() -> str:
    # Explicit override (useful for portable installs / screenshots / CI)
    env = os.environ.get("MODFORGE_WORKSPACE")
    if env:
        return os.path.abspath(env)
    # Frozen (PyInstaller) build: use the folder containing the executable,
    # so a portable ModForgeStudio folder can sit next to the user's mod projects.
    if getattr(sys, "frozen", False):
        return os.path.dirname(os.path.abspath(sys.executable))
    # .../<workspace>/modforge-studio -> parent is the workspace
    here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    return os.path.dirname(here)


def list_mods(workspace: str):
    mods = []
    if not os.path.isdir(workspace):
        return mods
    for name in sorted(os.listdir(workspace)):
        p = os.path.join(workspace, name)
        if os.path.isdir(p) and os.path.exists(os.path.join(p, "gradlew.bat")):
            jar_dir = os.path.join(p, "build", "libs")
            jar = None
            if os.path.isdir(jar_dir):
                jars = [f for f in os.listdir(jar_dir) if f.endswith(".jar") and "sources" not in f]
                if jars:
                    jar = os.path.join(jar_dir, sorted(jars)[-1])
            mods.append({"name": name, "path": p, "jar": jar,
                         "has_manifest": os.path.exists(os.path.join(p, "modforge.json"))})
    return mods


def doctor(workspace: str):
    def ver(cmd):
        try:
            out = subprocess.run(cmd, capture_output=True, text=True, timeout=20, shell=True)
            return (out.stdout or out.stderr).strip().splitlines()[0] if (out.stdout or out.stderr) else "ok"
        except Exception as e:
            return f"не найдено ({e.__class__.__name__})"

    java = ver("java -version")
    javac = ver("javac -version")
    git = ver("git --version")
    ffmpeg = shutil.which("ffmpeg") or r"D:\Apps\ffmpeg\ffmpeg-9.1-full_build\bin\ffmpeg.exe"
    ffmpeg_ok = os.path.exists(ffmpeg) if not shutil.which("ffmpeg") else True
    return {
        "workspace": workspace,
        "java": java,
        "javac": javac,
        "git": git,
        "ffmpeg": ffmpeg if ffmpeg_ok else "не найден (не обязателен для текстур)",
        "mods": list_mods(workspace),
    }


def _merge_lang(assets: str, mod_id: str, key: str, en: str, ru: str):
    lang_dir = os.path.join(assets, "lang")
    os.makedirs(lang_dir, exist_ok=True)
    for fname, val in (("en_us.json", en), ("ru_ru.json", ru)):
        p = os.path.join(lang_dir, fname)
        data = {}
        if os.path.exists(p):
            try:
                data = json.load(open(p, encoding="utf-8"))
            except Exception:
                data = {}
        data[key] = val
        json.dump(data, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=2)


def export_texture(project: str, kind: str, name: str,
                   primary: str, secondary: str = "", accent: str = "",
                   eye: str = "", lang_ru: str = "", lang_en: str = ""):
    project = os.path.abspath(project)
    if not os.path.exists(os.path.join(project, "gradlew.bat")):
        raise ValueError("Это не папка Fabric-мода (нет gradlew.bat): " + project)

    # find mod id from fabric.mod.json
    fmj = os.path.join(project, "src", "main", "resources", "fabric.mod.json")
    mod_id = "mymod"
    if os.path.exists(fmj):
        try:
            mod_id = json.load(open(fmj, encoding="utf-8")).get("id", mod_id)
        except Exception:
            pass
    assets = os.path.join(project, "src", "main", "resources", "assets", mod_id)
    name = name.strip().lower().replace(" ", "_")
    if not name:
        raise ValueError("Укажи имя текстуры")

    p = pngutil.hexrgb(primary, (120, 120, 120))
    s = pngutil.hexrgb(secondary, pngutil._shade(p, 0.5))
    a = pngutil.hexrgb(accent, pngutil._shade(p, 1.5))
    e = pngutil.hexrgb(eye, (255, 80, 80))

    written = []
    if kind == "item":
        tex = os.path.join(assets, "textures", "item", name + ".png")
        pngutil.write_png(tex, 16, 16, pngutil.item_texture(p, s, a))
        written.append(tex)
        model = os.path.join(assets, "models", "item", name + ".json")
        os.makedirs(os.path.dirname(model), exist_ok=True)
        json.dump({"parent": "minecraft:item/generated",
                   "textures": {"layer0": f"{mod_id}:item/{name}"}},
                  open(model, "w", encoding="utf-8"), indent=2)
        written.append(model)
        _merge_lang(assets, mod_id, f"item.{mod_id}.{name}",
                    lang_en or name.replace('_', ' ').title(), lang_ru or name)

    elif kind == "block":
        tex = os.path.join(assets, "textures", "block", name + ".png")
        pngutil.write_png(tex, 16, 16, pngutil.block_texture(p, s, a))
        written.append(tex)
        bm = os.path.join(assets, "models", "block", name + ".json")
        im = os.path.join(assets, "models", "item", name + ".json")
        bs = os.path.join(assets, "blockstates", name + ".json")
        for path, obj in (
            (bm, {"parent": "minecraft:block/cube_all", "textures": {"all": f"{mod_id}:block/{name}"}}),
            (im, {"parent": f"{mod_id}:block/{name}"}),
            (bs, {"variants": {"": {"model": f"{mod_id}:block/{name}"}}}),
        ):
            os.makedirs(os.path.dirname(path), exist_ok=True)
            json.dump(obj, open(path, "w", encoding="utf-8"), indent=2)
            written.append(path)
        loot = os.path.join(project, "src", "main", "resources", "data", mod_id,
                            "loot_table", "blocks", name + ".json")
        os.makedirs(os.path.dirname(loot), exist_ok=True)
        json.dump({"type": "minecraft:block", "pools": [{"rolls": 1,
                   "entries": [{"type": "minecraft:item", "name": f"{mod_id}:{name}"}],
                   "conditions": [{"condition": "minecraft:survives_explosion"}]}]},
                  open(loot, "w", encoding="utf-8"), indent=2)
        written.append(loot)
        _merge_lang(assets, mod_id, f"block.{mod_id}.{name}",
                    lang_en or name.replace('_', ' ').title(), lang_ru or name)

    elif kind == "mob":
        tex = os.path.join(assets, "textures", "entity", name + ".png")
        pngutil.write_png(tex, 64, 64, pngutil.mob_texture(p, s, a, e))
        written.append(tex)
        _merge_lang(assets, mod_id, f"entity.{mod_id}.{name}",
                    lang_en or name.replace('_', ' ').title(), lang_ru or name)
    else:
        raise ValueError("Неизвестный тип: " + kind)

    return {"mod_id": mod_id, "written": written}


def build_project(project: str, timeout: int = 420):
    project = os.path.abspath(project)
    if not os.path.exists(os.path.join(project, "gradlew.bat")):
        raise ValueError("Нет gradlew.bat в " + project)
    try:
        proc = subprocess.run(["cmd", "/c", "gradlew.bat", "build", "--console=plain"],
                             cwd=project, capture_output=True, text=True,
                             timeout=timeout, encoding="utf-8", errors="replace")
        out = (proc.stdout or "") + "\n" + (proc.stderr or "")
        tail = "\n".join(out.splitlines()[-60:])
        success = proc.returncode == 0 and "BUILD SUCCESSFUL" in out
        jar = None
        jd = os.path.join(project, "build", "libs")
        if os.path.isdir(jd):
            jars = [f for f in os.listdir(jd) if f.endswith(".jar") and "sources" not in f]
            if jars:
                jar = os.path.join(jd, sorted(jars)[-1])
        return {"success": success, "code": proc.returncode, "tail": tail, "jar": jar}
    except subprocess.TimeoutExpired:
        return {"success": False, "code": -1, "tail": "Сборка превысила таймаут (%s с)." % timeout, "jar": None}
