from collections import deque
import tkinter as tk


class RealtimeGraph(tk.Canvas):

    def __init__(self, parent, title, color, max_points=80):
        super().__init__(
            parent,
            height=132,
            bg="#0b1117",
            highlightthickness=0,
            bd=0
        )
        self.title = title
        self.color = color
        self.max_points = max_points
        self.values = deque(maxlen=max_points)
        self.bind("<Configure>", lambda _event: self.draw())

    def add_value(self, value):
        try:
            numeric_value = float(value)
        except (TypeError, ValueError):
            numeric_value = 0.0

        self.values.append(max(0.0, min(100.0, numeric_value)))
        self.draw()

    def draw(self):
        self.delete("all")
        width = self.winfo_width()
        height = self.winfo_height()

        if width <= 2 or height <= 2:
            return

        self._draw_grid(width, height)

        self.create_text(
            12,
            9,
            text=self.title,
            fill="#d9f7f3",
            anchor="nw",
            font=("Arial", 11, "bold")
        )

        if len(self.values) < 2:
            return

        pad_x = 14
        top = 34
        bottom = height - 14
        graph_height = bottom - top
        step = (width - (pad_x * 2)) / (self.max_points - 1)

        points = []
        start_index = self.max_points - len(self.values)
        for index, value in enumerate(self.values):
            x = pad_x + (start_index + index) * step
            y = bottom - (value / 100.0) * graph_height
            points.extend((x, y))

        if len(points) >= 4:
            self.create_line(
                *points,
                fill="#1d3b3f",
                width=5,
                smooth=True,
                capstyle=tk.ROUND,
                joinstyle=tk.ROUND
            )
            self.create_line(
                *points,
                fill=self.color,
                width=2,
                smooth=True,
                capstyle=tk.ROUND,
                joinstyle=tk.ROUND
            )

        latest = self.values[-1]
        self.create_text(
            width - 10,
            9,
            text=f"{latest:.1f}",
            fill="#ffffff",
            anchor="ne",
            font=("Arial", 11, "bold")
        )

    def _draw_grid(self, width, height):
        grid_color = "#16232c"
        for index in range(1, 4):
            y = 34 + ((height - 48) / 4) * index
            self.create_line(12, y, width - 12, y, fill=grid_color)

        for index in range(1, 5):
            x = (width / 5) * index
            self.create_line(x, 32, x, height - 12, fill=grid_color)
