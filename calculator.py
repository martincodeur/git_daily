import tkinter as tk


class Calculator:
    def __init__(self, root):
        self.root = root
        self.root.title("Calculatrice")
        self.root.resizable(False, False)
        self.root.configure(bg="#2b2b2b")

        self.expression = ""
        self.display_var = tk.StringVar(value="0")

        self._build_display()
        self._build_buttons()

    def _build_display(self):
        frame = tk.Frame(self.root, bg="#2b2b2b", pady=10, padx=10)
        frame.pack(fill="x")

        self.expr_label = tk.Label(
            frame,
            text="",
            anchor="e",
            font=("Helvetica", 12),
            bg="#2b2b2b",
            fg="#888888",
        )
        self.expr_label.pack(fill="x")

        entry = tk.Label(
            frame,
            textvariable=self.display_var,
            anchor="e",
            font=("Helvetica", 32, "bold"),
            bg="#2b2b2b",
            fg="white",
        )
        entry.pack(fill="x")

    def _build_buttons(self):
        frame = tk.Frame(self.root, bg="#2b2b2b", padx=10, pady=5)
        frame.pack()

        buttons = [
            ["C", "±", "%", "÷"],
            ["7", "8", "9", "×"],
            ["4", "5", "6", "−"],
            ["1", "2", "3", "+"],
            ["0", ".", "="],
        ]

        for row_idx, row in enumerate(buttons):
            for col_idx, label in enumerate(row):
                colspan = 2 if label == "0" else 1
                btn = self._make_button(frame, label)
                btn.grid(
                    row=row_idx,
                    column=col_idx,
                    columnspan=colspan,
                    sticky="nsew",
                    padx=4,
                    pady=4,
                    ipadx=10,
                    ipady=18,
                )

        for i in range(4):
            frame.columnconfigure(i, weight=1)

    def _make_button(self, parent, label):
        if label in ("÷", "×", "−", "+", "="):
            bg, fg = "#f5a623", "white"
        elif label in ("C", "±", "%"):
            bg, fg = "#a5a5a5", "black"
        else:
            bg, fg = "#3d3d3d", "white"

        cmd = lambda l=label: self._on_button(l)
        btn = tk.Button(
            parent,
            text=label,
            font=("Helvetica", 18, "bold"),
            bg=bg,
            fg=fg,
            activebackground=self._lighten(bg),
            activeforeground=fg,
            relief="flat",
            cursor="hand2",
            command=cmd,
        )
        return btn

    @staticmethod
    def _lighten(hex_color):
        r = min(255, int(hex_color[1:3], 16) + 30)
        g = min(255, int(hex_color[3:5], 16) + 30)
        b = min(255, int(hex_color[5:7], 16) + 30)
        return f"#{r:02x}{g:02x}{b:02x}"

    def _on_button(self, label):
        if label == "C":
            self.expression = ""
            self.display_var.set("0")
            self.expr_label.config(text="")

        elif label == "±":
            if self.display_var.get() not in ("0", "Error"):
                current = self.display_var.get()
                if current.startswith("-"):
                    self.display_var.set(current[1:])
                else:
                    self.display_var.set("-" + current)

        elif label == "%":
            try:
                val = float(self.display_var.get()) / 100
                self.display_var.set(self._fmt(val))
                self.expression = str(val)
            except ValueError:
                self.display_var.set("Error")
                self.expression = ""

        elif label == "=":
            self._calculate()

        elif label in ("÷", "×", "−", "+"):
            op_map = {"÷": "/", "×": "*", "−": "-", "+": "+"}
            self.expression += self.display_var.get() + op_map[label]
            self.expr_label.config(text=self.expression)
            self.display_var.set("0")

        elif label == ".":
            current = self.display_var.get()
            if "." not in current:
                self.display_var.set(current + ".")

        else:
            current = self.display_var.get()
            if current == "0":
                self.display_var.set(label)
            else:
                self.display_var.set(current + label)

    def _calculate(self):
        try:
            full_expr = self.expression + self.display_var.get()
            self.expr_label.config(text=full_expr + "=")
            result = eval(full_expr)
            self.display_var.set(self._fmt(result))
            self.expression = ""
        except Exception:
            self.display_var.set("Error")
            self.expression = ""

    @staticmethod
    def _fmt(value):
        if isinstance(value, float) and value.is_integer():
            return str(int(value))
        return str(value)


if __name__ == "__main__":
    root = tk.Tk()
    Calculator(root)
    root.mainloop()
