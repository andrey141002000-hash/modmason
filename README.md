# 🛠 ModMason Studio

**Создавай текстуры и РАБОЧИЙ Fabric-мод для Minecraft 1.21.1 с готовыми фичами — без ручной рутины.**

[![Download for Windows](https://img.shields.io/badge/%E2%AC%87%20Download-Windows%20.zip-0078D4?style=for-the-badge&logo=windows&logoColor=white)](https://github.com/andrey141002000-hash/modmason/releases/latest/download/ModMasonStudio-0.2.0-windows.zip)
[![Release](https://img.shields.io/github/v/release/andrey141002000-hash/modmason?label=latest)](https://github.com/andrey141002000-hash/modmason/releases/latest)
[![CI](https://github.com/andrey141002000-hash/modmason/actions/workflows/ci.yml/badge.svg)](https://github.com/andrey141002000-hash/modmason/actions)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

> **Windows (готовый exe, Python не нужен):**
> 1. Скачай [`ModMasonStudio-0.2.0-windows.zip`](https://github.com/andrey141002000-hash/modmason/releases/latest/download/ModMasonStudio-0.2.0-windows.zip)
> 2. Распакуй архив
> 3. Запусти `ModMasonStudio.exe`
>
> Если Windows SmartScreen предупреждает (подписи пока нет): нажми **Подробнее → Всё равно запустить**.

ModMason Studio — это настольное приложение (Tkinter) + веб-интерфейс + CLI на одном ядре.
Оно автоматизирует самую повторяющуюся часть моддинга: генерацию текстур, моделей,
blockstate, локализации, лут-таблиц, рецептов, скаффолд нового Fabric-проекта с **рабочими
пресетами Java-логики** и запуск сборки Gradle.

> Статус: **0.2.0**. Из сгенерированного проекта сразу получается играбельный мод:
> пресеты «клинок / еда / волшебный жезл / комплект брони / кастомный моб /
> функциональный блок» или **«ВСЁ СРАЗУ»**. Gradle Wrapper встроен — отдельный
> Gradle и проекты-доноры не нужны.

![ModMason Studio — окружение](docs/screenshots/studio.png)

![ModMason Studio — генератор текстур](docs/screenshots/textures.png)

---

## ✨ Возможности

- **Нативное desktop-окно** (Tkinter, без браузера) с тёмной темой, меню и статус-баром.
- **Веб-версия** на чистом Python stdlib (`http.server`) — без сторонних пакетов.
- **CLI** для автоматизации и использования другими инструментами/AI.
- **Диагностика окружения**: Java / javac / Git / FFmpeg, поиск Fabric-проектов и собранных jar.
- **Генератор текстур** в стиле Minecraft:
  - предмет `16×16` (самоцвет/инструмент),
  - блок `16×16`,
  - моб `64×64` под классическую бипед-модель (глаза, ядро на груди, тени граней);
  - автоматически создаются `item/block model`, `blockstate`, `lang` (RU/EN),
    а для блока — ещё и лут-таблица.
- **Скаффолд нового мода 1.21.1**: встроенный **Gradle Wrapper 8.10.2** (не нужен
  системный Gradle и проекты-доноры), `fabric.mod.json` с иконкой, главный класс,
  креативная вкладка, текстуры, модели, рецепты, лут.
- **Пресеты с РАБОЧЕЙ Java-логикой** (генерируются валидные исходники 1.21.1):
  - ⚔️ **Клинок** — `SwordItem` с характеристиками и рецептом;
  - 🍎 **Еда** — `FoodComponent` с эффектом регенерации;
  - ⚡ **Волшебный жезл** — молния в точке взгляда, лечение, кулдаун;
  - 🛡 **Комплект брони** — свой `ArmorMaterial`, 4 предмета, рецепты;
  - 🐾 **Кастомный враждебный голем** — сущность, цели ИИ, модель/рендер, яйцо призыва, лут;
  - 💡 **Функциональный блок-лампа** — ПКМ накладывает свечение и скорость;
  - 🎁 **«ВСЁ СРАЗУ» (`mega`)** — все пресеты в одном моде.
- **Сборка из UI**: потоковый лог `gradlew build`, статус и путь к `build/libs/*.jar`,
  кнопка **«Создать и собрать»**.
- **Качество**: unit-тесты генератора (`tests/`) и GitHub Actions CI с реальной
  Gradle-сборкой сгенерированного `mega`-мода.
- Всё генерируется **локально**, без сети и внешних Python-библиотек.

---

## 📦 Требования

- **Python 3.10+** (проверено на 3.15; внешние пакеты не нужны — используется только stdlib).
- **JDK 21** для сборки Minecraft 1.21.1 (проверено на OpenJDK 21).
- Windows (пути/лаунчеры рассчитаны на Windows; само ядро кроссплатформенное).
- Опционально: Git, FFmpeg (для работы со звуком в других проектах).

---

## 🚀 Быстрый старт

```bash
git clone https://github.com/andrey141002000-hash/modmason.git
cd modmason
python desktop.py
```

Или на Windows:

1. Двойной клик по **`ModMason Desktop.bat`** (запуск с консолью)
   либо **`ModMason Desktop.vbs`** (тихий запуск без консоли).
2. (Необязательно) Создай ярлык на рабочем столе:
   **правый клик по `install_shortcut.ps1` → «Выполнить с помощью PowerShell»**.

Веб-версия:

```bash
python app.py
# открыть http://127.0.0.1:8765
```

> Рабочая папка с модами по умолчанию — **родительская папка** относительно `modmason/`.
> Можно переопределить переменной окружения `MODMASON_WORKSPACE`.

---

## 🧭 Как пользоваться

1. Вкладка **«Окружение»** — проверь Java 21 и найденные Fabric-проекты.
2. **«Новый мод»** — выбери **пресет**, задай ID/название/пакет и цвета →
   **Создать проект** (или сразу **Создать и собрать**).
3. **«Текстуры»** — (необязательно) выбери проект, тип (предмет/блок/моб), имя и цвета →
   **Создать в моде**. Файлы сразу попадут в `src/main/resources/assets/<modid>/...`.
4. **«Сборка»** — выбери проект → **Собрать** → дождись `BUILD SUCCESSFUL` и забери jar из `build/libs`.

> Первый запуск `gradlew build` докачивает Fabric/Minecraft-зависимости в кэш Gradle;
> последующие сборки быстрее. Wrapper уже лежит в каждом проекте.

---

## 🖥 CLI

```bash
python mf.py doctor
python mf.py list
python mf.py texture <путь_к_моду> item  my_gem   --primary "#7c5cff"
python mf.py texture <путь_к_моду> block my_ore   --primary "#37d0c0"
python mf.py texture <путь_к_моду> mob   boss     --primary "#608450" --eye "#ff5050"
python mf.py scaffold <папка> mymod "My Mod" com.mymod --preset mega
# пресеты: classic sword food magic armor mob funcblock mega
python mf.py build <путь_к_моду>
python mf.py serve
```

## 🧪 Тесты и CI

```bash
python -m unittest discover -s tests -v
# медленный тест реальной Gradle-сборки сгенерированного мода:
set MODMASON_RUN_GRADLE=1 && python -m unittest discover -s tests
```

GitHub Actions (`.github/workflows/ci.yml`) гоняет тесты на Python 3.11/3.12
и отдельным джобом генерирует `mega`-пресет и собирает его через JDK 21 + Gradle.

---

## 🗂 Структура

```
modmason/
├─ desktop.py              # Tkinter desktop-приложение
├─ app.py                  # веб-сервер + JSON API
├─ mf.py                   # CLI
├─ ModMason Desktop.bat    # запуск desktop (консоль)
├─ ModMason Desktop.vbs    # тихий запуск desktop
├─ install_shortcut.ps1    # ярлык на рабочий стол
├─ assets/modmason.ico     # иконка
├─ web/index.html          # веб-интерфейс
├─ tests/test_generator.py # структурные тесты всех пресетов
├─ .github/workflows/ci.yml
└─ modmason/
   ├─ pngutil.py           # PNG-кодировщик + процедурные текстуры
   ├─ codegen.py           # пресеты: Java-код, модели, рецепты, лут, lang
   ├─ scaffold.py          # Gradle-каркас, wrapper, fabric.mod.json, иконка
   ├─ resources.py         # поиск templates (dev/PyInstaller)
   ├─ templates/wrapper/   # встроенный Gradle Wrapper 8.10.2
   └─ studio.py            # doctor, список модов, экспорт ассетов, сборка
```

---

## 🧩 Как это устроено

- `pngutil.py` пишет валидные PNG **без Pillow** (zlib + struct) и рисует пиксельные текстуры.
- `codegen.py` по пресету собирает **реально компилируемый** Java-код 1.21.1
  (сигнатуры сверены с эталонными модами) и все ресурсы.
- `scaffold.py` добавляет Gradle Wrapper из `modmason/templates/wrapper`
  (или из проекта-донора), `fabric.mod.json`, иконку и манифест.
- `studio.py` находит проекты по наличию `gradlew.bat`, мерджит `lang/*.json`,
  создаёт модели/blockstate/лут и запускает `gradlew build`.
- Desktop, веб и CLI делят одно ядро `modmason/`, поэтому результаты идентичны.

---

## ⚠️ Ограничения beta

- Пресеты покрывают частые случаи (меч, еда, жезл, броня, один базовый моб, блок);
  GUI-экраны, измерения, сетевые пакеты и сложные ИИ/анимации пока генерируются
  только как точки расширения — логику сложнее дописывать вручную.
- Текстуры мобов — это **развёртка 64×64 под классическую бипед-модель**; для кастомных
  моделей нужен Blockbench/GeckoLib.
- У брони генерируются предметные иконки; на модели игрока используются ванильные
  слои брони (материал зарегистрирован как собственный).
- Нет установщика и подписи кода; SmartScreen может предупреждать при первом запуске.
- Пути и лаунчеры ориентированы на Windows.

## 🗺 Roadmap

- [ ] Мастер **«Кастомный моб»**: генерация `EntityType` + сущности + рендерера + яйца.
- [ ] Мастер блока с функциональным классом (станция/портал/сундук).
- [ ] Экспорт проекта в zip и portable-сборка через PyInstaller.
- [ ] Установщик Inno Setup и (опционально) подпись.
- [ ] Шаблоны: GUI-экран, сетевой пакет, PersistentState, измерение.
- [ ] Больше пресетов текстур и мини-редактор с кисточкой.

---

## 📄 Лицензия

[MIT](LICENSE) © 2026 Andrei and ModMason Studio contributors.

Сгенерированные текстуры/звуки процедурные и могут свободно использоваться в ваших модах.
