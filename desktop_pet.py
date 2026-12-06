"""
Desktop pet: a little creature that follows your mouse cursor around the screen.

Run:   python desktop_pet.py

What it does
  - Move your mouse: the pet walks after you and its eyes track the cursor.
  - Move the cursor onto the pet: it gets happy.
  - Left-click the pet: it jumps.
  - Leave the mouse still for about 12 seconds: it falls asleep.
  - Right-click the pet to quit (or press Ctrl+C in the terminal).

Needs only Python 3 with tkinter (included with the python.org installers
for Windows and macOS). On Debian/Ubuntu: sudo apt install python3-tk

Notes
  - Windows and macOS: the background is see-through.
  - Linux: tkinter cannot do a see-through window on its own, so the pet
    shows up inside a dark box.
"""

import math
import random
import sys
import time
import tkinter as tk

SIZE = 150            # window size in pixels (square)
BASE_Y = 95           # where the body centre sits inside the window
KEY = "#010203"       # colour that becomes see-through on Windows
FOLLOW_GAP = 90       # distance the pet keeps from the cursor
EASE = 0.07           # how quickly it catches up (0-1, higher = faster)
SLEEP_AFTER = 12.0    # seconds of stillness before it naps
FRAME_MS = 16         # about 60 frames per second

BODY = "#FFB86B"
BODY_DARK = "#C77D2E"
BELLY = "#FFE2B8"
EAR_IN = "#F78FA7"
LINE = "#5b3a1e"


