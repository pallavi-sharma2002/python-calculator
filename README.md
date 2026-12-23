# Python Calculator

A modern, dark-theme calculator application built with **Python 3** and **Tkinter**.

## Features

- **Basic Arithmetic:** Addition (`+`), subtraction (`-`), multiplication (`×`), division (`÷`), and percentage (`%`)
- **Editing Controls:** Decimal numbers (`.`), positive/negative toggle (`+/-`), Clear All (`AC`), and Delete last character (`DEL`)
- **Safe Expression Evaluation:** Uses Python's `ast` module with an allow-list of operations (no unrestricted `eval()`)
- **BODMAS Precedence:** Evaluates multi-operator expressions and parentheses accurately
- **Error Handling:** Gracefully displays messages for division by zero and invalid expressions
- **Modern Dark UI:** Black background, large dynamic display, and custom rounded responsive buttons
- **Keyboard Support:** Full support for digits, operators, `%`, `(`, `)`, `Enter`/`=`, `Backspace`, and `Escape`

## Requirements

- Python 3.x (Tkinter is included with the standard Python installer on Windows and macOS)

On Debian/Ubuntu Linux, install Tkinter if needed:
```bash
sudo apt update && sudo apt install python3 python3-tk
```

## How to Run

1. Clone this repository:
   ```bash
   git clone https://github.com/pallavi-sharma2002/python-calculator.git
   cd python-calculator
   ```
2. Run the calculator:
   ```bash
   python calculator.py
   ```
   *(On some systems, use `python3 calculator.py` or `py calculator.py`.)*

## Keyboard Shortcuts

| Key | Action |
| :--- | :--- |
| `0`–`9`, `.` | Enter digits and decimal point |
| `+`, `-`, `*`, `/` | Enter operators |
| `%` | Convert last number to percentage |
| `(`, `)` | Group expressions |
| `Enter` or `=` | Calculate result |
| `Backspace` | Delete last character (`DEL`) |
| `Escape` | Clear all (`AC`) |
