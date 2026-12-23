"""
Modern Dark-Theme Calculator Application using Python Tkinter.

Features:
- Basic arithmetic: +, -, ×, ÷, %
- Decimal numbers, Positive/Negative toggle (+/-)
- Clear All (AC) and Delete last character (DEL)
- Safe BODMAS/PEMDAS expression evaluation using Python's `ast` module (no eval())
- Error handling for division by zero and invalid expressions
- Full keyboard support (0-9, ., +, -, *, /, %, Enter, Backspace, Escape)
- Modern dark theme with custom rounded, responsive Canvas buttons
"""

import ast
import operator
import re
import tkinter as tk
from typing import Union

Number = Union[int, float]


# ---------------------------------------------------------------------------
# Safe Mathematical Expression Evaluator (NO unrestricted eval())
# ---------------------------------------------------------------------------

class SafeEvaluator:
    """Safely evaluates arithmetic expressions respecting BODMAS precedence."""

    # Allowed binary operators mapped to safe functions
    BINARY_OPS = {
        ast.Add: operator.add,
        ast.Sub: operator.sub,
        ast.Mult: operator.mul,
        ast.Div: operator.truediv,
    }

    # Allowed unary operators
    UNARY_OPS = {
        ast.UAdd: operator.pos,
        ast.USub: operator.neg,
    }

    @classmethod
    def evaluate(cls, expression: str) -> Number:
        """
        Parse and safely evaluate a mathematical expression string.

        Raises:
            ZeroDivisionError: When dividing by zero.
            ValueError: When the expression is empty or invalid.
        """
        # Replace display symbols with standard Python operators
        cleaned = (
            expression.replace("×", "*")
            .replace("÷", "/")
            .replace("−", "-")
            .strip()
        )

        if not cleaned:
            raise ValueError("Empty expression")

        # Convert percentage literals like "50%" into "(50/100)"
        cleaned = re.sub(r"(\d+(?:\.\d+)?)%", r"(\1/100)", cleaned)

        # Reject invalid characters before parsing
        if not re.fullmatch(r"[0-9+\-*/().\s]+", cleaned):
            raise ValueError("Invalid characters in expression")

        try:
            tree = ast.parse(cleaned, mode="eval")
        except SyntaxError as exc:
            raise ValueError("Invalid expression syntax") from exc

        return cls._eval_node(tree.body)

    @classmethod
    def _eval_node(cls, node: ast.AST) -> Number:
        """Recursively evaluate allowed AST nodes."""
        if isinstance(node, ast.Constant):
            # Only allow int and float (exclude bool, which is a subclass of int)
            if isinstance(node.value, bool) or not isinstance(node.value, (int, float)):
                raise ValueError("Invalid numeric constant")
            return node.value

        if isinstance(node, ast.BinOp) and type(node.op) in cls.BINARY_OPS:
            left = cls._eval_node(node.left)
            right = cls._eval_node(node.right)
            if isinstance(node.op, ast.Div) and right == 0:
                raise ZeroDivisionError("Cannot divide by zero")
            return cls.BINARY_OPS[type(node.op)](left, right)

        if isinstance(node, ast.UnaryOp) and type(node.op) in cls.UNARY_OPS:
            operand = cls._eval_node(node.operand)
            return cls.UNARY_OPS[type(node.op)](operand)

        raise ValueError("Unsupported operation")


# ---------------------------------------------------------------------------
# Custom Rounded Button Widget
# ---------------------------------------------------------------------------

