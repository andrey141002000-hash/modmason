# 🛠 ModMason Studio

**Создавай текстуры и готовый каркас Fabric-мода для Minecraft 1.21.1 — без ручной рутины.**

[![Download for Windows](https://img.shields.io/badge/%E2%AC%87%20Download-Windows%20.zip-0078D4?style=for-the-badge&logo=windows&logoColor=white)](https://github.com/andrey141002000-hash/modmason/releases/download/v0.1.1-beta/ModMasonStudio-0.1.1-beta-windows.zip)
[![Release](https://img.shields.io/github/v/release/andrey141002000-hash/modmason?include_prereleases&label=latest)](https://github.com/andrey141002000-hash/modmason/releases/latest)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

> **Windows (готовый exe, Python не нужен):**
> 1. Скачай [`ModMasonStudio-0.1.1-beta-windows.zip`](https://github.com/andrey141002000-hash/modmason/releases/download/v0.1.1-beta/ModMasonStudio-0.1.1-beta-windows.zip)
> 2. Распакуй архив
> 3. Запусти `ModMasonStudio.exe`
>
> Если Windows SmartScreen предупреждает (подписи пока нет): нажми **Подробнее → Всё равно запустить**.

ModMason Studio — это настольное приложение (Tkinter) + веб-интерфейс + CLI на одном ядре.
Оно автоматизирует самую повторяющуюся часть моддинга: генерацию текстур, моделей,
blockstate, локализации, лут-таблиц, скаффолд нового Fabric-проекта и запуск сборки Gradle.

> Статус: **0.1.1-beta**. Инструмент уже рабочий и им можно пользоваться, но генерация
> Java-логики пока минимальна (каркас предмета/блока). Сложные мобы/GUI/измерения
> генерируются как ассеты, а логика дописывается вручную.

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
- **Скаффолд нового мода 1.21.1**: Gradle-обёртка, `fabric.mod.json`, главный класс
  с предметом, блоком и креативной вкладкой, текстуры, модели, лут.
- **Сборка из UI**: потоковый лог `gradlew build`, статус и путь к `build/libs/*.jar`.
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

1. Вкладка **«Окружение»** — проверь Java и найденные Fabric-проекты.
2. **«Новый мод»** — задай ID/название/пакет и цвета → **Создать проект**.
3. **«Текстуры»** — выбери проект, тип (предмет/блок/моб), имя и цвета → **Создать в моде**.
   Файлы сразу попадут в `src/main/resources/assets/<modid>/...`.
4. **«Сборка»** — выбери проект → **Собрать** → дождись `BUILD SUCCESSFUL` и забери jar из `build/libs`.

---

## 🖥 CLI

```bash
python mf.py doctor
python mf.py list
python mf.py texture <путь_к_моду> item  my_gem   --primary "#7c5cff"
python mf.py texture <путь_к_моду> block my_ore   --primary "#37d0c0"
python mf.py texture <путь_к_моду> mob   boss     --primary "#608450" --eye "#ff5050"
python mf.py scaffold <папка> mymod "My Mod" com.mymod
python mf.py build <путь_к_моду>
python mf.py serve
```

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
└─ modmason/
   ├─ pngutil.py           # PNG-кодировщик + процедурные текстуры
   ├─ scaffold.py          # генерация Fabric-проекта
   └─ studio.py            # doctor, список модов, экспорт ассетов, сборка
```

---

## 🧩 Как это устроено

- `pngutil.py` пишет валидные PNG **без Pillow** (zlib + struct) и рисует пиксельные текстуры.
- `scaffold.py` генерирует минимальный, но **реально собираемый** Fabric 1.21.1 мод
  (Gradle Wrapper копируется из существующего проекта или добавляется вручную).
- `studio.py` находит проекты по наличию `gradlew.bat`, мерджит `lang/*.json`,
  создаёт модели/blockstate/лут и запускает `gradlew build`.
- Desktop и веб делят одно ядро `modmason/`, поэтому результаты идентичны.

---

## ⚠️ Ограничения beta

- Скаффолд создаёт **предмет + блок + креативную вкладку**; генерация мобов/сущностей,
  GUI, измерений и сетевых пакетов пока не автоматизирована.
- Текстуры мобов — это **развёртка 64×64 под классическую бипед-модель**; для кастомных
  моделей нужен Blockbench/GeckoLib.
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
