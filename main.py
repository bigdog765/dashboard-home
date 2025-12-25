"""
Tkinter Weather/Time Dashboard (inspired by your reference image)

- Big time + date (left)
- Current condition + humidity + temperature (right)
- 5-day forecast cards (bottom)

No external assets required (icons drawn with Canvas).
"""

import tkinter as tk
from tkinter import font


# ---------- Icon drawing helpers (simple line icons) ----------
def draw_sun(canvas, cx, cy, r=10, color="#F6C04D"):
    canvas.create_oval(cx - r, cy - r, cx + r, cy + r, outline=color, width=3)
    for i in range(8):
        ang = i * (3.14159 / 4.0)
        x1 = cx + (r + 4) * (tk.math.cos(ang) if hasattr(tk, "math") else __import__("math").cos(ang))
        y1 = cy + (r + 4) * (tk.math.sin(ang) if hasattr(tk, "math") else __import__("math").sin(ang))
        x2 = cx + (r + 10) * (tk.math.cos(ang) if hasattr(tk, "math") else __import__("math").cos(ang))
        y2 = cy + (r + 10) * (tk.math.sin(ang) if hasattr(tk, "math") else __import__("math").sin(ang))
        canvas.create_line(x1, y1, x2, y2, fill=color, width=3)


def draw_cloud(canvas, x, y, w=52, h=26, color="#DCE7F3"):
    # x,y is top-left-ish anchor
    canvas.create_oval(x + 0, y + 10, x + 22, y + 30, outline=color, width=3)
    canvas.create_oval(x + 12, y + 2, x + 38, y + 28, outline=color, width=3)
    canvas.create_oval(x + 26, y + 10, x + 52, y + 32, outline=color, width=3)
    canvas.create_line(x + 8, y + 30, x + 44, y + 30, fill=color, width=3)


def draw_partly_cloudy(canvas, x, y):
    # Sun behind cloud
    draw_sun(canvas, x + 16, y + 14, r=9, color="#F6C04D")
    draw_cloud(canvas, x + 10, y + 10, w=56, h=28, color="#DCE7F3")


# ---------- UI helpers ----------
def hex_to_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i : i + 2], 16) for i in (0, 2, 4))


def rgb_to_hex(rgb):
    return "#%02x%02x%02x" % rgb


def draw_vertical_gradient(canvas, width, height, top="#78B9C7", bottom="#2E7B88", steps=220):
    r1, g1, b1 = hex_to_rgb(top)
    r2, g2, b2 = hex_to_rgb(bottom)
    for i in range(steps):
        t = i / (steps - 1)
        r = int(r1 + (r2 - r1) * t)
        g = int(g1 + (g2 - g1) * t)
        b = int(b1 + (b2 - b1) * t)
        y1 = int(height * i / steps)
        y2 = int(height * (i + 1) / steps)
        canvas.create_rectangle(0, y1, width, y2, outline="", fill=rgb_to_hex((r, g, b)))


class ForecastCard(tk.Frame):
    def __init__(self, parent, day, hi_lo, icon="sun", **kwargs):
        super().__init__(parent, **kwargs)
        self.configure(bg=self["bg"])

        self.canvas = tk.Canvas(self, width=120, height=76, bg=self["bg"], highlightthickness=0)
        self.canvas.pack(padx=10, pady=10)

        # Draw icon
        if icon == "sun":
            draw_sun(self.canvas, 28, 22, r=9, color="#F6C04D")
        elif icon == "cloud":
            draw_cloud(self.canvas, 10, 12, w=52, h=26, color="#EAF2FB")
        elif icon == "partly":
            draw_partly_cloudy(self.canvas, 6, 6)
        elif icon == "rain":
            draw_cloud(self.canvas, 10, 12, w=52, h=26, color="#EAF2FB")
            # raindrops
            for dx in (18, 28, 38):
                self.canvas.create_line(dx, 44, dx - 2, 52, fill="#BFE3FF", width=3)
        else:
            draw_cloud(self.canvas, 10, 12, w=52, h=26, color="#EAF2FB")

        # Text
        self.canvas.create_text(64, 20, text=day.upper(), fill="#EAF2FB", font=("Segoe UI", 10, "bold"))
        self.canvas.create_text(64, 48, text=hi_lo, fill="#EAF2FB", font=("Segoe UI", 11))

        # Rounded-ish card look (simple)
        self._outline = tk.Canvas(self, width=140, height=96, bg="", highlightthickness=0)
        self._outline.place(x=0, y=0, relwidth=1, relheight=1)
        self._outline.lower(self.canvas)


