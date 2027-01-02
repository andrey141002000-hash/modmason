"""Структурные тесты генератора ModMason (без долгой Gradle-сборки).

Запуск:  python -m unittest discover -s tests -v
Медленный тест реальной сборки:  set MODMASON_RUN_GRADLE=1 && python -m unittest ...
"""
import json
import os
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from modmason import scaffold, codegen  # noqa: E402


def _gen(preset: str, tmp: str) -> str:
    target = os.path.join(tmp, "mod_" + preset)
    scaffold.scaffold(
        target, "test_mod", "Test Mod", "com.test.mod",
        item="ruby", block="ruby_block",
        item_color="#e040fb", block_color="#7b1fa2",
        preset=preset)
    return target


class GeneratorTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory(prefix="mm_test_")
        self.tmp = self._tmp.name

    def tearDown(self):
        self._tmp.cleanup()

    def test_every_preset_generates_valid_layout(self):
        main_name = scaffold.pascal("test_mod") + "Mod"  # TestModMod
        for preset in codegen.PRESETS:
            with self.subTest(preset=preset):
                t = _gen(preset, self.tmp)
                # wrapper на месте (главный фикс v0.2)
                self.assertTrue(os.path.exists(os.path.join(t, "gradlew.bat")))
                self.assertTrue(os.path.exists(
                    os.path.join(t, "gradle", "wrapper", "gradle-wrapper.jar")))
                # базовые файлы
                self.assertTrue(os.path.exists(os.path.join(t, "build.gradle")))
                fmj_path = os.path.join(t, "src", "main", "resources", "fabric.mod.json")
                with open(fmj_path, encoding="utf-8") as f:
                    fmj = json.load(f)
                self.assertEqual(fmj["id"], "test_mod")
                self.assertIn("main", fmj["entrypoints"])
                self.assertTrue(fmj["entrypoints"]["main"][0].endswith("." + main_name))
                self.assertTrue(os.path.exists(
                    os.path.join(t, "src", "main", "resources", fmj["icon"])))
                # весь JSON валиден
                for dirpath, _dirs, files in os.walk(os.path.join(t, "src", "main", "resources")):
                    for fn in files:
                        if fn.endswith(".json"):
                            with open(os.path.join(dirpath, fn), encoding="utf-8") as f:
                                json.load(f)
                # главный класс и ModContent существуют
                java_root = os.path.join(t, "src", "main", "java", "com", "test", "mod")
                self.assertTrue(os.path.exists(os.path.join(java_root, main_name + ".java")))
                self.assertTrue(os.path.exists(os.path.join(java_root, "ModContent.java")))

    def test_mob_preset_adds_client_entry_and_classes(self):
        t = _gen("mob", self.tmp)
        with open(os.path.join(t, "src", "main", "resources", "fabric.mod.json"), encoding="utf-8") as f:
            fmj = json.load(f)
        self.assertIn("client", fmj["entrypoints"])
        java_root = os.path.join(t, "src", "main", "java", "com", "test", "mod")
        for fn in ("ClientMod.java", "RubyGolemEntity.java",
                   "RubyGolemModel.java", "RubyGolemRenderer.java"):
            self.assertTrue(os.path.exists(os.path.join(java_root, fn)), fn)

    def test_magic_preset_adds_wand(self):
        t = _gen("magic", self.tmp)
        self.assertTrue(os.path.exists(os.path.join(
            t, "src", "main", "java", "com", "test", "mod", "MagicWandItem.java")))

    def test_mega_contains_all_feature_classes(self):
        t = _gen("mega", self.tmp)
        java_root = os.path.join(t, "src", "main", "java", "com", "test", "mod")
        for fn in ("MagicWandItem.java", "RubyGolemEntity.java",
                   "RubyGolemModel.java", "RubyGolemRenderer.java", "ClientMod.java"):
            self.assertTrue(os.path.exists(os.path.join(java_root, fn)), fn)
        recipes = os.listdir(os.path.join(t, "src", "main", "resources",
                                         "data", "test_mod", "recipe"))
        self.assertGreaterEqual(len(recipes), 8)


@unittest.skipUnless(os.environ.get("MODMASON_RUN_GRADLE") == "1",
                     "медленный тест: реальная Gradle-сборка")
class GradleBuildTests(unittest.TestCase):
    def test_classic_project_compiles(self):
        import subprocess
        tmp = tempfile.mkdtemp(prefix="mm_gradle_")
        t = _gen("classic", tmp)
        proc = subprocess.run(["cmd", "/c", "gradlew.bat", "build", "--console=plain"],
                              cwd=t, capture_output=True, text=True, timeout=600)
        self.assertEqual(proc.returncode, 0, (proc.stdout or "")[-4000:] + (proc.stderr or "")[-2000:])


if __name__ == "__main__":
    unittest.main()