class RoundedButton(tk.Canvas):
    """A responsive rounded-rectangle button rendered on a Tkinter Canvas."""

    def __init__(
        self,
        parent: tk.Widget,
        text: str,
        command,
        bg_color: str = "#333333",
        hover_color: str = "#4A4A4A",
        press_color: str = "#5C5C5C",
        fg_color: str = "#FFFFFF",
        canvas_bg: str = "#000000",
        font: tuple = ("Segoe UI", 18, "bold"),
        corner_radius: int = 28,
        **kwargs,
    ):
        super().__init__(
            parent,
            bg=canvas_bg,
            highlightthickness=0,
            bd=0,
            cursor="hand2",
            **kwargs,
        )
        self.text = text
        self.command = command
        self.bg_color = bg_color
        self.hover_color = hover_color
        self.press_color = press_color
        self.fg_color = fg_color
        self.font = font
        self.corner_radius = corner_radius
        self._current_color = bg_color

        # Bind resize and mouse interaction events
        self.bind("<Configure>", self._on_resize)
        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)
        self.bind("<ButtonPress-1>", self._on_press)
        self.bind("<ButtonRelease-1>", self._on_release)

    def _draw_rounded_rect(self, width: int, height: int, radius: int, color: str):
        """Draw a smooth rounded rectangle covering the canvas."""
        self.delete("all")
        pad = 2
        x1, y1 = pad, pad
        x2, y2 = max(pad + 1, width - pad), max(pad + 1, height - pad)
        r = min(radius, (x2 - x1) // 2, (y2 - y1) // 2)

        points = [
            x1 + r, y1,
            x2 - r, y1,
            x2, y1,
            x2, y1 + r,
            x2, y2 - r,
            x2, y2,
            x2 - r, y2,
            x1 + r, y2,
            x1, y2,
            x1, y2 - r,
            x1, y1 + r,
            x1, y1,
        ]
        self.create_polygon(points, smooth=True, fill=color, outline="")
        self.create_text(
            width / 2,
            height / 2,
            text=self.text,
            fill=self.fg_color,
            font=self.font,
        )

    def _on_resize(self, event):
        self._draw_rounded_rect(
            event.width, event.height, self.corner_radius, self._current_color
        )

    def _on_enter(self, _event):
        self._current_color = self.hover_color
        self._draw_rounded_rect(
            self.winfo_width(), self.winfo_height(), self.corner_radius, self._current_color
        )

    def _on_leave(self, _event):
        self._current_color = self.bg_color
        self._draw_rounded_rect(
            self.winfo_width(), self.winfo_height(), self.corner_radius, self._current_color
        )

    def _on_press(self, _event):
        self._current_color = self.press_color
        self._draw_rounded_rect(
            self.winfo_width(), self.winfo_height(), self.corner_radius, self._current_color
        )

    def _on_release(self, event):
        # Trigger command only if released inside the button bounds
        inside = 0 <= event.x <= self.winfo_width() and 0 <= event.y <= self.winfo_height()
        self._current_color = self.hover_color if inside else self.bg_color
        self._draw_rounded_rect(
            self.winfo_width(), self.winfo_height(), self.corner_radius, self._current_color
        )
        if inside and callable(self.command):
            self.command()


# ---------------------------------------------------------------------------
# Main Calculator Application
# ---------------------------------------------------------------------------

class CalculatorApp:
    """Modern dark-theme GUI calculator powered by Tkinter."""

    # Color palette
    BG_DARK = "#000000"
    DISPLAY_BG = "#000000"
    EXPR_FG = "#8E8E93"
    RESULT_FG = "#FFFFFF"
    ERROR_FG = "#FF453A"

    NUM_COLORS = ("#333333", "#4A4A4A", "#5C5C5C", "#FFFFFF")
    FUNC_COLORS = ("#A5A5A5", "#BDBDBD", "#D4D4D4", "#000000")
    OP_COLORS = ("#FF9F0A", "#FFB340", "#CC7F08", "#FFFFFF")

    OPERATORS = {"+", "-", "×", "÷"}

    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Modern Calculator")
        self.root.geometry("380x600")
        self.root.minsize(320, 480)
        self.root.configure(bg=self.BG_DARK)

        # Calculator state
        self.expression = ""
        self.result_displayed = False
        self.error_state = False

        self._build_display()
        self._build_buttons()
        self._bind_keyboard()

    def _build_display(self):
        """Create the top expression and result display area."""
        display_frame = tk.Frame(self.root, bg=self.DISPLAY_BG, padx=20, pady=18)
        display_frame.pack(fill=tk.X, side=tk.TOP)

        # Secondary line showing the entered expression
        self.expr_var = tk.StringVar(value="")
        self.expr_label = tk.Label(
            display_frame,
            textvariable=self.expr_var,
            bg=self.DISPLAY_BG,
            fg=self.EXPR_FG,
            font=("Segoe UI", 16),
            anchor="e",
            justify="right",
        )
        self.expr_label.pack(fill=tk.X, pady=(10, 4))

        # Primary large display showing current input or calculated result
        self.display_var = tk.StringVar(value="0")
        self.display_label = tk.Label(
            display_frame,
            textvariable=self.display_var,
            bg=self.DISPLAY_BG,
            fg=self.RESULT_FG,
            font=("Segoe UI", 42, "bold"),
            anchor="e",
            justify="right",
        )
        self.display_label.pack(fill=tk.X, pady=(0, 8))

    def _build_buttons(self):
        """Create the responsive 5×4 grid of modern rounded buttons."""
        btn_frame = tk.Frame(self.root, bg=self.BG_DARK, padx=12, pady=12)
        btn_frame.pack(fill=tk.BOTH, expand=True)

        # Button definitions: (label, row, col, color_scheme, command)
        layout = [
            # Row 0: Function buttons + Division
            ("AC",  0, 0, self.FUNC_COLORS, self.clear_all),
            ("DEL", 0, 1, self.FUNC_COLORS, self.delete_last),
            ("%",   0, 2, self.FUNC_COLORS, self.apply_percent),
            ("÷",   0, 3, self.OP_COLORS,   lambda: self.append_operator("÷")),
            # Row 1
            ("7",   1, 0, self.NUM_COLORS,  lambda: self.append_digit("7")),
            ("8",   1, 1, self.NUM_COLORS,  lambda: self.append_digit("8")),
            ("9",   1, 2, self.NUM_COLORS,  lambda: self.append_digit("9")),
            ("×",   1, 3, self.OP_COLORS,   lambda: self.append_operator("×")),
            # Row 2
            ("4",   2, 0, self.NUM_COLORS,  lambda: self.append_digit("4")),
            ("5",   2, 1, self.NUM_COLORS,  lambda: self.append_digit("5")),
            ("6",   2, 2, self.NUM_COLORS,  lambda: self.append_digit("6")),
            ("-",   2, 3, self.OP_COLORS,   lambda: self.append_operator("-")),
            # Row 3
            ("1",   3, 0, self.NUM_COLORS,  lambda: self.append_digit("1")),
            ("2",   3, 1, self.NUM_COLORS,  lambda: self.append_digit("2")),
            ("3",   3, 2, self.NUM_COLORS,  lambda: self.append_digit("3")),
            ("+",   3, 3, self.OP_COLORS,   lambda: self.append_operator("+")),
            # Row 4
            ("+/-", 4, 0, self.NUM_COLORS,  self.toggle_sign),
            ("0",   4, 1, self.NUM_COLORS,  lambda: self.append_digit("0")),
            (".",   4, 2, self.NUM_COLORS,  self.append_decimal),
            ("=",   4, 3, self.OP_COLORS,   self.calculate),
        ]

        # Make all rows and columns expand evenly when resized
        for r in range(5):
            btn_frame.grid_rowconfigure(r, weight=1, uniform="row")
        for c in range(4):
            btn_frame.grid_columnconfigure(c, weight=1, uniform="col")

        for label, row, col, colors, cmd in layout:
            bg, hover, press, fg = colors
            button = RoundedButton(
                btn_frame,
                text=label,
                command=cmd,
                bg_color=bg,
                hover_color=hover,
                press_color=press,
                fg_color=fg,
                canvas_bg=self.BG_DARK,
                font=("Segoe UI", 18, "bold"),
                corner_radius=32,
            )
            button.grid(row=row, column=col, sticky="nsew", padx=5, pady=5)

    def _bind_keyboard(self):
        """Bind physical keyboard keys to calculator actions."""
        self.root.bind("<Key>", self._handle_keypress)
        self.root.bind("<Return>", lambda _e: self.calculate())
        self.root.bind("<KP_Enter>", lambda _e: self.calculate())
        self.root.bind("<BackSpace>", lambda _e: self.delete_last())
        self.root.bind("<Escape>", lambda _e: self.clear_all())

    def _handle_keypress(self, event):
        """Route typed keyboard characters to calculator methods."""
        char = event.char
        if not char:
            return
        if char.isdigit():
            self.append_digit(char)
        elif char == ".":
            self.append_decimal()
        elif char == "+":
            self.append_operator("+")
        elif char == "-":
            self.append_operator("-")
        elif char == "*":
            self.append_operator("×")
        elif char == "/":
            self.append_operator("÷")
        elif char == "%":
            self.apply_percent()
        elif char in ("(", ")"):
            self._append_paren(char)
        elif char == "=":
            self.calculate()

    # -----------------------------------------------------------------------
    # Display Helpers
    # -----------------------------------------------------------------------

    def _update_display(self, text: str, is_error: bool = False):
        """Update main display text and dynamically scale font size if long."""
        self.display_label.configure(fg=self.ERROR_FG if is_error else self.RESULT_FG)
        length = len(text)
        if is_error or length > 16:
            font_size = 20
        elif length > 12:
            font_size = 28
        elif length > 9:
            font_size = 34
        else:
            font_size = 42
        self.display_label.configure(font=("Segoe UI", font_size, "bold"))
        self.display_var.set(text)

    @staticmethod
    def _format_number(value: Number) -> str:
        """Format numbers cleanly (strip trailing .0 and avoid float noise)."""
        if isinstance(value, float):
            if value.is_integer():
                return str(int(value))
            # Round slightly to eliminate artifacts like 0.30000000000000004
            rounded = round(value, 10)
            return f"{rounded:g}"
        return str(value)

    def _reset_if_error(self):
        """Clear previous error before accepting new input."""
        if self.error_state:
            self.expression = ""
            self.expr_var.set("")
            self.error_state = False

    # -----------------------------------------------------------------------
    # Calculator Actions
    # -----------------------------------------------------------------------

    def append_digit(self, digit: str):
        """Append a digit (0-9) to the current expression."""
        self._reset_if_error()
        if self.result_displayed:
            # Start a fresh calculation when typing a digit after "="
            self.expression = ""
            self.expr_var.set("")
            self.result_displayed = False

        self.expression += digit
        self._update_display(self.expression)

    def append_decimal(self):
        """Append a decimal point, preventing multiple decimals in one number."""
        self._reset_if_error()
        if self.result_displayed:
            self.expression = "0"
            self.expr_var.set("")
            self.result_displayed = False

        # Inspect the last number segment after any operator
        last_segment = re.split(r"[+\-×÷()]", self.expression)[-1]
        if "." in last_segment:
            return
        if not last_segment:
            self.expression += "0."
        else:
            self.expression += "."
        self._update_display(self.expression)

    def append_operator(self, op: str):
        """Append an arithmetic operator (+, -, ×, ÷)."""
        self._reset_if_error()
        self.result_displayed = False

        if not self.expression:
            if op == "-":
                # Allow starting with a negative sign
                self.expression = "-"
                self._update_display(self.expression)
            return

        # Replace trailing operator if another operator is pressed
        if self.expression[-1] in self.OPERATORS:
            self.expression = self.expression[:-1] + op
        else:
            self.expression += op
        self._update_display(self.expression)

    def _append_paren(self, paren: str):
        """Allow keyboard entry of parentheses for grouped BODMAS expressions."""
        self._reset_if_error()
        if self.result_displayed:
            self.expression = ""
            self.expr_var.set("")
            self.result_displayed = False
        self.expression += paren
        self._update_display(self.expression)

    def clear_all(self):
        """Clear the entire expression and reset the display (AC)."""
        self.expression = ""
        self.result_displayed = False
        self.error_state = False
        self.expr_var.set("")
        self._update_display("0")

    def delete_last(self):
        """Delete the last character from the expression (DEL)."""
        if self.error_state:
            self.clear_all()
            return
        if self.result_displayed:
            self.result_displayed = False

        self.expression = self.expression[:-1]
        self._update_display(self.expression if self.expression else "0")

    def toggle_sign(self):
        """Toggle the sign (+/-) of the current/last number in the expression."""
        self._reset_if_error()
        if not self.expression:
            return

        self.result_displayed = False
        # Match the trailing number with optional preceding unary minus
        match = re.search(r"(-?\d+(?:\.\d+)?)$", self.expression)
        if not match:
            return

        start, end = match.span()
        number = match.group(1)

        if number.startswith("-"):
            # If preceded by a digit or closing paren, treat '-' as binary subtraction
            if start > 0 and (self.expression[start - 1].isdigit() or self.expression[start - 1] == ")"):
                self.expression = self.expression[:start] + "+" + number[1:]
            else:
                self.expression = self.expression[:start] + number[1:]
        else:
            self.expression = self.expression[:start] + "-" + number

        self._update_display(self.expression)

    def apply_percent(self):
        """Convert the last number in the expression into a percentage (/ 100)."""
        self._reset_if_error()
        if not self.expression:
            return

        match = re.search(r"(\d+(?:\.\d+)?)$", self.expression)
        if not match:
            return

        start, _ = match.span()
        value = float(match.group(1)) / 100
        self.expression = self.expression[:start] + self._format_number(value)
        self.result_displayed = False
        self._update_display(self.expression)

    def calculate(self):
        """Safely evaluate the current expression and display the result."""
        if not self.expression or self.error_state:
            return

        try:
            result = SafeEvaluator.evaluate(self.expression)
            formatted = self._format_number(result)
            self.expr_var.set(f"{self.expression} =")
            self.expression = formatted
            self.result_displayed = True
            self.error_state = False
            self._update_display(formatted)
        except ZeroDivisionError:
            self.expr_var.set(self.expression)
            self.expression = ""
            self.error_state = True
            self.result_displayed = False
            self._update_display("Cannot divide by zero", is_error=True)
        except ValueError:
            self.expr_var.set(self.expression)
            self.expression = ""
            self.error_state = True
            self.result_displayed = False
            self._update_display("Invalid expression", is_error=True)


def main():
    """Launch the calculator application."""
    root = tk.Tk()
    CalculatorApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
