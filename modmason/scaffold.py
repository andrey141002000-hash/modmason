"""Scaffold a minimal but feature-rich, buildable Fabric 1.21.1 mod.

С v0.2 генерация кода/ресурсов вынесена в modmason.codegen (пресеты).
Этот модуль отвечает за Gradle-каркас, Gradle Wrapper, fabric.mod.json,
иконку и манифест ModMason.
"""
import json
import os
import shutil

from . import pngutil, codegen
from .resources import wrapper_root

MC = "1.21.1"
YARN = "1.21.1+build.3"
LOADER = "0.16.5"
FABRIC = "0.104.0+1.21.1"

_WRAPPER_FILES = (
    ("gradlew", "gradlew"),
    ("gradlew.bat", "gradlew.bat"),
    (os.path.join("gradle", "wrapper", "gradle-wrapper.jar"),
     os.path.join("gradle", "wrapper", "gradle-wrapper.jar")),
    (os.path.join("gradle", "wrapper", "gradle-wrapper.properties"),
     os.path.join("gradle", "wrapper", "gradle-wrapper.properties")),
)


def pascal(mod_id: str) -> str:
    return codegen.pascal(mod_id)


def _write(path, content):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if isinstance(content, (dict, list)):
        content = json.dumps(content, ensure_ascii=False, indent=2)
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        f.write(content)


def _install_wrapper(target: str, donor: str | None) -> str:
    """Копирует wrapper из донора или из встроенного шаблона. Возвращает источник."""
    src_root = None
    if donor and os.path.isdir(donor) and os.path.exists(os.path.join(donor, "gradlew.bat")):
        src_root = donor
    elif os.path.exists(os.path.join(wrapper_root(), "gradlew.bat")):
        src_root = wrapper_root()
    if src_root is None:
        return "missing"
    for src_rel, dst_rel in _WRAPPER_FILES:
        src = os.path.join(src_root, src_rel)
        dst = os.path.join(target, dst_rel)
        if os.path.exists(src):
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copy2(src, dst)
    return src_root


def _make_icon(path: str, color: str) -> None:
    base = pngutil.hexrgb(color, (123, 31, 162))
    tex16 = pngutil.block_texture(base, pngutil._shade(base, 0.5),
                                  pngutil._shade(base, 1.6))
    big = []
    for y in range(16):
        row = tex16[y * 16:(y + 1) * 16]
        for _ in range(4):
            for c in row:
                big.extend([c] * 4)
    # выше получили 64 строки по 64 пикселя через горизонтальное расширение;
    # но row повторяется 4 раза подряд по Y уже здесь.
    pngutil.write_png(path, 64, 64, big)


def scaffold(target: str, mod_id: str, mod_name: str, pkg: str,
             item: str = "ruby", block: str = "ruby_block",
             item_color="#e040fb", block_color="#7b1fa2",
             donor: str | None = None, preset: str = "classic",
             features=None) -> dict:
    target = os.path.abspath(target)
    if os.path.exists(os.path.join(target, "gradlew.bat")):
        raise FileExistsError("В папке уже есть Gradle-проект: " + target)
    os.makedirs(target, exist_ok=True)

    if features is None:
        features = codegen.PRESETS.get(preset, [])
    features = list(features)
    main_class = pascal(mod_id) + "Mod"

    res = os.path.join(target, "src", "main", "resources")

    # ---- gradle ----
    _write(os.path.join(target, "gradle.properties"),
           f"org.gradle.jvmargs=-Xmx2G\norg.gradle.parallel=true\n"
           f"minecraft_version={MC}\nyarn_mappings={YARN}\nloader_version={LOADER}\n"
           f"mod_version=0.1.0\nmaven_group={pkg}\narchives_base_name={mod_id}\n"
           f"fabric_version={FABRIC}\n")
    _write(os.path.join(target, "settings.gradle"),
           "pluginManagement {\n    repositories {\n"
           "        maven { name = 'Fabric'; url = 'https://maven.fabricmc.net/' }\n"
           "        gradlePluginPortal()\n        mavenCentral()\n    }\n}\n"
           f"rootProject.name = '{mod_id}'\n")
    _write(os.path.join(target, "build.gradle"), """plugins {
\tid 'fabric-loom' version '1.7.4'
\tid 'maven-publish'
}
version = project.mod_version
group = project.maven_group
base { archivesName = project.archives_base_name }
repositories { mavenCentral() }
dependencies {
\tminecraft "com.mojang:minecraft:${project.minecraft_version}"
\tmappings "net.fabricmc:yarn:${project.yarn_mappings}:v2"
\tmodImplementation "net.fabricmc:fabric-loader:${project.loader_version}"
\tmodImplementation "net.fabricmc.fabric-api:fabric-api:${project.fabric_version}"
}
processResources {
\tinputs.property "version", project.version
\tfilesMatching("fabric.mod.json") { expand "version": project.version }
}
tasks.withType(JavaCompile).configureEach { it.options.release = 21 }
java { withSourcesJar(); sourceCompatibility = JavaVersion.VERSION_21; targetCompatibility = JavaVersion.VERSION_21 }
""")

    wrapper_src = _install_wrapper(target, donor)

    # ---- fabric.mod.json ----
    entrypoints = {"main": [f"{pkg}.{main_class}"]}
    if "mob" in features:
        entrypoints["client"] = [f"{pkg}.ClientMod"]
    fabric_json = {
        "schemaVersion": 1, "id": mod_id, "version": "${version}",
        "name": mod_name,
        "description": f"{mod_name} — сгенерировано ModMason Studio (preset: {preset}).",
        "authors": ["ModMason"], "license": "MIT", "environment": "*",
        "icon": "icon.png",
        "entrypoints": entrypoints,
        "depends": {"fabricloader": ">=0.16.5", "minecraft": "~1.21.1",
                    "java": ">=21", "fabric-api": "*"},
    }
    _write(os.path.join(res, "fabric.mod.json"), fabric_json)
    _make_icon(os.path.join(res, "icon.png"), block_color)

    # ---- весь код, модели, текстуры, lang, рецепты, лут ----
    codegen.generate(
        target=target, mod_id=mod_id, mod_name=mod_name, pkg=pkg,
        main_class=main_class, item=item, block=block,
        item_color=item_color, block_color=block_color, features=features)

    # ---- manifest for ModMason ----
    _write(os.path.join(target, "modmason.json"), {
        "mod_id": mod_id, "name": mod_name, "package": pkg,
        "main_class": main_class, "preset": preset, "features": features,
        "wrapper": wrapper_src,
        "items": [{"name": item, "color": item_color}],
        "blocks": [{"name": block, "color": block_color}],
    })

    return {"target": target, "main_class": main_class, "package": pkg,
            "preset": preset, "features": features, "wrapper": wrapper_src}
