```markdown
# 📸 Скриншотер / Screenshoter

Простой скриншотер с горячими клавишами и выделением области.

Simple screenshot tool with hotkeys and area selection.

---

## 🚀 Быстрый старт / Quick Start

### Установка / Installation

```bash
pip install pyautogui pillow pynput
```

### Запуск / Run

```bash
python main.py
```

### Использование / Usage

- Нажми **`** (тильда/ё) для захвата области
- Или используй кнопки в интерфейсе
- Скриншоты сохраняются в папку `screenshots/`

Press **`** (tilde) to capture area, or use UI buttons. Screenshots saved to `screenshots/` folder.

---

## 📦 Структура / Structure

```
screenshoter/
├── main.py          # Основной код / Main code
├── icons/           # Иконки / Icons
│   └── icon.ico
└── screenshots/     # Скриншоты / Screenshots
```

---

## 🔨 Сборка в EXE / Build to EXE

### Русский

1. Установи PyInstaller:
```bash
pip install pyinstaller
```

2. Собери исполняемый файл:
```bash
pyinstaller --onefile --windowed --icon=icons/icon.ico --add-data "icons;icons" main.py
```

3. Готовый файл будет в папке `dist/main.exe`

### English

1. Install PyInstaller:
```bash
pip install pyinstaller
```

2. Build executable:
```bash
pyinstaller --onefile --windowed --icon=icons/icon.ico --add-data "icons;icons" main.py
```

3. Find `dist/main.exe`

### 中文

1. 安装 PyInstaller:
```bash
pip install pyinstaller
```

2. 构建可执行文件:
```bash
pyinstaller --onefile --windowed --icon=icons/icon.ico --add-data "icons;icons" main.py
```

3. 在 `dist/main.exe` 找到文件