def build_dashboard(root):
    root.title("Weather Dashboard")
    root.geometry("1024x600")
    root.minsize(900, 520)
    root.configure(bg="#2c2f33")

    # Main "screen" frame (the display area)
    screen = tk.Frame(root, bg="#0E2B33")
    screen.place(relx=0.5, rely=0.5, anchor="center", width=920, height=420)

    # Background gradient
    bg = tk.Canvas(screen, highlightthickness=0)
    bg.pack(fill="both", expand=True)
    screen.update_idletasks()
    draw_vertical_gradient(bg, 920, 420, top="#7BC2CF", bottom="#2C7A88", steps=240)

    # Overlay content container
    content = tk.Frame(bg, bg="", padx=40, pady=28)
    bg.create_window(0, 0, anchor="nw", window=content, width=920, height=420)

    # Fonts
    time_font = font.Font(family="Segoe UI", size=52, weight="bold")
    big_temp_font = font.Font(family="Segoe UI", size=30, weight="bold")
    mid_font = font.Font(family="Segoe UI", size=16)
    small_font = font.Font(family="Segoe UI", size=12)

    # Top row: left time/date, right weather
    top = tk.Frame(content, bg="")
    top.pack(fill="x")

    left = tk.Frame(top, bg="")
    left.pack(side="left", anchor="nw")

    time_lbl = tk.Label(left, text="10:09 AM", fg="#F6C04D", bg="", font=time_font)
    time_lbl.pack(anchor="w")

    date_lbl = tk.Label(left, text="Wednesday, Oct 25", fg="#EAF2FB", bg="", font=("Segoe UI", 18))
    date_lbl.pack(anchor="w", pady=(2, 0))

    right = tk.Frame(top, bg="")
    right.pack(side="right", anchor="ne")

    # Right weather block
    weather_row = tk.Frame(right, bg="")
    weather_row.pack(anchor="e")

    icon_canvas = tk.Canvas(weather_row, width=56, height=56, bg="", highlightthickness=0)
    icon_canvas.pack(side="left", padx=(0, 12))
    draw_partly_cloudy(icon_canvas, 2, 2)

    # Divider line (thin)
    divider = tk.Frame(weather_row, width=1, height=48, bg="#CFE3EA")
    divider.pack(side="left", padx=(0, 14))

    weather_text = tk.Frame(weather_row, bg="")
    weather_text.pack(side="left")

    cond_lbl = tk.Label(weather_text, text="Partly Cloudy", fg="#EAF2FB", bg="", font=("Segoe UI", 16, "bold"))
    cond_lbl.pack(anchor="w")

    hum_lbl = tk.Label(weather_text, text="Humidity: 45%", fg="#D3EAF0", bg="", font=small_font)
    hum_lbl.pack(anchor="w", pady=(2, 0))

    # Temp on far right
    temp_lbl = tk.Label(right, text="68°F", fg="#F6C04D", bg="", font=big_temp_font)
    temp_lbl.pack(anchor="e", pady=(6, 0))

    # Spacer
    tk.Frame(content, height=30, bg="").pack()

    # Forecast title
    fc_title = tk.Label(content, text="5 day Forecast", fg="#EAF2FB", bg="", font=("Segoe UI", 22))
    fc_title.pack(anchor="w", pady=(0, 14))

    # Forecast cards row
    cards = tk.Frame(content, bg="")
    cards.pack(fill="x", anchor="w")

    card_bg = "#67B9C3"  # slightly lighter than background
    card_bg2 = "#5AAFB9"

    forecast_data = [
        ("THU", "67°/55°", "sun"),
        ("FRI", "70°/58°", "sun"),
        ("SAT", "65°/48°", "cloud"),
        ("SUN", "62°/45°", "rain"),
        ("MON", "60°/42°", "cloud"),
    ]

    for i, (day, hilo, icon) in enumerate(forecast_data):
        bgc = card_bg if i == 0 else card_bg2
        card = tk.Frame(cards, bg=bgc, bd=0)
        card.pack(side="left", padx=8)
        # inner card content
        inner = ForecastCard(card, day=day, hi_lo=hilo, icon=icon, bg=bgc)
        inner.pack()

    # Optional: update the time every second (demo)
    def tick():
        # If you want real-time clock, uncomment:
        # import time as _t
        # time_lbl.config(text=_t.strftime("%-I:%M %p"))
        root.after(1000, tick)

    tick()


if __name__ == "__main__":
    root = tk.Tk()
    build_dashboard(root)
    root.mainloop()