class Pet:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Desktop pet")
        self.root.overrideredirect(True)
        self.root.attributes("-topmost", True)

        bg = KEY
        if sys.platform.startswith("win"):
            self.root.config(bg=KEY)
            self.root.attributes("-transparentcolor", KEY)
        elif sys.platform == "darwin":
            bg = "systemTransparent"
            self.root.config(bg=bg)
            self.root.attributes("-transparent", True)
        else:
            self.root.config(bg=KEY)

        self.canvas = tk.Canvas(
            self.root, width=SIZE, height=SIZE, bg=bg,
            highlightthickness=0, bd=0,
        )
        self.canvas.pack()
        self.canvas.bind("<Button-1>", self.on_click)
        self.canvas.bind("<Button-2>", self.quit)
        self.canvas.bind("<Button-3>", self.quit)

        self.screen_w = self.root.winfo_screenwidth()
        self.screen_h = self.root.winfo_screenheight()
        self.x = self.screen_w / 2
        self.y = self.screen_h / 2

        self.last_mouse = self.root.winfo_pointerxy()
        self.last_move = time.time()
        self.t = 0
        self.moving = False
        self.sleeping = False
        self.happy = False
        self.jump_y = 0.0
        self.jump_v = 0.0
        self.blink_frames = 0
        self.next_blink = time.time() + random.uniform(2, 5)

        self.place()
        self.tick()

    # ---------- events ----------
    def on_click(self, _event=None):
        self.sleeping = False
        self.last_move = time.time()
        if self.jump_y <= 0:
            self.jump_v = 11.0

    def quit(self, _event=None):
        self.root.destroy()

    # ---------- window ----------
    def place(self):
        self.root.geometry(
            f"{SIZE}x{SIZE}+{int(self.x - SIZE / 2)}+{int(self.y - BASE_Y)}"
        )

    # ---------- main loop ----------
    def tick(self):
        now = time.time()
        self.t += 1

        mx, my = self.root.winfo_pointerxy()
        if (mx, my) != self.last_mouse:
            self.last_mouse = (mx, my)
            self.last_move = now
            self.sleeping = False

        dx, dy = mx - self.x, my - self.y
        dist = math.hypot(dx, dy) or 0.001
        ux, uy = dx / dist, dy / dist
        self.happy = dist < 55

        old_x, old_y = self.x, self.y
        if not self.sleeping and dist > FOLLOW_GAP:
            tx = mx - ux * FOLLOW_GAP
            ty = my - uy * FOLLOW_GAP
            self.x += (tx - self.x) * EASE
            self.y += (ty - self.y) * EASE
        self.x = max(0, min(self.screen_w, self.x))
        self.y = max(0, min(self.screen_h, self.y))

        self.moving = math.hypot(self.x - old_x, self.y - old_y) > 0.6
        if not self.moving and now - self.last_move > SLEEP_AFTER:
            self.sleeping = True

        # jump physics
        if self.jump_y > 0 or self.jump_v > 0:
            self.jump_y += self.jump_v
            self.jump_v -= 1.2
            if self.jump_y <= 0:
                self.jump_y = 0.0
                self.jump_v = 0.0

        # blinking
        if self.blink_frames > 0:
            self.blink_frames -= 1
        elif now >= self.next_blink:
            self.blink_frames = 7
            self.next_blink = now + random.uniform(2, 5)

        self.place()
        self.draw(ux, uy)
        self.root.after(FRAME_MS, self.tick)

    # ---------- drawing ----------
    def draw(self, ux, uy):
        c = self.canvas
        c.delete("all")
        t = self.t

        if self.moving:
            bob = -abs(math.sin(t * 0.3)) * 6
            breathe = 0.0
        elif self.sleeping:
            bob = math.sin(t * 0.05) * 1.5
            breathe = math.sin(t * 0.05)
        else:
            bob = math.sin(t * 0.07) * 1.5
            breathe = math.sin(t * 0.07)

        w = 38 * (1 + 0.03 * breathe)
        h = 34 * (1 - 0.03 * breathe)
        cx = SIZE / 2
        cy = BASE_Y - self.jump_y + bob

        # shadow
        shadow_w = 34 * (1 - min(self.jump_y, 50) / 120)
        gy = BASE_Y + 30
        c.create_oval(cx - shadow_w, gy - 6, cx + shadow_w, gy + 6,
                      fill="#9b8f84", outline="")

        # tail
        wag_speed = 0.6 if self.happy else 0.25
        wag = math.sin(t * wag_speed) * 8
        c.create_line(
            cx + w * 0.7, cy + h * 0.5,
            cx + w * 1.3, cy + h * 0.4,
            cx + w * 1.35, cy - h * 0.2 + wag,
            smooth=True, width=7, fill=BODY_DARK, capstyle="round",
        )

        # ears
        for s in (-1, 1):
            c.create_polygon(
                cx + s * w * 0.85, cy - h * 0.2,
                cx + s * w * 0.75, cy - h * 1.35,
                cx + s * w * 0.15, cy - h * 0.85,
                fill=BODY, outline=LINE, width=2,
            )
            c.create_polygon(
                cx + s * w * 0.7, cy - h * 0.5,
                cx + s * w * 0.65, cy - h * 1.05,
                cx + s * w * 0.35, cy - h * 0.78,
                fill=EAR_IN, outline="",
            )

        # feet
        step = math.sin(t * 0.3) * 5 if self.moving else 0
        for s, off in ((-1, step), (1, -step)):
            fx = cx + s * 22 + off
            c.create_oval(fx - 9, cy + h - 8, fx + 9, cy + h + 6,
                          fill=BODY_DARK, outline=LINE, width=1)

        # body and belly
        c.create_oval(cx - w, cy - h, cx + w, cy + h,
                      fill=BODY, outline=LINE, width=2)
        c.create_oval(cx - w * 0.55, cy + h * 0.05, cx + w * 0.55, cy + h * 0.95,
                      fill=BELLY, outline="")

        # eyes
        ey = cy - h * 0.2
        for s in (-1, 1):
            ex = cx + s * w * 0.42
            if self.sleeping or self.blink_frames > 0:
                c.create_line(ex - 6, ey, ex + 6, ey, width=2, fill=LINE,
                              capstyle="round")
            elif self.happy:
                c.create_arc(ex - 6, ey - 4, ex + 6, ey + 8, start=0,
                             extent=180, style="arc", width=2, outline=LINE)
            else:
                c.create_oval(ex - 8, ey - 8, ex + 8, ey + 8,
                              fill="white", outline=LINE, width=1)
                px, py = ex + ux * 3.5, ey + uy * 3.5
                c.create_oval(px - 4.5, py - 4.5, px + 4.5, py + 4.5,
                              fill="#2b2118", outline="")
                c.create_oval(px - 3, py - 3, px - 0.5, py - 0.5,
                              fill="white", outline="")
            if self.happy:
                kx, ky = cx + s * w * 0.72, cy + h * 0.18
                c.create_oval(kx - 5, ky - 3, kx + 5, ky + 3,
                              fill="#FF9AA2", outline="")

        # nose and mouth
        c.create_oval(cx - 2.5, cy + h * 0.06, cx + 2.5, cy + h * 0.06 + 5,
                      fill="#7a4a2a", outline="")
        my_ = cy + h * 0.14
        if self.happy:
            c.create_arc(cx - 6, my_, cx + 6, my_ + 12, start=180, extent=180,
                         fill="#8a2f3b", outline=LINE)
        elif self.sleeping:
            c.create_oval(cx - 2, my_ + 3, cx + 2, my_ + 7, outline=LINE)
        else:
            c.create_arc(cx - 6, my_, cx + 6, my_ + 10, start=200, extent=140,
                         style="arc", width=2, outline=LINE)

        # sleeping "z"
        if self.sleeping:
            zy = cy - h * 1.0 - (t % 90) / 4
            c.create_text(cx + w * 0.9, zy, text="z",
                          font=("Arial", 12, "bold"), fill="#5566aa")

    def run(self):
        try:
            self.root.mainloop()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    Pet().run()
