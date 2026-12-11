import json
import random
import time
import tkinter as tk
from datetime import datetime
from pathlib import Path
from tkinter import messagebox, ttk


BACKGROUND = "#c18a51"
PARCHMENT = "#efd2a5"
PARCHMENT_LIGHT = "#fff0d4"
INK = "#402b1d"
MUTED_INK = "#755638"
PURPLE = "#63358a"
PURPLE_DARK = "#432455"
LAVENDER = "#d9b8ef"
GOLD = "#956039"


class SchulteApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Академия нежити — испытание Шульте")
        self.root.minsize(420, 520)
        self.root.configure(bg=BACKGROUND)

        self.style = ttk.Style(root)
        if "clam" in self.style.theme_names():
            self.style.theme_use("clam")
        self.style.configure(
            "Mystic.TCombobox",
            fieldbackground=PARCHMENT_LIGHT,
            background=PARCHMENT,
            foreground=INK,
            arrowcolor=PURPLE,
            padding=5,
        )
        self.style.configure(
            "Parchment.TFrame",
            background=PARCHMENT,
        )
        self.style.configure(
            "Mystic.Treeview",
            background=PARCHMENT_LIGHT,
            fieldbackground=PARCHMENT_LIGHT,
            foreground=INK,
            rowheight=30,
            font=("Georgia", 10),
        )
        self.style.configure(
            "Treeview.Heading",
            background="#e4c9a5",
            foreground=INK,
            font=("Georgia", 10, "bold"),
        )
        self.style.map(
            "Mystic.Treeview",
            background=[("selected", PURPLE)],
            foreground=[("selected", PARCHMENT_LIGHT)],
        )

        self.records_path = Path(__file__).with_name("schulte_records.json")
        self.records = self.load_records()
        self.size = tk.IntVar(value=5)
        self.next_number = 1
        self.started_at = None
        self.timer_job = None
        self.buttons = []

        self.container = tk.Frame(
            root,
            bg=PARCHMENT,
            padx=22,
            pady=18,
            highlightbackground=GOLD,
            highlightcolor=GOLD,
            highlightthickness=2,
        )
        self.container.pack(fill="both", expand=True, padx=14, pady=14)
        self.container.bind("<Configure>", self.resize_text)

        tk.Label(
            self.container,
            text="✦  АКАДЕМИЯ НЕЖИТИ  ✦",
            font=("Georgia", 9, "bold"),
            bg=PARCHMENT,
            fg=PURPLE,
        ).pack(pady=(0, 5))
        tk.Label(
            self.container,
            text="Испытание Шульте",
            font=("Georgia", 22, "bold"),
            bg=PARCHMENT,
            fg=INK,
        ).pack(pady=(0, 4))
        self.description = tk.Label(
            self.container,
            text="Найдите все числа по порядку и установите личный рекорд.",
            font=("Georgia", 10),
            bg=PARCHMENT,
            fg=MUTED_INK,
            wraplength=420,
        )
        self.description.pack(pady=(0, 16))

        controls = tk.Frame(self.container, bg=PARCHMENT)
        controls.pack(fill="x", pady=(0, 12))
        tk.Label(
            controls,
            text="Размер сетки:",
            font=("Georgia", 10, "bold"),
            bg=PARCHMENT,
            fg=INK,
        ).pack(side="left")
        size_picker = ttk.Combobox(
            controls,
            textvariable=self.size,
            values=(3, 4, 5, 6, 7),
            state="readonly",
            width=5,
            style="Mystic.TCombobox",
        )
        size_picker.pack(side="left", padx=(8, 0))
        size_picker.bind("<<ComboboxSelected>>", self.new_game)
        self.new_attempt_button = self.create_action_button(
            controls, "Новая попытка", self.new_game
        )
        self.create_action_button(
            controls, "Таблица результатов", self.show_records, primary=True
        ).pack(
            side="right", padx=(0, 8)
        )

        stats = tk.Frame(
            self.container,
            bg="#e4c9a5",
            padx=12,
            pady=10,
            highlightbackground="#cba879",
            highlightthickness=1,
        )
        stats.pack(fill="x", pady=(0, 10))
        self.next_label = tk.Label(
            stats,
            text="Следующее число: 1",
            font=("Georgia", 10, "bold"),
            bg="#e4c9a5",
            fg=INK,
        )
        self.next_label.pack(side="left")

        self.board = tk.Frame(
            self.container,
            bg=PURPLE_DARK,
            highlightbackground=GOLD,
            highlightthickness=2,
        )
        self.board.pack(fill="both", expand=True)
        self.board.bind("<Configure>", self.resize_board)

        self.footer = tk.Frame(
            self.container,
            bg="#e4c9a5",
            padx=12,
            pady=8,
            highlightbackground="#cba879",
            highlightthickness=1,
        )
        self.footer.pack(fill="x", pady=(10, 0))
        self.timer_label = tk.Label(
            self.footer,
            text="Время: 00:00",
            font=("Georgia", 12, "bold"),
            bg="#e4c9a5",
            fg=PURPLE_DARK,
        )
        self.timer_label.pack(side="left")
        self.message = tk.Label(
            self.footer,
            text="Найдите число 1, чтобы начать.",
            font=("Georgia", 10),
            bg="#e4c9a5",
            fg=MUTED_INK,
            wraplength=420,
        )
        self.message.pack(side="left", fill="x", expand=True, padx=(14, 0))

        self.new_game()

    @staticmethod
    def create_action_button(parent, text, command, primary=False):
        background = "#4b321f" if primary else "#684728"
        foreground = "#fff0d4"
        active_background = "#765332"
        return tk.Button(
            parent,
            text=text,
            command=command,
            font=("Georgia", 10, "bold"),
            bg=background,
            fg=foreground,
            activebackground=active_background,
            activeforeground=foreground,
            relief="flat",
            borderwidth=0,
            highlightthickness=1,
            highlightbackground="#98633b",
            padx=10,
            pady=7,
            cursor="hand2",
        )

    def load_records(self):
        try:
            with self.records_path.open(encoding="utf-8") as file:
                records = json.load(file)
            if not isinstance(records, list):
                raise ValueError("Ожидался список результатов.")
            for record in records:
                if (
                    not isinstance(record, dict)
                    or not isinstance(record.get("size"), int)
                    or record["size"] not in range(3, 8)
                    or not isinstance(record.get("seconds"), int)
                    or record["seconds"] < 0
                    or not isinstance(record.get("played_at"), str)
                ):
                    raise ValueError("В файле рекордов обнаружена некорректная запись.")
            return records
        except FileNotFoundError:
            return []
        except (OSError, json.JSONDecodeError, ValueError) as error:
            messagebox.showerror(
                "Не удалось прочитать рекорды",
                f"Файл рекордов не удалось прочитать:\n{error}",
                parent=self.root,
            )
            return []

    def save_record(self, seconds):
        self.records.append(
            {
                "size": self.size.get(),
                "seconds": seconds,
                "played_at": datetime.now().astimezone().isoformat(timespec="seconds"),
            }
        )
        self.records.sort(key=lambda record: (record["size"], record["seconds"]))
        counts = {}
        top_records = []
        for record in self.records:
            size = record["size"]
            counts[size] = counts.get(size, 0) + 1
            if counts[size] <= 10:
                top_records.append(record)
        self.records = top_records

        try:
            with self.records_path.open("w", encoding="utf-8") as file:
                json.dump(self.records, file, ensure_ascii=False, indent=2)
        except OSError as error:
            messagebox.showerror(
                "Не удалось сохранить результат",
                f"Результат сыгран, но рекорд не удалось сохранить:\n{error}",
                parent=self.root,
            )
            return False
        return True

    def new_game(self, _event=None):
        if self.timer_job is not None:
            self.root.after_cancel(self.timer_job)
            self.timer_job = None

        self.new_attempt_button.pack_forget()
        for widget in self.board.winfo_children():
            widget.destroy()

        self.next_number = 1
        self.started_at = None
        self.next_label.config(text="Следующее число: 1")
        self.timer_label.config(text="Время: 00:00")
        self.message.config(text="Найдите число 1, чтобы начать.", fg=MUTED_INK)

        size = self.size.get()
        numbers = list(range(1, size * size + 1))
        random.shuffle(numbers)
        self.buttons = []

        for index, number in enumerate(numbers):
            button = tk.Button(
                self.board,
                text=str(number),
                font=("Georgia", 12, "bold"),
                bg=PARCHMENT_LIGHT,
                fg=INK,
                activebackground=LAVENDER,
                activeforeground=PURPLE_DARK,
                relief="flat",
                borderwidth=0,
                highlightthickness=1,
                highlightbackground="#bd9b78",
                padx=0,
                pady=0,
                command=lambda value=number: self.choose_number(value),
            )
            self.buttons.append(button)

        self.resize_board()

    def resize_board(self, _event=None):
        width = self.board.winfo_width()
        height = self.board.winfo_height()
        if width <= 1 or height <= 1:
            return

        size = self.size.get()
        cell_width = width / size
        cell_height = height / size
        font_size = max(8, min(64, int(min(cell_width, cell_height) * 0.4)))
        for index, button in enumerate(self.buttons):
            row, column = divmod(index, size)
            left = column * width // size
            right = (column + 1) * width // size
            top = row * height // size
            bottom = (row + 1) * height // size
            button.place(
                x=left,
                y=top,
                width=right - left,
                height=bottom - top,
            )
            button.configure(font=("Georgia", font_size, "bold"))

    def resize_text(self, event):
        wraplength = max(200, event.width - 36)
        self.description.configure(wraplength=wraplength)
        self.message.configure(wraplength=max(140, event.width - 160))

    def choose_number(self, number):
        if number != self.next_number:
            self.message.config(
                text=f"Сейчас нужно найти число {self.next_number}.", fg="#922e53"
            )
            return

        if self.started_at is None:
            self.started_at = time.monotonic()
            self.update_timer()

        button = next(
            button for button in self.buttons if button["text"] == str(number)
        )
        button.config(
            state="disabled",
            disabledforeground=PURPLE,
            bg="#dfc5e8",
        )
        self.next_number += 1

        if self.next_number > len(self.buttons):
            if self.timer_job is not None:
                self.root.after_cancel(self.timer_job)
                self.timer_job = None
            elapsed = int(time.monotonic() - self.started_at)
            self.timer_label.config(text=f"Время: {self.format_time(elapsed)}")
            self.next_label.config(text="Все числа найдены!")
            saved = self.save_record(elapsed)
            result_message = f"Готово! Ваше время: {self.format_time(elapsed)}"
            if saved:
                result_message += " — результат добавлен в рекорды."
            self.message.config(text=result_message, fg=PURPLE)
            self.new_attempt_button.pack(side="right")
            return

        self.next_label.config(text=f"Следующее число: {self.next_number}")
        self.message.config(
            text=f"Отлично! Теперь найдите {self.next_number}.", fg=MUTED_INK
        )

    def update_timer(self):
        elapsed = int(time.monotonic() - self.started_at)
        self.timer_label.config(text=f"Время: {self.format_time(elapsed)}")
        self.timer_job = self.root.after(250, self.update_timer)

    def show_records(self):
        dialog = tk.Toplevel(self.root)
        dialog.title("Таблица результатов")
        dialog.minsize(420, 300)
        dialog.transient(self.root)
        dialog.configure(bg=BACKGROUND)

        frame = ttk.Frame(dialog, padding=12, style="Parchment.TFrame")
        frame.pack(fill="both", expand=True)
        tk.Label(
            frame,
            text="Таблица результатов",
            font=("Georgia", 18, "bold"),
            bg=PARCHMENT,
            fg=INK,
        ).pack(fill="x", pady=(0, 12))

        table_frame = ttk.Frame(frame, style="Parchment.TFrame")
        table_frame.pack(fill="both", expand=True)
        columns = ("rank", "size", "time", "date")
        table = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            height=12,
            style="Mystic.Treeview",
        )
        table.heading("rank", text="№")
        table.heading("size", text="Сетка")
        table.heading("time", text="Время")
        table.heading("date", text="Дата")
        table.column("rank", width=42, anchor="center", stretch=False)
        table.column("size", width=70, anchor="center", stretch=False)
        table.column("time", width=80, anchor="center", stretch=False)
        table.column("date", width=145, anchor="center")

        scrollbar = ttk.Scrollbar(
            table_frame, orient="vertical", command=table.yview
        )
        table.configure(yscrollcommand=scrollbar.set)
        table.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        records = sorted(
            self.records, key=lambda record: (record["size"], record["seconds"])
        )
        ranks = {}
        for record in records:
            size = record["size"]
            ranks[size] = ranks.get(size, 0) + 1
            played_at = datetime.fromisoformat(record["played_at"])
            table.insert(
                "",
                "end",
                values=(
                    ranks[size],
                    f'{size} × {size}',
                    self.format_time(record["seconds"]),
                    played_at.strftime("%d.%m.%Y %H:%M"),
                ),
            )
        if not records:
            table.insert("", "end", values=("-", "-", "Пока нет рекордов", "-"))

    @staticmethod
    def format_time(seconds):
        return f"{seconds // 60:02d}:{seconds % 60:02d}"


if __name__ == "__main__":
    window = tk.Tk()
    SchulteApp(window)
    window.mainloop()
