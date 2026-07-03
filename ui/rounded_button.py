import tkinter as tk


class RoundedButton(tk.Canvas):
    """Nút bấm bo góc, vẽ bằng Canvas vì ttk/tk không hỗ trợ border-radius."""

    def __init__(
        self,
        parent,
        text,
        command=None,
        radius=18,
        btn_color="#2ecc71",
        hover_color="#27ae60",
        text_color="white",
        font=("Arial", 11, "bold"),
        width=170,
        height=46,
        bg="#ffffff",
        **kwargs
    ):
        super().__init__(
            parent,
            width=width,
            height=height,
            bg=bg,
            highlightthickness=0,
            bd=0,
            **kwargs
        )

        self.command = command
        self.radius = radius
        self.btn_color = btn_color
        self.hover_color = hover_color
        self.text_color = text_color
        self.font = font
        self.width = width
        self.height = height
        self.text = text

        self._draw(self.btn_color)

        self.bind("<Button-1>", self._on_click)
        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)

    def _draw(self, color):
        self.delete("all")

        self._rounded_rect(
            2, 2, self.width - 2, self.height - 2,
            radius=self.radius,
            fill=color,
            outline=color
        )

        self.create_text(
            self.width / 2,
            self.height / 2,
            text=self.text,
            fill=self.text_color,
            font=self.font
        )

    def _rounded_rect(self, x1, y1, x2, y2, radius, **kwargs):
        points = [
            x1 + radius, y1,
            x2 - radius, y1,
            x2, y1,
            x2, y1 + radius,
            x2, y2 - radius,
            x2, y2,
            x2 - radius, y2,
            x1 + radius, y2,
            x1, y2,
            x1, y2 - radius,
            x1, y1 + radius,
            x1, y1,
        ]
        return self.create_polygon(points, smooth=True, **kwargs)

    def _on_click(self, event):
        if self.command:
            self.command()

    def _on_enter(self, event):
        self.config(cursor="hand2")
        self._draw(self.hover_color)

    def _on_leave(self, event):
        self._draw(self.btn_color)

    def set_enabled(self, enabled: bool):
        """Bật/tắt tương tác của nút (vd: disable khi camera đang chạy)."""
        if enabled:
            self.bind("<Button-1>", self._on_click)
            self._draw(self.btn_color)
        else:
            self.unbind("<Button-1>")
            self._draw("#bdc3c7")