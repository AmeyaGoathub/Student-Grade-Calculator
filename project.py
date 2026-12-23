import math
import random
import tkinter as tk
from tkinter import messagebox

COLORS = [
    "#10b981",
    "#3b82f6",
    "#8b5cf6",
    "#ec4899",
    "#06b6d4",
    "#f59e0b",
    "#22c55e",
    "#f43f5e",
]

NEON_TEXT = [
    "#38bdf8",
    "#818cf8",
    "#c084fc",
    "#f472b6",
    "#fb7185",
    "#fbbf24",
    "#34d399",
    "#22d3ee",
]

GRADE_STYLES = {
    "A+": ("#22c55e", "#facc15", "#4ade80", "Excellent"),
    "A": ("#10b981", "#34d399", "#22d3ee", "Very Good"),
    "B": ("#3b82f6", "#60a5fa", "#a78bfa", "Good"),
    "C": ("#f59e0b", "#fbbf24", "#fde047", "Average"),
    "D": ("#f97316", "#fb923c", "#fdba74", "Below Average"),
    "F": ("#ef4444", "#f87171", "#fca5a5", "Needs Improvement"),
}

BG = "#070b18"
PANEL = "#11192e"
CARD = "#162038"
BORDER = "#2a3b63"
TEXT = "#f8fafc"
MUTED = "#94a3b8"


def calculate_grade(avg):
    if avg >= 90:
        return "A+"
    elif avg >= 80:
        return "A"
    elif avg >= 70:
        return "B"
    elif avg >= 60:
        return "C"
    elif avg >= 50:
        return "D"
    return "F"


class GradeCalculatorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Student Grade Calculator")
        self.root.geometry("1020x690")
        self.root.minsize(940, 640)
        self.root.configure(bg=BG)

        self.anim_job = None
        self.sparkle_job = None
        self.ambient_tick = 0
        self.pulse_active = False
        self.badge_colors = (BORDER, MUTED, MUTED)

        self.current_avg = 0.0
        self.target_avg = 0.0
        self.current_pcts = []
        self.target_pcts = []
        self.particles = []
        self.rows = []
        self.bar_items = []
        self.bar_dots = []
        self.bar_labels = []
        self.title_letters = []
        self.halo_arcs = []

        self.build_ui()
        for _ in range(5):
            self.add_subject_row()
        self.ambient_loop()

    def build_ui(self):
        header = tk.Frame(self.root, bg=BG)
        header.pack(fill="x", pady=(12, 6))

        self.title_canvas = tk.Canvas(
            header, width=680, height=50, bg=BG, highlightthickness=0
        )
        self.title_canvas.pack()

        title_text = "STUDENT GRADE CALCULATOR"
        start_x = 340 - (len(title_text) * 21) / 2
        for i, ch in enumerate(title_text):
            tid = self.title_canvas.create_text(
                start_x + i * 21,
                26,
                text=ch,
                font=("Segoe UI", 21, "bold"),
                fill=NEON_TEXT[i % len(NEON_TEXT)],
            )
            self.title_letters.append((tid, start_x + i * 21))

        self.subtitle_lbl = tk.Label(
            header,
            text="Add or remove subjects • Custom marks & max marks • Blank rows skipped",
            font=("Segoe UI", 10, "bold"),
            fg="#7dd3fc",
            bg=BG,
        )
        self.subtitle_lbl.pack(pady=(0, 4))

        main = tk.Frame(self.root, bg=BG)
        main.pack(fill="both", expand=True, padx=24, pady=4)

        left = tk.Frame(main, bg=BG, width=405)
        left.pack(side="left", fill="y", padx=(0, 16))
        left.pack_propagate(False)

        list_wrap = tk.Frame(left, bg=BG)
        list_wrap.pack(fill="both", expand=True)

        self.left_canvas = tk.Canvas(list_wrap, bg=BG, highlightthickness=0)
        self.left_scroll = tk.Scrollbar(
            list_wrap, orient="vertical", command=self.left_canvas.yview
        )
        self.rows_frame = tk.Frame(self.left_canvas, bg=BG)

        self.rows_frame.bind(
            "<Configure>",
            lambda e: self.left_canvas.configure(
                scrollregion=self.left_canvas.bbox("all")
            ),
        )
        self.rows_window = self.left_canvas.create_window(
            (0, 0), window=self.rows_frame, anchor="nw"
        )
        self.left_canvas.bind(
            "<Configure>",
            lambda e: self.left_canvas.itemconfig(
                self.rows_window, width=e.width
            ),
        )
        self.left_canvas.configure(yscrollcommand=self.left_scroll.set)

        self.left_canvas.pack(side="left", fill="both", expand=True)
        self.left_scroll.pack(side="right", fill="y")

        self.add_btn = tk.Button(
            left,
            text="+ Add Subject",
            command=self.add_subject_row,
            font=("Segoe UI", 10, "bold"),
            bg="#172554",
            fg="#38bdf8",
            activebackground="#1e3a8a",
            activeforeground="#e0f2fe",
            relief="flat",
            pady=9,
            cursor="hand2",
            highlightbackground="#38bdf8",
            highlightthickness=2,
        )
        self.add_btn.pack(fill="x", pady=(8, 2))
        self.add_btn.bind(
            "<Enter>",
            lambda e: self.add_btn.config(
                bg="#1e3a8a", fg="#e0f2fe", highlightbackground="#7dd3fc"
            ),
        )
        self.add_btn.bind(
            "<Leave>",
            lambda e: self.add_btn.config(
                bg="#172554", fg="#38bdf8", highlightbackground="#38bdf8"
            ),
        )

        right = tk.Frame(
            main,
            bg=PANEL,
            highlightbackground=BORDER,
            highlightthickness=2,
            padx=20,
            pady=14,
        )
        right.pack(side="right", fill="both", expand=True)

        self.panel_title = tk.Label(
            right,
            text="Performance & Grade Analysis",
            font=("Segoe UI", 13, "bold"),
            fg="#e2e8f0",
            bg=PANEL,
            anchor="w",
        )
        self.panel_title.pack(fill="x", pady=(0, 8))

        content = tk.Frame(right, bg=PANEL)
        content.pack(fill="both", expand=True)

        self.gauge = tk.Canvas(
            content, width=228, height=228, bg=PANEL, highlightthickness=0
        )
        self.gauge.pack(side="left", padx=(0, 12), pady=4)

        for i in range(6):
            arc = self.gauge.create_arc(
                8,
                8,
                220,
                220,
                start=i * 60,
                extent=36,
                style="arc",
                outline=NEON_TEXT[i % len(NEON_TEXT)],
                width=3,
            )
            self.halo_arcs.append(arc)

        self.gauge.create_oval(24, 24, 204, 204, outline="#1e293b", width=16)
        self.arc = self.gauge.create_arc(
            24,
            24,
            204,
            204,
            start=90,
            extent=0,
            style="arc",
            outline="#10b981",
            width=16,
        )
        self.avg_text = self.gauge.create_text(
            114,
            104,
            text="0.00%",
            font=("Segoe UI", 22, "bold"),
            fill="#f8fafc",
        )
        self.gauge.create_text(
            114,
            135,
            text="OVERALL PERCENT",
            font=("Segoe UI", 8, "bold"),
            fill="#7dd3fc",
        )

        side_panel = tk.Frame(content, bg=PANEL)
        side_panel.pack(side="right", fill="both", expand=True)

        self.badge_canvas = tk.Canvas(
            side_panel,
            width=265,
            height=96,
            bg=CARD,
            highlightbackground=BORDER,
            highlightthickness=2,
        )
        self.badge_canvas.pack(fill="x", pady=(0, 12))

        self.grade_letter = self.badge_canvas.create_text(
            132,
            36,
            text="--",
            font=("Segoe UI", 26, "bold"),
            fill=MUTED,
        )
        self.grade_desc = self.badge_canvas.create_text(
            132,
            72,
            text="GRADE: Waiting for input",
            font=("Segoe UI", 9, "bold"),
            fill=MUTED,
        )

        tk.Label(
            side_panel,
            text="Subject Analysis",
            font=("Segoe UI", 10, "bold"),
            fg="#c084fc",
            bg=PANEL,
            anchor="w",
        ).pack(fill="x", pady=(0, 6))

        bars_wrap = tk.Frame(side_panel, bg=PANEL)
        bars_wrap.pack(fill="both", expand=True)

        self.bars_canvas = tk.Canvas(
            bars_wrap, width=265, height=160, bg=PANEL, highlightthickness=0
        )
        self.bars_scroll = tk.Scrollbar(
            bars_wrap, orient="vertical", command=self.bars_canvas.yview
        )
        self.bars_canvas.configure(yscrollcommand=self.bars_scroll.set)
        self.bars_canvas.pack(side="left", fill="both", expand=True)
        self.bars_scroll.pack(side="right", fill="y")

        summary = tk.Frame(
            right,
            bg=CARD,
            highlightbackground="#38bdf8",
            highlightthickness=1,
            padx=12,
            pady=10,
        )
        summary.pack(fill="x", pady=(10, 0))

        self.total_lbl = tk.Label(
            summary,
            text="Total: 0 / 0",
            font=("Segoe UI", 10, "bold"),
            fg="#38bdf8",
            bg=CARD,
        )
        self.total_lbl.pack(side="left", expand=True)

        self.high_lbl = tk.Label(
            summary,
            text="Highest: 0.0%",
            font=("Segoe UI", 10, "bold"),
            fg="#34d399",
            bg=CARD,
        )
        self.high_lbl.pack(side="left", expand=True)

        self.low_lbl = tk.Label(
            summary,
            text="Lowest: 0.0%",
            font=("Segoe UI", 10, "bold"),
            fg="#f472b6",
            bg=CARD,
        )
        self.low_lbl.pack(side="left", expand=True)

        btn_frame = tk.Frame(self.root, bg=BG)
        btn_frame.pack(pady=(12, 4))

        self.calc_btn = tk.Button(
            btn_frame,
            text="CALCULATE GRADE",
            command=self.calculate,
            font=("Segoe UI", 11, "bold"),
            bg="#10b981",
            fg="#ffffff",
            activebackground="#059669",
            activeforeground="#ffffff",
            relief="flat",
            padx=26,
            pady=10,
            cursor="hand2",
            highlightbackground="#34d399",
            highlightthickness=2,
        )
        self.calc_btn.grid(row=0, column=0, padx=12)
        self.calc_btn.bind(
            "<Enter>",
            lambda e: self.calc_btn.config(
                bg="#059669", highlightbackground="#6ee7b7"
            ),
        )
        self.calc_btn.bind(
            "<Leave>",
            lambda e: self.calc_btn.config(
                bg="#10b981", highlightbackground="#34d399"
            ),
        )

        self.clear_btn = tk.Button(
            btn_frame,
            text="CLEAR",
            command=self.clear,
            font=("Segoe UI", 11, "bold"),
            bg="#f43f5e",
            fg="#ffffff",
            activebackground="#e11d48",
            activeforeground="#ffffff",
            relief="flat",
            padx=26,
            pady=10,
            cursor="hand2",
            highlightbackground="#fb7185",
            highlightthickness=2,
        )
        self.clear_btn.grid(row=0, column=1, padx=12)
        self.clear_btn.bind(
            "<Enter>",
            lambda e: self.clear_btn.config(
                bg="#e11d48", highlightbackground="#fda4af"
            ),
        )
        self.clear_btn.bind(
            "<Leave>",
            lambda e: self.clear_btn.config(
                bg="#f43f5e", highlightbackground="#fb7185"
            ),
        )

        self.status_lbl = tk.Label(
            self.root,
            text="Ready • Enter subject names, marks, and max marks",
            font=("Segoe UI", 9, "bold"),
            fg="#94a3b8",
            bg=BG,
        )
        self.status_lbl.pack(pady=(4, 12))

    def ambient_loop(self):
        self.ambient_tick += 1
        t = self.ambient_tick

        for i, (tid, x) in enumerate(self.title_letters):
            color = NEON_TEXT[(i + (t // 3)) % len(NEON_TEXT)]
            y = 26 + math.sin(t * 0.14 + i * 0.45) * 4.5
            self.title_canvas.coords(tid, x, y)
            self.title_canvas.itemconfig(tid, fill=color)

        for i, arc in enumerate(self.halo_arcs):
            start_angle = (i * 60 + t * 2.2) % 360
            self.gauge.itemconfig(arc, start=start_angle)

        if self.pulse_active:
            c1, c2, c3 = self.badge_colors
            cycle = [c1, c2, c3, c2]
            pick = cycle[(t // 4) % len(cycle)]
            self.badge_canvas.config(highlightbackground=pick)
            self.badge_canvas.itemconfig(self.grade_letter, fill=pick)

        self.root.after(45, self.ambient_loop)

    def add_subject_row(self):
        idx = len(self.rows)
        color = COLORS[idx % len(COLORS)]

        card = tk.Frame(
            self.rows_frame,
            bg=CARD,
            highlightbackground=color,
            highlightthickness=2,
            padx=10,
            pady=6,
        )
        card.pack(fill="x", pady=4, padx=(0, 4))

        info = tk.Frame(card, bg=CARD)
        info.pack(side="left", fill="x", expand=True, padx=(0, 8))

        title_lbl = tk.Label(
            info,
            text=f"Subject {idx + 1}",
            font=("Segoe UI", 8, "bold"),
            fg=color,
            bg=CARD,
            anchor="w",
        )
        title_lbl.pack(fill="x")

        name_entry = tk.Entry(
            info,
            font=("Segoe UI", 11, "bold"),
            bg="#0b1120",
            fg=color,
            insertbackground=TEXT,
            relief="flat",
        )
        name_entry.pack(fill="x", ipady=4, pady=(2, 0))

        right_controls = tk.Frame(card, bg=CARD)
        right_controls.pack(side="right", pady=(10, 0))

        mark_wrap = tk.Frame(right_controls, bg="#0b1120", padx=5, pady=4)
        mark_wrap.pack(side="left")

        mark_entry = tk.Entry(
            mark_wrap,
            width=4,
            font=("Segoe UI", 11, "bold"),
            bg="#0b1120",
            fg="#f8fafc",
            insertbackground=TEXT,
            relief="flat",
            justify="right",
        )
        mark_entry.pack(side="left")

        tk.Label(
            mark_wrap,
            text=" / ",
            font=("Segoe UI", 10, "bold"),
            fg=color,
            bg="#0b1120",
        ).pack(side="left")

        max_entry = tk.Entry(
            mark_wrap,
            width=4,
            font=("Segoe UI", 11, "bold"),
            bg="#1e293b",
            fg="#cbd5e1",
            insertbackground=TEXT,
            relief="flat",
            justify="center",
        )
        max_entry.pack(side="left")

        row_data = {
            "card": card,
            "title": title_lbl,
            "name": name_entry,
            "mark": mark_entry,
            "max": max_entry,
            "color": color,
        }

        rm_btn = tk.Button(
            right_controls,
            text="×",
            command=lambda r=row_data: self.remove_subject_row(r),
            font=("Segoe UI", 12, "bold"),
            bg=CARD,
            fg="#94a3b8",
            activebackground=CARD,
            activeforeground="#f43f5e",
            relief="flat",
            bd=0,
            padx=5,
            cursor="hand2",
        )
        rm_btn.pack(side="left", padx=(4, 0))

        self.rows.append(row_data)
        self.renumber_rows()
        self.root.after(10, lambda: self.left_canvas.yview_moveto(1.0))

    def remove_subject_row(self, row_data):
        if len(self.rows) <= 1:
            return
        row_data["card"].destroy()
        self.rows.remove(row_data)
        self.renumber_rows()

    def renumber_rows(self):
        for i, row in enumerate(self.rows):
            color = COLORS[i % len(COLORS)]
            row["color"] = color
            row["card"].config(highlightbackground=color)
            row["title"].config(text=f"Subject {i + 1}", fg=color)
            row["name"].config(fg=color)

    def draw_bars(self, active_items):
        self.bars_canvas.delete("all")
        self.bar_items = []
        self.bar_dots = []
        self.bar_labels = []
        height = max(160, len(active_items) * 28 + 16)
        self.bars_canvas.config(scrollregion=(0, 0, 265, height))

        for i, (name, color) in enumerate(active_items):
            y = 18 + i * 28
            short = name if len(name) <= 10 else name[:9] + "…"
            self.bars_canvas.create_text(
                0,
                y,
                text=short,
                font=("Segoe UI", 8, "bold"),
                fill=color,
                anchor="w",
            )
            self.bars_canvas.create_rectangle(
                76, y - 6, 214, y + 6, fill="#0b1120", outline=""
            )
            bar = self.bars_canvas.create_rectangle(
                76, y - 6, 76, y + 6, fill=color, outline=""
            )
            dot = self.bars_canvas.create_oval(
                72, y - 4, 80, y + 4, fill="#f8fafc", outline=""
            )
            lbl = self.bars_canvas.create_text(
                222,
                y,
                text="0%",
                font=("Segoe UI", 9, "bold"),
                fill=TEXT,
                anchor="w",
            )
            self.bar_items.append(bar)
            self.bar_dots.append(dot)
            self.bar_labels.append(lbl)

    def calculate(self):
        try:
            total = 0.0
            total_max = 0.0
            active_items = []
            target_pcts = []

            for i, row in enumerate(self.rows):
                subj = row["name"].get().strip() or f"Subject {i + 1}"
                val = row["mark"].get().strip()
                max_val = row["max"].get().strip()

                if val == "" and max_val == "":
                    continue

                if val == "" or max_val == "":
                    raise ValueError(
                        f"Please enter both marks and max marks for {subj}."
                    )

                max_m = float(max_val)
                if max_m <= 0:
                    raise ValueError(f"{subj} max marks must be greater than 0.")

                mark = float(val)
                if mark < 0 or mark > max_m:
                    raise ValueError(
                        f"{subj} marks must be between 0 and {max_m:g}."
                    )

                pct = (mark / max_m) * 100.0
                total += mark
                total_max += max_m
                active_items.append((subj, row["color"]))
                target_pcts.append(pct)

            if not active_items:
                raise ValueError("Please enter marks for at least one subject.")

            self.draw_bars(active_items)
            self.current_pcts = [0.0] * len(target_pcts)
            self.target_pcts = target_pcts

            avg = (total / total_max) * 100.0
            grade = calculate_grade(avg)
            c1, c2, c3, desc = GRADE_STYLES[grade]

            self.target_avg = avg
            self.badge_colors = (c1, c2, c3)
            self.pulse_active = True

            self.badge_canvas.itemconfig(self.grade_letter, text=grade, fill=c2)
            self.badge_canvas.itemconfig(
                self.grade_desc, text=f"GRADE: {grade} ({desc})", fill=c3
            )
            self.badge_canvas.config(highlightbackground=c2)
            self.gauge.itemconfig(self.arc, outline=c2)
            self.gauge.itemconfig(self.avg_text, fill=c2)

            self.total_lbl.config(text=f"Total: {total:g} / {total_max:g}")
            self.high_lbl.config(text=f"Highest: {max(target_pcts):.1f}%")
            self.low_lbl.config(text=f"Lowest: {min(target_pcts):.1f}%")
            self.status_lbl.config(
                text=f"Calculation complete • {len(active_items)} subject(s) analyzed!",
                fg=c2,
            )

            if self.anim_job:
                self.root.after_cancel(self.anim_job)
            self.animate(0, 42)
            self.launch_sparkles([c1, c2, c3], count=28 if grade in ("A+", "A") else 14)

        except ValueError as e:
            messagebox.showerror("Input Error", str(e))

    def animate(self, step, total_steps):
        progress = step / total_steps
        eased = 1 - (1 - progress) ** 3

        disp_avg = self.current_avg + (self.target_avg - self.current_avg) * eased
        extent = -(disp_avg / 100.0) * 360.0
        self.gauge.itemconfig(self.arc, extent=extent)
        self.gauge.itemconfig(self.avg_text, text=f"{disp_avg:.2f}%")

        pulse = 26 + int(math.sin(progress * math.pi) * 10)
        self.badge_canvas.itemconfig(
            self.grade_letter, font=("Segoe UI", pulse, "bold")
        )

        for i in range(len(self.bar_items)):
            delay = i * 0.08
            local = max(0.0, min(1.0, (progress - delay) / max(0.2, 1.0 - delay)))
            bar_eased = 1 - (1 - local) ** 3
            disp_p = (
                self.current_pcts[i]
                + (self.target_pcts[i] - self.current_pcts[i]) * bar_eased
            )
            y = 18 + i * 28
            bar_w = (disp_p / 100.0) * 138
            self.bars_canvas.coords(
                self.bar_items[i], 76, y - 6, 76 + bar_w, y + 6
            )
            self.bars_canvas.coords(
                self.bar_dots[i], 72 + bar_w, y - 4, 80 + bar_w, y + 4
            )
            self.bars_canvas.itemconfig(self.bar_labels[i], text=f"{disp_p:.0f}%")

        if step < total_steps:
            self.anim_job = self.root.after(16, self.animate, step + 1, total_steps)
        else:
            self.current_avg = self.target_avg
            self.current_pcts = list(self.target_pcts)
            self.badge_canvas.itemconfig(
                self.grade_letter, font=("Segoe UI", 26, "bold")
            )
            self.anim_job = None

    def launch_sparkles(self, colors, count=24):
        if self.sparkle_job:
            self.root.after_cancel(self.sparkle_job)
        for p in self.particles:
            self.badge_canvas.delete(p["id"])
        self.particles.clear()

        palette = list(colors) + ["#38bdf8", "#f472b6", "#facc15", "#ffffff"]
        for _ in range(count):
            angle = random.uniform(0, 2 * math.pi)
            speed = random.uniform(1.8, 5.2)
            size = random.randint(2, 5)
            color = random.choice(palette)
            pid = self.badge_canvas.create_oval(
                132 - size, 36 - size, 132 + size, 36 + size, fill=color, outline=""
            )
            self.particles.append(
                {
                    "id": pid,
                    "vx": math.cos(angle) * speed,
                    "vy": math.sin(angle) * speed,
                    "life": random.randint(22, 42),
                }
            )
        self.step_sparkles()

    def step_sparkles(self):
        alive = []
        for p in self.particles:
            if p["life"] > 0:
                self.badge_canvas.move(p["id"], p["vx"], p["vy"])
                p["vy"] += 0.12
                p["life"] -= 1
                alive.append(p)
            else:
                self.badge_canvas.delete(p["id"])
        self.particles = alive
        if self.particles:
            self.sparkle_job = self.root.after(20, self.step_sparkles)
        else:
            self.sparkle_job = None

    def clear(self):
        if self.anim_job:
            self.root.after_cancel(self.anim_job)
            self.anim_job = None
        if self.sparkle_job:
            self.root.after_cancel(self.sparkle_job)
            self.sparkle_job = None

        self.pulse_active = False
        for p in self.particles:
            self.badge_canvas.delete(p["id"])
        self.particles.clear()

        for row in self.rows:
            row["name"].delete(0, tk.END)
            row["mark"].delete(0, tk.END)
            row["max"].delete(0, tk.END)

        self.bars_canvas.delete("all")
        self.bar_items = []
        self.bar_dots = []
        self.bar_labels = []
        self.current_avg = 0.0
        self.target_avg = 0.0
        self.current_pcts = []
        self.target_pcts = []

        self.gauge.itemconfig(self.arc, extent=0, outline="#10b981")
        self.gauge.itemconfig(self.avg_text, text="0.00%", fill="#f8fafc")
        self.badge_canvas.itemconfig(
            self.grade_letter, text="--", fill=MUTED, font=("Segoe UI", 26, "bold")
        )
        self.badge_canvas.itemconfig(
            self.grade_desc, text="GRADE: Waiting for input", fill=MUTED
        )
        self.badge_canvas.config(highlightbackground=BORDER)

        self.total_lbl.config(text="Total: 0 / 0")
        self.high_lbl.config(text="Highest: 0.0%")
        self.low_lbl.config(text="Lowest: 0.0%")
        self.status_lbl.config(
            text="Ready • Enter subject names, marks, and max marks",
            fg="#94a3b8",
        )


if __name__ == "__main__":
    root = tk.Tk()
    app = GradeCalculatorApp(root)
    root.mainloop()