import random
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog

# --------------------------------------------------------------------------- theme
WIN_W, WIN_H = 400, 740
MIN_W, MIN_H = 340, 560

# Refined palette – cleaner, higher-contrast, more premium
WHITE   = "#FFFFFF"
BG      = "#F7F7F5"          # soft warm off-white app background
YELLOW  = "#FFD60A"          # primary accent
YELLOW_D = "#E6B800"         # darker yellow (hover / active)
YELLOW_L = "#FFF9E0"         # very light yellow surface
YELLOW_B = "#F5E6A3"         # subtle yellow border
DARK    = "#1A1A1A"          # near-black text
GREY    = "#6B6B6B"          # secondary text
GREY_L  = "#9A9A9A"          # tertiary / hints
LIGHT   = "#F0F0EE"          # light surface
FIELD   = "#F5F5F3"          # input fields
BORDER  = "#E8E8E4"          # neutral borders
RED     = "#E53935"
RED_L   = "#FFEBEE"
RED_B   = "#EF9A9A"
BLUE    = "#1E88E5"
BLUE_L  = "#E3F2FD"
GREEN   = "#2E7D32"
GREEN_D = "#1B5E20"
ORANGE  = "#EF6C00"
FONT    = "Segoe UI"


def F(size=10, bold=False):
    return (FONT, size, "bold" if bold else "normal")


def L(parent, text="", size=10, bold=False, fg=DARK, bg=None, **kw):
    return tk.Label(parent, text=text, font=F(size, bold), fg=fg,
                    bg=bg if bg is not None else parent["bg"], **kw)


def rr(c, x1, y1, x2, y2, r, **kw):
    pts = [x1 + r, y1, x2 - r, y1, x2, y1, x2, y1 + r, x2, y2 - r, x2, y2,
           x2 - r, y2, x1 + r, y2, x1, y2, x1, y2 - r, x1, y1 + r, x1, y1]
    return c.create_polygon(pts, smooth=True, **kw)


def card(parent, bg=WHITE, border=BORDER, pad=0):
    """Clean card with soft neutral border."""
    f = tk.Frame(parent, bg=bg, highlightbackground=border,
                 highlightcolor=border, highlightthickness=1)
    return f


# --------------------------------------------------------------------------- widgets
class RButton(tk.Canvas):
    """Polished rounded button with soft hover."""

    def __init__(self, parent, text, command=None, bg=YELLOW, fg=DARK, hover=None,
                 size=10, height=44, radius=14, border=None):
        super().__init__(parent, height=height, bg=parent["bg"],
                         highlightthickness=0, cursor="hand2")
        self.text, self.cmd, self.bgc, self.fg = text, command, bg, fg
        self.hov = hover or (YELLOW_D if bg == YELLOW else bg)
        self.size, self.radius, self.border = size, radius, border
        self.cur = bg
        self.bind("<Configure>", lambda e: self.draw())
        self.bind("<Button-1>", lambda e: self.cmd and self.cmd())
        self.bind("<Enter>", lambda e: self._set(self.hov))
        self.bind("<Leave>", lambda e: self._set(self.bgc))

    def _set(self, col):
        self.cur = col
        self.draw()

    def draw(self):
        self.delete("all")
        w, h = max(self.winfo_width(), 2), max(self.winfo_height(), 2)
        rr(self, 1, 1, w - 1, h - 1, self.radius, fill=self.cur,
           outline=self.border or self.cur)
        self.create_text(w / 2, h / 2 - 0.5, text=self.text, fill=self.fg,
                         font=F(self.size, True))


class Toggle(tk.Canvas):
    def __init__(self, parent, on=True, command=None):
        super().__init__(parent, width=48, height=28, bg=parent["bg"],
                         highlightthickness=0, cursor="hand2")
        self.on, self.cmd = on, command
        self.bind("<Button-1>", self._click)
        self.draw()

    def _click(self, _):
        self.on = not self.on
        self.draw()
        if self.cmd:
            self.cmd(self.on)

    def draw(self):
        self.delete("all")
        track = YELLOW if self.on else "#D0D0D0"
        rr(self, 2, 4, 46, 24, 10, fill=track, outline="")
        x = 34 if self.on else 14
        self.create_oval(x - 10, 4, x + 10, 24, fill=WHITE, outline="#E0E0E0")


class PEntry(tk.Entry):
    """Entry with placeholder text."""

    def __init__(self, parent, placeholder="", secret=False, **kw):
        super().__init__(parent, relief="flat", bg=WHITE, fg=GREY, font=F(10),
                         highlightthickness=1, highlightbackground=BORDER,
                         highlightcolor=YELLOW_D, insertbackground=DARK, **kw)
        self.ph, self.secret, self.has_ph = placeholder, secret, False
        self.bind("<FocusIn>", self._in)
        self.bind("<FocusOut>", self._out)
        self._show_ph()

    def _show_ph(self):
        if not self.get():
            self.has_ph = True
            self.config(fg=GREY, show="")
            self.insert(0, self.ph)

    def _in(self, _):
        if self.has_ph:
            self.delete(0, "end")
            self.has_ph = False
            self.config(fg=DARK, show="•" if self.secret else "")

    def _out(self, _):
        self._show_ph()

    def value(self):
        return "" if self.has_ph else self.get().strip()


class PText(tk.Text):
    def __init__(self, parent, placeholder="", height=4, **kw):
        super().__init__(parent, relief="flat", bg=FIELD, fg=GREY, font=F(10),
                         height=height, wrap="word", highlightthickness=1,
                         highlightbackground="#E6E6E6", highlightcolor=YELLOW_D, **kw)
        self.ph, self.has_ph = placeholder, True
        self.insert("1.0", placeholder)
        self.bind("<FocusIn>", self._in)
        self.bind("<FocusOut>", self._out)

    def _in(self, _):
        if self.has_ph:
            self.delete("1.0", "end")
            self.config(fg=DARK)
            self.has_ph = False

    def _out(self, _):
        if not self.get("1.0", "end").strip():
            self.has_ph = True
            self.config(fg=GREY)
            self.insert("1.0", self.ph)

    def value(self):
        return "" if self.has_ph else self.get("1.0", "end").strip()


class ScrollFrame(tk.Frame):
    def __init__(self, parent, bg=None):
        bg = bg or BG
        super().__init__(parent, bg=bg)
        self.canvas = tk.Canvas(self, bg=bg, highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)
        self.inner = tk.Frame(self.canvas, bg=bg)
        self.win = self.canvas.create_window((0, 0), window=self.inner, anchor="nw")
        self.inner.bind("<Configure>", lambda e: self.canvas.configure(
            scrollregion=self.canvas.bbox("all")))
        self.canvas.bind("<Configure>",
                         lambda e: self.canvas.itemconfig(self.win, width=e.width))


def logo(parent, size=14):
    w, h = int(size * 5.4), int(size * 3.3)
    c = tk.Canvas(parent, width=w, height=h, bg=parent["bg"], highlightthickness=0)
    c.create_text(w / 2, h * .32, text="TODA", fill=DARK, font=(FONT, size, "bold"))
    c.create_text(w / 2, h * .74, text="HUB", fill=YELLOW_D, font=(FONT, size, "bold"))
    return c


def bell(parent, command=None):
    c = tk.Canvas(parent, width=28, height=28, bg=parent["bg"], highlightthickness=0,
                  cursor="hand2")
    # circular soft background
    c.create_oval(2, 2, 26, 26, fill=YELLOW_L, outline="")
    c.create_polygon(14, 7, 18, 10, 18, 16, 21, 19, 7, 19, 10, 16, 10, 10, smooth=True,
                     fill=YELLOW_D, outline="")
    c.create_oval(12, 20, 16, 24, fill=YELLOW_D, outline="")
    if command:
        c.bind("<Button-1>", lambda e: command())
    return c


def avatar(parent, size=56, ring=YELLOW, fill="#F4F4F2", glyph="♟"):
    c = tk.Canvas(parent, width=size, height=size, bg=parent["bg"], highlightthickness=0)
    # outer soft ring
    c.create_oval(1, 1, size - 1, size - 1, fill=ring, outline="")
    c.create_oval(4, 4, size - 4, size - 4, fill=fill, outline="")
    c.create_text(size / 2, size / 2, text=glyph, fill="#555555",
                  font=(FONT, int(size / 2.8)))
    return c


def draw_map(c, kind):
    c.delete("all")
    w, h = max(c.winfo_width(), 10), max(c.winfo_height(), 10)
    rnd = random.Random(7 if kind == "c" else 11)
    if kind == "c":
        # soft map background
        c.create_rectangle(0, 0, w, h, fill="#EDEDEA", outline="")
        # road network – cleaner white roads
        for _ in range(18):
            c.create_line(rnd.randint(0, w), rnd.randint(0, h), rnd.randint(0, w),
                          rnd.randint(0, h), fill="#F8F8F6", width=rnd.choice([4, 6, 8]))
        # route line
        c.create_line(w * .52, h * .12, w * .52, h * .48, w * .78, h * .60, w * .78, h * .82,
                      fill=YELLOW_D, width=5, smooth=True)
        # user location pin
        c.create_oval(w * .48 - 7, h * .28 - 7, w * .48 + 7, h * .28 + 7,
                      fill=YELLOW, outline=DARK, width=2)
        rr(c, w * .35, h * .10, w * .68, h * .20, 6, fill=DARK, outline="")
        c.create_text(w * .515, h * .15, text="Your Location", fill=WHITE, font=F(7, True))
        # driver pin
        c.create_oval(w * .74 - 9, h * .58 - 9, w * .74 + 9, h * .58 + 9,
                      fill=YELLOW, outline=DARK, width=2)
        # driver info card
        rr(c, w * .48, h * .68, w * .94, h * .90, 8, fill=WHITE, outline=BORDER)
        c.create_text(w * .71, h * .75, text="Arjay Facalarin (#115)", font=F(8, True), fill=DARK)
        c.create_text(w * .71, h * .83, text="2 min  ·  450 m away", font=F(7), fill=GREY)
        c.create_text(w * .22, h * .52, text="Mindoro\nHigh School", font=F(7), fill=GREY_L)
        c.create_text(w * .28, h * .93, text="Terminal 4", font=F(7, True), fill=DARK)
    else:
        c.create_rectangle(0, 0, w, h, fill="#F9F9F7", outline="")
        for _ in range(50):
            x1, y1 = rnd.randint(0, w), rnd.randint(0, h)
            c.create_line(x1, y1, x1 + rnd.randint(-80, 80), y1 + rnd.randint(-80, 80),
                          fill="#E8D48A", width=rnd.choice([1, 1, 2]))
        for px, py in ((.22, .42), (.40, .28), (.45, .55), (.35, .70)):
            c.create_oval(w * px - 6, h * py - 6, w * px + 6, h * py + 6,
                          fill=DARK, outline=YELLOW_D, width=2)


def map_canvas(parent, kind, height, on_sos=None):
    c = tk.Canvas(parent, height=height, highlightthickness=1,
                  highlightbackground=YELLOW_B, bg=WHITE)
    c.bind("<Configure>", lambda e: (draw_map(c, kind), _sos_dot(c, on_sos)))
    return c


def _sos_dot(c, on_sos):
    w, h = c.winfo_width(), c.winfo_height()
    if c.master and on_sos is not None:
        c.create_oval(w - 36, h - 36, w - 8, h - 8, fill=RED, outline=WHITE, tags="sos")
        c.create_text(w - 22, h - 22, text="SOS", fill=WHITE, font=F(7, True), tags="sos")
        c.tag_bind("sos", "<Button-1>", lambda e: on_sos())
    elif on_sos is None:
        c.create_text(w - 22, h - 22, text="SOS", fill=DARK, font=F(7, True))


# --------------------------------------------------------------------------- app
TABS = {
    "commuter": [("home", "HOME", "⌂"), ("dashboard", "DASHBOARD", "▦"),
                 ("emergency", "EMERGENCY", "✆"), ("fare", "FARE MATRIX", "≣"),
                 ("history", "TRAVEL HISTORY", "◷")],
    "driver": [("drive", "DRIVE", "➤"), ("wallet", "WALLET", "▭"),
               ("emergency", "EMERGENCY", "✆"), ("logs", "TRIP LOGS", "≣"),
               ("tools", "TOOLS", "⚙")],
}


class TodaHub(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("TodaHub")
        self.geometry(f"{WIN_W}x{WIN_H}")
        self.minsize(MIN_W, MIN_H)
        self.resizable(True, True)
        self.update_idletasks()
        sw = self.winfo_screenwidth()
        sh = self.winfo_screenheight()
        x = (sw - WIN_W) // 2
        y = max(20, (sh - WIN_H) // 2 - 40)
        self.geometry(f"{WIN_W}x{WIN_H}+{x}+{y}")
        self.configure(bg=BG)
        self.role = "commuter"
        self.user_name = "Carla Ramos"
        self.plate = "L-1234"
        self.online = True
        self.ride_active = True
        self.contacts = [("Dad", "0965 763 9840"), ("Mom", "0965 725 1234"),
                         ("Sukuna", "0923 456 7891")]
        self.fuel_log = [("Petron Mamburao", "May 09, 2026 | 3.2L", 180),
                         ("Shell Station", "May 07, 2026 | 4.0L", 250)]
        self.sched_opts = [("Sunday, February 8", "7:15 AM", "Sun, Feb 8"),
                           ("Sunday, March 9", "7:30 AM", "March 9"),
                           ("Wednesday, March 11", "7:45 AM", "Wed, Mar 11")]
        self.sched_i = 1
        self.scroller = None
        self.sos_job = None
        self.sos_overlay = None

        self.nav = tk.Frame(self, bg=WHITE)
        self.nav.pack(side="bottom", fill="x")
        self.body = tk.Frame(self, bg=BG)
        self.body.pack(fill="both", expand=True)
        self.bind_all("<MouseWheel>", self._wheel)
        self.bind_all("<Button-4>", self._wheel)
        self.bind_all("<Button-5>", self._wheel)
        self.show("auth")

    # ---- navigation -------------------------------------------------------
    def _wheel(self, e):
        sf = self.scroller
        try:
            if sf is None or not sf.winfo_exists():
                return
            c = sf.canvas
            bb = c.bbox("all")
            if not bb or bb[3] <= c.winfo_height():
                return
            up = e.num == 4 or getattr(e, "delta", 0) > 0
            c.yview_scroll(-3 if up else 3, "units")
        except tk.TclError:
            pass

    def home_key(self):
        return "home" if self.role == "commuter" else "drive"

    def show(self, name, **kw):
        self.stop_sos()
        for w in self.body.winfo_children():
            w.destroy()
        self.scroller = None
        main = [t[0] for t in TABS[self.role]] if name != "auth" else []
        if name in main:
            self.nav.pack(side="bottom", fill="x", before=self.body)
            self.build_nav(name)
        else:
            self.nav.pack_forget()
        getattr(self, "s_" + name)(self.body, **kw)

    def build_nav(self, active):
        for w in self.nav.winfo_children():
            w.destroy()
        # top separator
        tk.Frame(self.nav, bg=BORDER, height=1).pack(fill="x")
        row = tk.Frame(self.nav, bg=WHITE)
        row.pack(fill="x", pady=(2, 4))
        for key, label, icon in TABS[self.role]:
            f = tk.Frame(row, bg=WHITE, cursor="hand2")
            f.pack(side="left", expand=True, fill="both")
            is_active = key == active
            col = DARK if is_active else GREY_L
            # active indicator dot
            ind = tk.Frame(f, bg=YELLOW if is_active else WHITE, height=3)
            ind.pack(fill="x", padx=18, pady=(0, 2))
            i = tk.Label(f, text=icon, font=F(15), fg=col, bg=WHITE)
            i.pack(pady=(2, 0))
            t = tk.Label(f, text=label, font=F(6, True), fg=col, bg=WHITE)
            t.pack(pady=(0, 4))
            for w in (f, i, t, ind):
                w.bind("<Button-1>", lambda e, k=key: self.show(k))

    def scroll_page(self, p):
        sf = ScrollFrame(p)
        sf.pack(fill="both", expand=True)
        self.scroller = sf
        return sf.inner

    # ---- shared headers ---------------------------------------------------
    def main_header(self, p):
        h = tk.Frame(p, bg=BG)
        h.pack(fill="x", padx=16, pady=(12, 4))
        logo(h, 12).pack(side="left")
        # settings button
        g = tk.Label(h, text="⚙", font=F(14), fg=DARK, bg=BG, cursor="hand2")
        g.pack(side="right", padx=(6, 0))
        g.bind("<Button-1>", lambda e: self.show("account"))
        if self.role == "commuter":
            bell(h, lambda: self.show("notifications")).pack(side="right", padx=4)
        else:
            tk.Label(h, text="♥", font=F(13), fg=DARK, bg=BG).pack(side="right", padx=4)

    def back_header(self, p, title, back=None, right=None, right_cmd=None, logo_r=False):
        h = tk.Frame(p, bg=BG)
        h.pack(fill="x", padx=16, pady=(14, 10))
        b = tk.Label(h, text="←", font=F(18, True), bg=BG, fg=DARK, cursor="hand2")
        b.pack(side="left")
        b.bind("<Button-1>", lambda e: (back or (lambda: self.show(self.home_key())))())
        L(h, title, 15, True, bg=BG).pack(side="left", padx=10)
        if right:
            r = tk.Label(h, text=right, font=F(9, True), fg=YELLOW_D, bg=BG,
                         cursor="hand2")
            r.pack(side="right")
            if right_cmd:
                r.bind("<Button-1>", lambda e: right_cmd())
        if logo_r:
            logo(h, 10).pack(side="right")

    def section_title(self, p, text, size=12, pady=(10, 4)):
        L(p, text, size, True).pack(anchor="w", padx=16, pady=pady)

    def field(self, p, label, placeholder="", secret=False, padx=16):
        if label:
            L(p, label, 8, True, fg=GREY, bg=p["bg"]).pack(anchor="w", padx=padx, pady=(10, 3))
        e = PEntry(p, placeholder, secret)
        e.pack(fill="x", padx=padx, ipady=9)
        return e

    def segmented(self, p, options, selected, command, bg=LIGHT):
        wrap = tk.Frame(p, bg=bg, highlightthickness=0)
        labels = {}

        def pick(o):
            for k, w in labels.items():
                active = k == o
                w.config(bg=YELLOW if active else bg,
                         font=F(9, active), fg=DARK)
            command(o)

        for o in options:
            active = o == selected
            lb = tk.Label(wrap, text=o, bg=YELLOW if active else bg,
                          font=F(9, active), fg=DARK, cursor="hand2", pady=8)
            lb.pack(side="left", expand=True, fill="x", padx=3, pady=3)
            lb.bind("<Button-1>", lambda e, o=o: pick(o))
            labels[o] = lb
        return wrap

    def call(self, who, number=""):
        messagebox.showinfo("Calling", f"Dialing {who}\n{number}".strip())

    # ======================================================================
    # AUTH
    # ======================================================================
    def s_auth(self, p, tab="Commuter"):
        f = tk.Frame(p, bg=BG)
        f.pack(fill="both", expand=True, padx=24)
        logo(f, 24).pack(pady=(52, 10))
        L(f, "Create Account", 22, True, bg=BG).pack(pady=(0, 4))
        L(f, "Join the TodaHub community today", 10, fg=GREY, bg=BG).pack(pady=(0, 20))
        state = {"role": tab}
        plate_box = tk.Frame(f, bg=BG)

        def switch(o):
            state["role"] = o
            if o == "Driver":
                plate_box.pack(fill="x", before=signup)
            else:
                plate_box.pack_forget()

        self.segmented(f, ["Commuter", "Driver"], tab, switch).pack(fill="x", pady=(0, 14))
        name = self.field(f, "", "Full Name", padx=0)
        mail = self.field(f, "", "Email Address", padx=0)
        pwd = self.field(f, "", "Password", secret=True, padx=0)
        for e in (mail, pwd):
            e.pack_configure(pady=(10, 0))
        plate = PEntry(plate_box, "TODA Plate Number")
        plate.pack(fill="x", ipady=8, pady=(10, 0))

        def sign_up():
            if not (name.value() and mail.value() and pwd.value()):
                return messagebox.showwarning("Missing info", "Please fill in all fields.")
            if "@" not in mail.value():
                return messagebox.showwarning("Invalid email", "Enter a valid email address.")
            if state["role"] == "Driver":
                if not plate.value():
                    return messagebox.showwarning("Missing info", "Enter your TODA plate number.")
                self.role, self.plate = "driver", plate.value()
            else:
                self.role = "commuter"
            self.user_name = name.value()
            self.show(self.home_key())

        signup = RButton(f, "Sign Up", sign_up, bg=YELLOW, hover=YELLOW_D, size=12, height=48)
        signup.pack(fill="x", pady=(22, 0))
        if tab == "Driver":
            switch("Driver")

    # ======================================================================
    # COMMUTER
    # ======================================================================
    def profile_row(self, p, name, sub):
        r = tk.Frame(p, bg=BG)
        r.pack(fill="x", padx=16, pady=(10, 8))
        avatar(r, 52).pack(side="left")
        c = tk.Frame(r, bg=BG)
        c.pack(side="left", padx=12)
        L(c, name, 16, True, bg=BG).pack(anchor="w")
        pill = tk.Label(c, text=f"  {sub}  ", font=F(7, True),
                        fg=DARK, bg=YELLOW, padx=4, pady=2)
        pill.pack(anchor="w", pady=(3, 0))

    def s_home(self, p):
        self.main_header(p)
        self.profile_row(p, self.user_name, "Current Zone: Mamburao")

        # Status banner
        b = card(p, YELLOW_L if self.ride_active else LIGHT, YELLOW_B if self.ride_active else BORDER)
        b.pack(fill="x", padx=16, pady=(4, 10))
        if self.ride_active:
            L(b, "RIDE CONFIRMED", 11, True, bg=YELLOW_L).pack(pady=(12, 2))
            L(b, "Arjay Facalarin (#115) is 2 min away.", 9, fg=GREY, bg=YELLOW_L).pack(pady=(0, 4))
            end = tk.Label(b, text="  End Ride  ", font=F(8, True), fg=DARK, bg=YELLOW,
                           cursor="hand2", padx=6, pady=3)
            end.pack(pady=(0, 12))
            end.bind("<Button-1>", lambda e: self.end_ride())
        else:
            L(b, "NO ACTIVE RIDE", 11, True, bg=LIGHT).pack(pady=16)

        # Action tiles
        row = tk.Frame(p, bg=BG)
        row.pack(fill="x", padx=12, pady=(0, 8))
        tiles = [("➤", "BOOK NOW", "Ride Immediately", lambda: self.show("verify")),
                 ("▦", "SCHEDULE", "Pre-book a Trip", lambda: self.show("plan")),
                 ("▯", "SCAN QR", "Instant Boarding", lambda: self.show("scan"))]
        for ic, t, s, cmd in tiles:
            c = card(row, WHITE, BORDER)
            c.pack(side="left", expand=True, fill="both", padx=4)
            inner = tk.Frame(c, bg=WHITE)
            inner.pack(fill="both", expand=True, padx=6, pady=10)
            L(inner, ic, 20, fg=DARK, bg=WHITE).pack()
            L(inner, t, 8, True, fg=DARK, bg=WHITE).pack(pady=(4, 0))
            L(inner, s, 6, fg=GREY_L, bg=WHITE).pack(pady=(1, 0))
            for w in [c, inner] + list(inner.winfo_children()):
                w.bind("<Button-1>", lambda e, cmd=cmd: cmd())
                w.config(cursor="hand2")

        # Map
        m = map_canvas(p, "c", 250, self.start_sos)
        m.pack(fill="both", expand=True, padx=16, pady=(4, 12))

    def end_ride(self):
        if messagebox.askyesno("End Ride", "Mark this ride as completed?"):
            self.ride_active = False
            messagebox.showinfo("Ride Completed", "Thanks for riding with TodaHub!")
            self.show("home")

    def s_scan(self, p):
        self.back_header(p, "Scan Driver QR")
        f = tk.Frame(p, bg=BG)
        f.pack(fill="both", expand=True, padx=24)
        L(f, "Point your camera at the\ndriver's QR code", 11, fg=GREY, justify="center",
          bg=BG).pack(pady=(30, 16))
        # simulated viewfinder
        box = tk.Canvas(f, width=220, height=220, bg=DARK, highlightthickness=0)
        box.pack()
        box.create_rectangle(20, 20, 200, 200, outline=YELLOW, width=3)
        box.create_line(20, 20, 55, 20, fill=YELLOW, width=4)
        box.create_line(20, 20, 20, 55, fill=YELLOW, width=4)
        box.create_line(200, 20, 165, 20, fill=YELLOW, width=4)
        box.create_line(200, 20, 200, 55, fill=YELLOW, width=4)
        box.create_line(20, 200, 55, 200, fill=YELLOW, width=4)
        box.create_line(20, 200, 20, 165, fill=YELLOW, width=4)
        box.create_line(200, 200, 165, 200, fill=YELLOW, width=4)
        box.create_line(200, 200, 200, 165, fill=YELLOW, width=4)
        box.create_text(110, 110, text="QR", fill=GREY_L, font=F(28, True))

        def simulate():
            self.ride_active = True
            messagebox.showinfo("Scan Successful",
                                "Driver verified!\nArjay Facalarin (#115)\nBoarding confirmed.")
            self.show("booked", driver="Arjay Facalarin (#115)")

        RButton(f, "Simulate Successful Scan", simulate, hover=YELLOW_D, size=11,
                height=46).pack(fill="x", pady=28)
        L(f, "In a real device this opens the camera.", 8, fg=GREY_L, bg=BG).pack()

    # ---- Book Now -------------------------------------------------------
    def s_verify(self, p, picked=0):
        self.back_header(p, "Verify & Board", right="")
        sf = self.scroll_page(p)
        c = card(sf, WHITE, YELLOW_B)
        c.pack(fill="x", padx=16, pady=6)
        L(c, "PICK-UP LOCATION", 6, True, fg=GREY).pack(anchor="w", padx=12, pady=(10, 0))
        L(c, "123 D'Mora St., Mamburao", 9, True).pack(anchor="w", padx=12)
        L(c, "DROP-OFF DESTINATION", 6, True, fg=GREY).pack(anchor="w", padx=12, pady=(8, 0))
        L(c, "456 Park Ave. (Capitol Plaza)", 9, True).pack(anchor="w", padx=12, pady=(0, 10))
        fare = tk.Frame(sf, bg=DARK)
        fare.pack(fill="x", padx=16, pady=8)
        L(fare, "Total Fare", 10, True, fg=WHITE).pack(anchor="w", padx=14, pady=(10, 0))
        r = tk.Frame(fare, bg=DARK)
        r.pack(fill="x", padx=14, pady=(2, 12))
        tk.Label(r, text="FIXED PRICE • CASH ONLY", font=F(6, True), bg=YELLOW_D, fg=DARK,
                 padx=5).pack(side="left")
        L(r, "₱20.00", 26, True, fg=YELLOW).pack(side="right")
        self.section_title(sf, "Select TODA-Verified Driver", 10)
        row = tk.Frame(sf, bg=WHITE)
        row.pack(fill="x", padx=12)
        drivers = [("Arjay #9115", "Top Verified", "4.9"), ("Jacob #111", "723 Rides", ""),
                   ("Peter #098", "209 Rides", "")]
        cards = []
        for i, (n, s, rt) in enumerate(drivers):
            c = tk.Frame(row, bg=YELLOW_L if i == picked else WHITE,
                         highlightthickness=1 if i != picked else 2,
                         highlightbackground=YELLOW_D if i == picked else "#E6E6E6",
                         cursor="hand2")
            c.pack(side="left", expand=True, fill="both", padx=4)
            avatar(c, 44, ring="#DDD" if i != picked else YELLOW).pack(pady=(10, 2))
            L(c, n, 8, True).pack()
            if i == picked:
                tk.Label(c, text=s, font=F(6, True), bg=DARK, fg=YELLOW, padx=6).pack(pady=(2, 8))
            else:
                L(c, s, 7, fg=GREY).pack(pady=(2, 8))
            for w in [c] + list(c.winfo_children()):
                w.bind("<Button-1>", lambda e, i=i: self.show("verify", picked=i))
            cards.append(c)
        RButton(sf, "♥  Handshake & Board", lambda: self.show("booked", driver=drivers[picked][0]),
                hover=YELLOW_D, size=11, height=46).pack(fill="x", padx=16, pady=(14, 6))
        e = card(sf, YELLOW_L)
        e.pack(fill="x", padx=16, pady=(0, 14))
        L(e, f"★ {drivers[picked][0].split(' #')[0]} Facalarin is arriving in 2 min" if picked == 0
          else f"★ {drivers[picked][0].split(' #')[0]} is arriving in 3 min", 8, fg="#555").pack(pady=6)

    def s_booked(self, p, driver="Arjay #9115"):
        self.ride_active = True
        f = tk.Frame(p, bg=BG)
        f.pack(fill="both", expand=True, padx=24)
        circ = tk.Canvas(f, width=120, height=120, bg=BG, highlightthickness=0)
        circ.create_oval(8, 8, 112, 112, fill=YELLOW_L, outline=YELLOW, width=2)
        circ.create_text(60, 60, text="✓", font=(FONT, 40, "bold"), fill=YELLOW_D)
        circ.pack(pady=(90, 18))
        L(f, "Booking Confirmed!", 20, True, bg=BG).pack()
        L(f, "You and the driver have a deal.\nPlease wait for your ride.", 10, fg=GREY,
          justify="center", bg=BG).pack(pady=(8, 24))
        c = card(f, WHITE, BORDER)
        c.pack(fill="x")
        L(c, "TRANSACTION DETAILS", 7, True, fg=GREY_L, bg=WHITE).pack(anchor="w", padx=14, pady=(14, 6))
        L(c, f"Driver: {driver}", 10, True, bg=WHITE).pack(anchor="w", padx=14)
        L(c, "Status: Verified TODA Member", 9, fg=GREEN, bg=WHITE).pack(anchor="w", padx=14, pady=(2, 14))
        RButton(f, "BACK TO HOME", lambda: self.show(self.home_key()), hover=YELLOW_D, size=10,
                height=46, radius=16).pack(fill="x", padx=12, pady=28)

    # ---- Schedule -------------------------------------------------------
    def s_plan(self, p):
        self.back_header(p, "Plan Your Ride")
        sf = self.scroll_page(p)
        L(sf, "Schedule for Later", 10, True, fg=YELLOW_D).pack(anchor="w", padx=16)
        d = tk.Frame(sf, bg=DARK)
        d.pack(fill="x", padx=16, pady=8)
        top = tk.Frame(d, bg="#3A3A3A")
        top.pack(fill="x", padx=12, pady=(12, 8))
        date_lbl = L(top, "", 10, True, fg=WHITE)
        date_lbl.pack(side="left", padx=10, pady=8)
        L(top, "›", 14, fg=WHITE).pack(side="right", padx=10)
        row = tk.Frame(d, bg=DARK)
        row.pack(fill="x", padx=12, pady=(0, 14))
        chips = []

        def refresh():
            full, tm, _ = self.sched_opts[self.sched_i]
            date_lbl.config(text=f"▦  {full}, 2026  |  {tm}")
            for i, (cf, l1, l2) in enumerate(chips):
                sel = i == self.sched_i
                bg = YELLOW if sel else DARK
                fg = DARK if sel else "#BBBBBB"
                cf.config(bg=bg)
                l1.config(bg=bg, fg=fg, font=F(9 if sel else 7, sel))
                l2.config(bg=bg, fg=fg, font=F(9 if sel else 7, sel))

        for i, (full, tm, short) in enumerate(self.sched_opts):
            cf = tk.Frame(row, bg=DARK, cursor="hand2")
            cf.pack(side="left", expand=True, fill="both", padx=3)
            l1 = tk.Label(cf, text=short, bg=DARK, fg=WHITE)
            l1.pack(pady=(8, 0))
            l2 = tk.Label(cf, text=tm, bg=DARK, fg=WHITE)
            l2.pack(pady=(0, 8))
            chips.append((cf, l1, l2))
            for w in (cf, l1, l2):
                w.bind("<Button-1>", lambda e, i=i: (setattr(self, "sched_i", i), refresh()))
        refresh()
        self.section_title(sf, "Route Lock", 10)
        for ic, t, s in (("⌂", "Home", "Current Location"),
                         ("●", "OMSC", "GK Rd, Mamburao, Occidental Mindoro")):
            r = tk.Frame(sf, bg=WHITE)
            r.pack(fill="x", padx=16, pady=4)
            ci = tk.Canvas(r, width=32, height=32, bg=WHITE, highlightthickness=0)
            ci.create_oval(1, 1, 31, 31, fill=YELLOW if ic == "⌂" else DARK, outline="")
            ci.create_text(16, 16, text=ic, fill=DARK if ic == "⌂" else YELLOW, font=F(11, True))
            ci.pack(side="left")
            c = tk.Frame(r, bg=WHITE)
            c.pack(side="left", padx=10)
            L(c, t, 10, True).pack(anchor="w")
            L(c, s, 7, fg=GREY).pack(anchor="w")
        tk.Frame(sf, bg="#DDDDDD", height=1).pack(fill="x", padx=16, pady=10)
        fr = tk.Frame(sf, bg=LIGHT)
        fr.pack(fill="x", padx=16)
        L(fr, "  ₱  Fixed Fare", 9, True).pack(side="left", pady=12)
        L(fr, "₱20.00  ", 14, True).pack(side="right")
        self.section_title(sf, "Driver Preference (Optional)", 9, pady=(14, 4))
        dr = tk.Frame(sf, bg=LIGHT)
        dr.pack(fill="x", padx=16)
        avatar(dr, 34, ring="#DDD").pack(side="left", padx=8, pady=8)
        c = tk.Frame(dr, bg=LIGHT)
        c.pack(side="left")
        L(c, "Arjay Facalarin #115", 9, True).pack(anchor="w")
        L(c, "● TODA Verified", 7, fg=GREEN_D).pack(anchor="w")
        Toggle(dr, True).pack(side="right", padx=10)
        RButton(sf, "Confirm Schedule", lambda: self.show("scheduled"), hover=YELLOW_D,
                size=11, height=46).pack(fill="x", padx=16, pady=18)

    def s_scheduled(self, p):
        full, tm, _ = self.sched_opts[self.sched_i]
        f = tk.Frame(p, bg=BG)
        f.pack(fill="both", expand=True, padx=24)
        c = tk.Canvas(f, width=120, height=120, bg=BG, highlightthickness=0)
        c.create_oval(6, 6, 114, 114, fill=YELLOW_L, outline="")
        c.create_oval(28, 28, 92, 92, fill=YELLOW, outline="")
        c.create_text(60, 60, text="✓", font=(FONT, 30, "bold"), fill=DARK)
        c.pack(pady=(80, 16))
        L(f, "Ride Scheduled!", 20, True, bg=BG).pack()
        L(f, "We've locked your slot with Arjay Facalarin.\nWe'll notify you 15 mins before your trip.",
          9, fg=GREY, justify="center", bg=BG).pack(pady=(8, 22))
        box = card(f, WHITE, BORDER)
        box.pack(fill="x")
        for ic, k, v in (("▦", "DATE & TIME", f"{full.split(', ')[1]}, 2026 • {tm}"),
                         ("●", "DESTINATION", "OMSC (Mamburao)"),
                         ("₱", "ESTIMATED FARE", "₱20.00")):
            r = tk.Frame(box, bg=WHITE)
            r.pack(fill="x", padx=14, pady=8)
            L(r, ic, 13, bg=WHITE).pack(side="left", padx=(0, 12))
            c2 = tk.Frame(r, bg=WHITE)
            c2.pack(side="left")
            L(c2, k, 7, True, fg=GREY_L, bg=WHITE).pack(anchor="w")
            L(c2, v, 10, True, bg=WHITE).pack(anchor="w")
        RButton(f, "Back to Home", lambda: self.show(self.home_key()), bg=DARK, fg=WHITE, hover="#333",
                size=11, height=46).pack(fill="x", pady=(28, 8))
        v = L(f, "View in Travel History", 9, fg=GREY, cursor="hand2", bg=BG)
        v.pack()
        v.bind("<Button-1>", lambda e: self.show("history"))

    # ---- Dashboard ------------------------------------------------------
    def s_dashboard(self, p):
        self.main_header(p)
        self.profile_row(p, self.user_name, "Current Zone: Mamburao")
        sf = self.scroll_page(p)
        b = card(sf, YELLOW_L if self.ride_active else LIGHT,
                 YELLOW_B if self.ride_active else BORDER)
        b.pack(fill="x", padx=16, pady=4)
        if self.ride_active:
            L(b, "RIDE IN PROGRESS", 11, True, bg=YELLOW_L).pack(pady=(12, 2))
            L(b, "Arjay Facalarin (#115) · Tap to end", 8, fg=GREY, bg=YELLOW_L,
              cursor="hand2").pack(pady=(0, 12))
            for w in b.winfo_children():
                w.bind("<Button-1>", lambda e: self.end_ride())
        else:
            L(b, "NO ACTIVE RIDE", 11, True, bg=LIGHT).pack(pady=12)
        self.section_title(sf, "Recent Travel Log", 12)
        row = tk.Frame(sf, bg=WHITE)
        row.pack(fill="x", padx=12)
        for a, b2, fare in (("School → Home", "School → Home", "₱20 | 4:53 PM"),
                            ("Market → School", "", "₱20 | 5:00 PM")):
            c = card(row)
            c.pack(side="left", expand=True, fill="both", padx=4)
            L(c, a, 8, True).pack(anchor="w", padx=8, pady=(8, 0))
            L(c, fare, 7, fg=GREY).pack(anchor="w", padx=8)
            RButton(c, "Re-Book", lambda: self.show("rebook"), height=22, radius=6,
                    size=7, hover=YELLOW_D).pack(fill="x", padx=8, pady=8)
        e = card(sf)
        e.pack(fill="x", padx=16, pady=8)
        h = tk.Frame(e, bg=WHITE)
        h.pack(fill="x", padx=10, pady=(8, 2))
        L(h, "✆", 12, fg=YELLOW_D).pack(side="left")
        c = tk.Frame(h, bg=WHITE)
        c.pack(side="left", padx=8)
        L(c, "SAFETY & EMERGENCY", 8, True).pack(anchor="w")
        L(c, "Emergency Contact Sync", 7, fg=GREY).pack(anchor="w")
        RButton(e, "ADD/EDIT CONTACT", lambda: self.show("contacts"), bg=DARK, fg=WHITE,
                hover="#444", size=8, height=30, radius=6).pack(fill="x", padx=10, pady=(4, 10))
        row2 = tk.Frame(sf, bg=WHITE)
        row2.pack(fill="x", padx=12)
        fav = card(row2)
        fav.pack(side="left", expand=True, fill="both", padx=4)
        L(fav, "Favorite Driver", 8, True).pack(anchor="w", padx=8, pady=(8, 2))
        r = tk.Frame(fav, bg=WHITE)
        r.pack(fill="x", padx=8)
        avatar(r, 30, ring="#DDD").pack(side="left")
        c = tk.Frame(r, bg=WHITE)
        c.pack(side="left", padx=6)
        L(c, "Arjay Facalarin", 8, True).pack(anchor="w")
        L(c, "★★★★★", 7, fg=YELLOW_D).pack(anchor="w")
        RButton(fav, "REQUEST", lambda: self.show("verify"), height=24, radius=6, size=7,
                hover=YELLOW_D).pack(fill="x", padx=8, pady=8)
        tot = card(row2)
        tot.pack(side="left", expand=True, fill="both", padx=4)
        L(tot, "TOTAL SAVED: ₱135", 8, True).pack(pady=(10, 4))
        bars = tk.Canvas(tot, width=60, height=40, bg=WHITE, highlightthickness=0)
        for i, hh in enumerate((14, 24, 34)):
            bars.create_rectangle(8 + i * 16, 40 - hh, 20 + i * 16, 40, fill=YELLOW_D, outline="")
        bars.pack(pady=(0, 10))
        self.section_title(sf, "Saved Locations", 10)
        sr = tk.Frame(sf, bg=WHITE)
        sr.pack(fill="x", padx=16, pady=(0, 16))
        for ic, t in (("▣", "Work"), ("⌂", "Home"), ("✚", "Clinic")):
            c = tk.Frame(sr, bg=WHITE)
            c.pack(side="left", padx=14)
            L(c, ic, 18, fg=DARK).pack()
            L(c, t, 7, fg=GREY).pack()

    def s_rebook(self, p):
        self.back_header(p, "Confirm Re-Booking", back=lambda: self.show("dashboard"))
        f = tk.Frame(p, bg=WHITE)
        f.pack(fill="both", expand=True, padx=16)
        L(f, "➤", 36, fg="#BBBBBB").pack(pady=(10, 0))
        L(f, "TODAHub Express", 8, True, fg=YELLOW_D).pack(pady=(0, 10))
        c = card(f, WHITE, "#EEEEEE")
        c.pack(fill="x")
        L(c, "PICKUP", 6, True, fg=GREY).pack(anchor="w", padx=12, pady=(10, 0))
        pk = L(c, "Loading...", 9, True)
        pk.pack(anchor="w", padx=12)
        L(c, "DROP-OFF", 6, True, fg=GREY).pack(anchor="w", padx=12, pady=(10, 0))
        dp = L(c, "Loading...", 9, True)
        dp.pack(anchor="w", padx=12, pady=(0, 12))
        self.after(700, lambda: (pk.winfo_exists() and pk.config(text="Market, Mamburao"),
                                 dp.winfo_exists() and dp.config(text="Mindoro High School")))
        for k, v in (("Standard Fare", "₱20.00"), ("Booking Fee", "₱0.00")):
            r = tk.Frame(f, bg=WHITE)
            r.pack(fill="x", pady=(10, 0))
            L(r, k, 8, fg=GREY).pack(side="left")
            L(r, v, 8, True).pack(side="right")
        tk.Frame(f, bg="#DDD", height=1).pack(fill="x", pady=10)
        r = tk.Frame(f, bg=WHITE)
        r.pack(fill="x")
        L(r, "Total Amount", 11, True).pack(side="left")
        L(r, "₱20.00", 11, True).pack(side="right")
        RButton(f, "CONFIRM BOOKING", lambda: self.show("booked"), bg=DARK, fg=WHITE,
                hover="#444", size=10, height=46).pack(fill="x", pady=(40, 6))
        L(f, "By confirming, you agree to our terms of service.", 6, fg=GREY).pack()

    # ---- Emergency (commuter + driver) ----------------------------------
    def s_emergency(self, p):
        self.main_header(p)
        sf = self.scroll_page(p)
        L(sf, "Safety & Emergency", 15, True).pack(anchor="w", padx=16, pady=(6, 6))
        for ic, t, cmd in (("▣", "Report to Police", lambda: self.show("police")),
                           ("✚", "Call Medical Services", lambda: self.show("medical")),
                           ("♟", "Call Emergency Contact", lambda: self.show("contacts"))):
            c = card(sf, WHITE, YELLOW_B)
            c.pack(fill="x", padx=16, pady=3)
            L(c, f"  {ic}   {t}", 10, True).pack(side="left", pady=11)
            L(c, "›  ", 12, fg=GREY).pack(side="right")
            for w in [c] + list(c.winfo_children()):
                w.bind("<Button-1>", lambda e, cmd=cmd: cmd())
                w.config(cursor="hand2")
        sos = tk.Canvas(sf, height=48, bg=WHITE, highlightthickness=0, cursor="hand2")
        sos.pack(pady=12)
        sos.config(width=150)
        rr(sos, 2, 2, 148, 46, 22, fill=RED, outline="")
        sos.create_text(75, 24, text="✆  SOS", fill=WHITE, font=F(13, True))
        sos.bind("<Button-1>", lambda e: self.start_sos())
        div = tk.Frame(sf, bg=WHITE)
        div.pack(fill="x", padx=16)
        tk.Frame(div, bg="#DDD", height=1).pack(fill="x", pady=(0, 0))
        L(sf, "EMERGENCY CONTACTS", 7, True).pack(pady=(4, 6))
        if self.role == "commuter":
            lst = self.contacts
        else:
            lst = [("Terminal Officer", "0965 763 9840")]
        for n, num in lst:
            self.contact_row(sf, n, num, big=self.role == "driver")
        RButton(sf, "ADD/EDIT CONTACT", lambda: self.show("contacts"), bg=WHITE, fg=YELLOW_D,
                border=YELLOW_B, hover=YELLOW_L, size=8, height=34).pack(fill="x", padx=16, pady=12)

    def contact_row(self, parent, name, number, big=False, plain=False):
        c = card(parent, WHITE, "#EEEEEE" if plain else YELLOW_B)
        c.pack(fill="x", padx=16, pady=3)
        avatar(c, 40, ring="#E6E6E6" if plain else "#E6E6E6", glyph="" if plain else "♟").pack(
            side="left", padx=8, pady=8)
        t = tk.Frame(c, bg=WHITE)
        t.pack(side="left")
        L(t, name, 12 if big else 10, True).pack(anchor="w")
        L(t, number, 8, fg=GREY).pack(anchor="w")
        for sym in ("✉", "✆"):
            b = tk.Label(c, text=sym, font=F(10), bg=WHITE, fg=DARK, cursor="hand2",
                         highlightthickness=1, highlightbackground=DARK, width=2)
            b.pack(side="right", padx=4)
            b.bind("<Button-1>", lambda e, s=sym: (
                self.call(name, number) if s == "✆"
                else messagebox.showinfo("Message", f"Message sent to {name}.")))

    def s_contacts(self, p):
        self.back_header(p, "Emergency Contacts", back=lambda: self.show("emergency"))
        f = tk.Frame(p, bg=WHITE)
        f.pack(fill="both", expand=True)
        for n, num in self.contacts:
            self.contact_row(f, n, num, plain=True)

        def add():
            n = simpledialog.askstring("New Contact", "Name:", parent=self)
            if not n:
                return
            num = simpledialog.askstring("New Contact", "Number:", parent=self)
            if num:
                self.contacts.append((n, num))
                self.show("contacts")

        RButton(p, "+ ADD NEW CONTACT", add, bg=WHITE, fg=YELLOW_D, border=YELLOW_B,
                hover=YELLOW_L, size=9, height=40).pack(side="bottom", fill="x", padx=16,
                                                        pady=16)

    def s_police(self, p):
        if self.role == "driver":
            return self.s_police_driver(p)
        self.back_header(p, "Report to Police", back=lambda: self.show("emergency"))
        sf = self.scroll_page(p)
        c = card(sf, RED_L, RED_B)
        c.pack(fill="x", padx=16, pady=6)
        L(c, "▣ PANIC ACCESSIBILITY SHORTCUT", 8, True, fg=RED).pack(anchor="w", padx=10,
                                                                    pady=(8, 2))
        L(c, "If you don't have internet access or can't type, press below to call directly.",
          7, fg="#555", wraplength=300, justify="left").pack(anchor="w", padx=10)
        RButton(c, "✆  CALL MAMBURAO POLICE NOW", lambda: self.call("Mamburao Police"),
                bg=RED, fg=WHITE, hover="#B00000", size=9, height=38, radius=19).pack(
            fill="x", padx=10, pady=10)
        L(sf, "OR SUBMIT A SILENT DIGITAL ALERT", 7, True, fg=GREY).pack(anchor="w", padx=16,
                                                                       pady=(8, 0))
        L(sf, "What happened? *", 8, True).pack(anchor="w", padx=16, pady=(8, 2))
        cb = ttk.Combobox(sf, state="readonly", values=[
            "Threat / Physical Harassment", "Robbery / Theft (Pagnanakaw)",
            "Scam / Extortion (Pangingikil)", "Reckless Driving Endangering Safety",
            "Suspicious / Deviant Activity"])
        cb.set("Select Incident Category")
        cb.pack(fill="x", padx=16, ipady=4)
        tricycle = self.field(sf, "Tricycle Unit / Body Number", "e.g., MV-1234 or motor description")
        where = self.field(sf, "Where are you? *", "Current Location or Landmark")
        L(sf, "Other details / Additional information", 8, True, fg="#444").pack(
            anchor="w", padx=16, pady=(8, 2))
        det = PText(sf, "Describe the situation or the suspect...", height=4)
        det.pack(fill="x", padx=16)

        def send():
            if cb.get().startswith("Select") or not where.value():
                return messagebox.showwarning("Missing info",
                                              "Please choose what happened and your location.")
            messagebox.showinfo("Report sent", "Your digital report was transmitted.")
            self.show("emergency")

        RButton(sf, "TRANSMIT DIGITAL REPORT", send, bg=DARK, fg=WHITE, hover="#444",
                size=10, height=46, radius=20).pack(fill="x", padx=16, pady=16)

    def s_medical(self, p):
        if self.role == "driver":
            return self.s_medical_driver(p)
        self.back_header(p, "Medical Services", back=lambda: self.show("emergency"))
        sf = self.scroll_page(p)
        L(sf, "Select an emergency service hotline below for immediate dispatch or medical aid:",
          8, fg=GREY, wraplength=330, justify="left").pack(anchor="w", padx=16, pady=(0, 8))
        for title, desc, btn, bg, bd, col, fg in (
                ("▣ Local MDRRMO Rescue Team",
                 "For roadside vehicular accidents, acute physical trauma, or immediate ambulance transportation dispatch.",
                 "✆  CALL EMERGENCY RESCUE", RED_L, RED_B, RED, "#8B0000"),
                ("⛨ Provincial District Hospital",
                 "Direct trunk line route connecting to the local Emergency Room (ER) unit desk.",
                 "✆  CALL HOSPITAL ER DESK", BLUE_L, "#7FB8DD", BLUE, BLUE)):
            c = card(sf, bg, bd)
            c.pack(fill="x", padx=16, pady=6)
            L(c, title, 9, True, fg=fg).pack(anchor="w", padx=10, pady=(8, 2))
            L(c, desc, 7, fg="#555", wraplength=300, justify="left").pack(anchor="w", padx=10)
            RButton(c, btn, lambda t=title: self.call(t[2:]), bg=col, fg=WHITE, size=8,
                    height=34, radius=6).pack(fill="x", padx=10, pady=10)
        g = card(sf, YELLOW_L, YELLOW_B)
        g.pack(fill="x", padx=16, pady=6)
        L(g, "ⓘ Critical Guidelines While Waiting:", 9, True, fg="#8A6D00").pack(
            anchor="w", padx=10, pady=(8, 2))
        for line in ("1. Stay calm and do not leave the injured individual unattended.",
                     "2. Ensure environmental safety before initiating assistance.",
                     "3. Apply direct pressure to open bleeding injuries using clean apparel."):
            L(g, line, 7, fg="#555", wraplength=300, justify="left").pack(anchor="w", padx=10)
        tk.Frame(g, height=8, bg=YELLOW_L).pack()

    # ---- SOS ------------------------------------------------------------
    def start_sos(self):
        self.stop_sos()
        ov = tk.Frame(self, bg="#E50000")
        ov.place(x=0, y=0, relwidth=1, relheight=1)
        self.sos_overlay = ov
        L(ov, "EMERGENCY SOS", 17, True, fg=WHITE).pack(pady=(50, 4))
        L(ov, "Broadcasting Distress Signal...", 9, True, fg=YELLOW).pack()
        cv = tk.Canvas(ov, width=210, height=210, bg="#E50000", highlightthickness=0)
        cv.pack(pady=40)
        cv.create_oval(4, 4, 206, 206, fill="#EE1C2E", outline=WHITE, width=2)
        cv.create_text(105, 62, text="◉", fill=WHITE, font=(FONT, 26))
        num = cv.create_text(105, 108, text="5", fill=WHITE, font=(FONT, 38, "bold"))
        cap = cv.create_text(105, 150, text="Seconds Remaining", fill="#FFD0D0", font=F(8))
        st = tk.Frame(ov, bg="#C40000")
        st.pack(fill="x", padx=20, pady=(10, 0))
        s1 = L(st, "⚑ Current Status: Sending Location Data...", 8, True, fg=WHITE)
        s1.pack(anchor="w", padx=10, pady=(8, 2))
        L(st, "▣ Notifying Registered Guardian Contacts", 8, fg=WHITE).pack(anchor="w",
                                                                           padx=10, pady=(0, 8))
        RButton(ov, "CANCEL ALERT", self.stop_sos, bg=WHITE, fg=DARK, hover="#EEE",
                size=10, height=44, radius=22).pack(side="bottom", fill="x", padx=20, pady=30)

        def tick(n):
            if not (self.sos_overlay and self.sos_overlay.winfo_exists()):
                return
            cv.itemconfig(num, text=str(n))
            if n == 0:
                cv.itemconfig(cap, text="Alert Sent")
                s1.config(text="⚑ Current Status: Alert Delivered")
                return
            self.sos_job = self.after(1000, lambda: tick(n - 1))

        tick(5)

    def stop_sos(self):
        if self.sos_job:
            try:
                self.after_cancel(self.sos_job)
            except tk.TclError:
                pass
            self.sos_job = None
        if self.sos_overlay is not None:
            try:
                self.sos_overlay.destroy()
            except tk.TclError:
                pass
            self.sos_overlay = None

    # ---- Fare Matrix / History / Notifications --------------------------
    def s_fare(self, p):
        self.main_header(p)
        L(p, "Fare Matrix", 15, True).pack(anchor="w", padx=16, pady=(6, 8))
        t = card(p, WHITE, YELLOW_B)
        t.pack(fill="x", padx=16)
        hd = tk.Frame(t, bg=DARK)
        hd.pack(fill="x")
        for i, h in enumerate(("Origin", "Destination", "Fare")):
            hd.columnconfigure(i, weight=1, uniform="a")
            L(hd, h, 9, True, fg=WHITE).grid(row=0, column=i, pady=8)
        for r, (o, d) in enumerate((("Poblacion", "CATV"), ("Poblacion", "Dike"),
                                    ("Barangay 1", "Airport"), ("Poblacion", "Capitol"),
                                    ("Market", "San Luis"))):
            row = tk.Frame(t, bg=WHITE)
            row.pack(fill="x")
            for i, v in enumerate((o, d, "₱20.00")):
                row.columnconfigure(i, weight=1, uniform="a")
                L(row, v, 8, i == 2).grid(row=0, column=i, pady=11)
            tk.Frame(t, bg="#EEEEEE", height=1).pack(fill="x")
        L(p, "[Pricing is TODA certified. Commuter pays Fare in cash.]", 6, fg=GREY).pack(pady=6)

    def trip_card(self, p, driver, route, meta):
        c = card(p, WHITE, YELLOW_B)
        c.pack(fill="x", padx=16, pady=4)
        r = tk.Frame(c, bg=WHITE)
        r.pack(fill="x", padx=10, pady=(8, 0))
        L(r, f"{driver} | ", 8, True).pack(side="left")
        L(r, "★★★★★", 8, fg=YELLOW_D).pack(side="left")
        RButton(r, "Re-Book", lambda: self.show("rebook"), height=20, radius=6, size=7,
                hover=YELLOW_D).pack(side="right")
        r.winfo_children()[-1].config(width=60)
        L(c, route, 7, fg="#555").pack(anchor="w", padx=10)
        L(c, meta, 6, fg=GREY).pack(anchor="w", padx=10, pady=(0, 8))

    def s_history(self, p):
        self.main_header(p)
        sf = self.scroll_page(p)
        L(sf, "Reliability & Savings Summary", 12, True).pack(anchor="w", padx=16, pady=(6, 6))
        d = tk.Frame(sf, bg=DARK)
        d.pack(fill="x", padx=16)
        r = tk.Frame(d, bg=DARK)
        r.pack(fill="x", pady=12)
        for i, (ic, v, k) in enumerate((("▯", "10", "Total Rides"), ("★★★★★", "5.0", "Rating Average"),
                                         ("▥", "₱135", "Total Saved"))):
            c = tk.Frame(r, bg=DARK)
            c.pack(side="left", expand=True)
            L(c, ic, 9, fg=YELLOW).pack()
            L(c, v, 12, True, fg=WHITE).pack()
            L(c, k, 6, fg="#BBB").pack()
        L(sf, "Travel History", 12, True).pack(anchor="w", padx=16, pady=(14, 4))
        for route, meta in (("Mindoro High School → Main Road", "4:30 PM | 3 mins | ₱20"),
                            ("Payompon → Capitol", "6:02 PM | 3 mins | ₱20"),
                            ("Brgy. 2 → Brgy. 8", "9:15 AM | 2 mins | ₱20")):
            self.trip_card(sf, "Arjay Facalarin (#115)", route, meta)

    def s_notifications(self, p):
        self.back_header(p, "Notifications", right="Mark all as read",
                         right_cmd=lambda: messagebox.showinfo("Notifications",
                                                               "All notifications marked as read."))
        for t, when, body in (("SAFETY ALERT", "Just Now",
                               "[Emergency contact has been notified of your BOARDING.]"),
                              ("Ride Accepted", "3 mins ago",
                               "[Arjay Facalarin (#115) is on his way.]\nETA: 3 min"),
                              ("Fare Milestones", "7 mins ago",
                               "[New Fixed Fare Matrix update for Mamburao Zone.]")):
            c = card(p, WHITE, "#EEEEEE")
            c.pack(fill="x", padx=16, pady=4)
            r = tk.Frame(c, bg=WHITE)
            r.pack(fill="x", padx=10, pady=(8, 0))
            L(r, t, 9, True).pack(side="left")
            L(r, when, 6, fg=GREY).pack(side="right")
            L(c, body, 7, fg="#555", justify="left").pack(anchor="w", padx=10, pady=(2, 8))

    # ---- Account settings (both roles) ----------------------------------
    def s_account(self, p):
        self.back_header(p, "Account Settings")
        sf = self.scroll_page(p)
        c = card(sf, WHITE, YELLOW_B)
        c.pack(fill="x", padx=16, pady=6)
        avatar(c, 70).pack(pady=(16, 6))
        L(c, self.user_name, 14, True).pack()
        L(c, "Verified Commuter" if self.role == "commuter" else "Verified TODA Member",
          8, True, fg=GREEN_D).pack(pady=(0, 8))
        RButton(c, "Edit Profile", self.edit_profile, hover=YELLOW_D, size=9, height=32,
                radius=16).pack(padx=70, pady=(0, 16), fill="x")

        def row(text, right="›", icon="", cmd=None):
            r = tk.Frame(sf, bg=WHITE, highlightthickness=1, highlightbackground=BORDER,
                         cursor="hand2" if cmd else "")
            r.pack(fill="x", padx=16, pady=2)
            L(r, f"  {icon}  {text}", 9, True).pack(side="left", pady=12)
            L(r, right + "  ", 9, fg=GREY).pack(side="right")
            if cmd:
                for w in [r] + list(r.winfo_children()):
                    w.bind("<Button-1>", lambda e, c=cmd: c())
            return r

        if self.role == "commuter":
            self.section_title(sf, "Account Settings", 9, (12, 4))
            row("Personal Information", icon="▣", cmd=self.edit_profile)
            row("Password & Security", icon="▤", cmd=self.change_password)
            self.section_title(sf, "Preferences", 9, (12, 4))
            r = row("Push Notifications", right="", icon="●")
            Toggle(r, True).pack(side="right", padx=10)
            row("App Language", "English  ", icon="◍",
                cmd=lambda: messagebox.showinfo("Language", "English is the only language available."))
        else:
            self.section_title(sf, "Personal Information", 10, (12, 4))
            for k, v in (("Full Name", self.user_name), ("TODA Terminal", "Mamburao Public Market"),
                         ("Plate Number", self.plate)):
                L(sf, k, 7, fg=GREY).pack(anchor="w", padx=16, pady=(6, 0))
                L(sf, v, 10, True).pack(anchor="w", padx=16)
                tk.Frame(sf, bg=BORDER, height=1).pack(fill="x", padx=16, pady=(4, 0))
            self.section_title(sf, "Security", 10, (14, 4))
            row("Change Password", icon="⚿", cmd=self.change_password)
            row("App Language", "English  ", icon="◍",
                cmd=lambda: messagebox.showinfo("Language", "English is the only language available."))
        RButton(sf, "Log Out", lambda: self.logout(), bg=WHITE, fg=RED, border=RED_B,
                hover=RED_L, size=9, height=38).pack(fill="x", padx=16, pady=(16, 20))

    def edit_profile(self):
        n = simpledialog.askstring("Edit Profile", "Full name:", initialvalue=self.user_name,
                                   parent=self)
        if n and n.strip():
            self.user_name = n.strip()
            self.show("account")

    def change_password(self):
        cur = simpledialog.askstring("Change Password", "Current password:", show="*", parent=self)
        if cur is None:
            return
        new = simpledialog.askstring("Change Password", "New password:", show="*", parent=self)
        if not new:
            return
        confirm = simpledialog.askstring("Change Password", "Confirm new password:", show="*", parent=self)
        if new != confirm:
            return messagebox.showwarning("Mismatch", "New passwords do not match.")
        if len(new) < 4:
            return messagebox.showwarning("Too short", "Password must be at least 4 characters.")
        messagebox.showinfo("Success", "Password updated successfully.")

    def logout(self):
        self.role = "commuter"
        self.ride_active = False
        self.show("auth")

    # ======================================================================
    # DRIVER
    # ======================================================================
    def s_drive(self, p):
        self.main_header(p)
        sf = self.scroll_page(p)
        def set_online(o):
            self.online = (o == "ONLINE")
            self.show("drive")  # refresh so status text updates

        sg = self.segmented(sf, ["ONLINE", "OFFLINE"], "ONLINE" if self.online else "OFFLINE",
                            set_online, bg=LIGHT)
        sg.pack(padx=100, pady=(4, 0), fill="x")
        status = "You are ONLINE and visible to passengers" if self.online else "You are OFFLINE"
        L(sf, status, 8, True, fg=GREEN if self.online else GREY).pack(pady=(4, 0))
        L(sf, "Current Zone: Mamburao", 7, fg=YELLOW_D).pack()
        c = card(sf, WHITE, YELLOW_B)
        c.pack(fill="x", padx=16, pady=8)
        r = tk.Frame(c, bg=WHITE)
        r.pack(fill="x", padx=10, pady=10)
        avatar(r, 46).pack(side="left")
        t = tk.Frame(r, bg=WHITE)
        t.pack(side="left", padx=10)
        L(t, self.user_name, 12, True).pack(anchor="w")
        L(t, f"Plate # : {self.plate}", 8, fg=GREY).pack(anchor="w")
        L(r, "★★★★★ (4.8)", 7, fg=YELLOW_D).pack(side="right", anchor="n")
        m = map_canvas(sf, "d", 170, None)
        m.pack(fill="x", padx=16)
        L(sf, "●  You are #3 in the School Gate Queue", 7, fg=DARK).pack(pady=6)
        w = card(sf, WHITE, YELLOW_B)
        w.pack(fill="x", padx=16, pady=6)
        r = tk.Frame(w, bg=WHITE)
        r.pack(fill="x", padx=12, pady=(10, 0))
        L(r, "₱20.00", 22, True, fg=YELLOW_D).pack(side="left")
        RButton(r, "▣ RE-LOAD", lambda: self.show("wallet"), height=26, radius=8, size=8,
                hover=YELLOW_D).pack(side="right")
        r.winfo_children()[-1].config(width=90)
        L(w, "WALLET BALANCE", 6, True, fg=GREY).pack(anchor="w", padx=12)
        tk.Frame(w, bg="#EEE", height=1).pack(fill="x", padx=12, pady=6)
        L(w, "Today's Earnings: ₱600  |  Trips Completed: 30", 7, True).pack(pady=(0, 10))
        a = card(sf, WHITE, YELLOW_B)
        a.pack(fill="x", padx=16, pady=6)
        L(a, "◀  Community Announcement Hub", 9, True).pack(anchor="w", padx=12, pady=(10, 0))
        L(a, "Please be advised of ongoing road repairs...", 7, fg=GREY).pack(
            anchor="w", padx=34, pady=(0, 10))

    def s_wallet(self, p):
        self.main_header(p)
        sf = self.scroll_page(p)
        c = card(sf, WHITE, YELLOW_B)
        c.pack(fill="x", padx=16, pady=8)
        L(c, "Prepaid Balance", 9, True).pack(pady=(14, 0))
        L(c, "₱20.00", 26, True).pack()
        w = tk.Frame(c, bg=YELLOW_L, highlightthickness=1, highlightbackground=YELLOW_B)
        w.pack(fill="x", padx=14, pady=(6, 14))
        L(w, "LOW BALANCE CAUTION:", 7, True, fg="#8A6D00").pack(pady=(6, 0))
        L(w, "Please plan to Reload soon. 20 trips remaining.", 7, fg="#8A6D00").pack(pady=(0, 6))
        d = card(sf, WHITE, "#EEEEEE")
        d.pack(fill="x", padx=16, pady=6)
        L(d, "Daily Transaction Summary", 10, True).pack(pady=(10, 4))
        r = tk.Frame(d, bg=WHITE)
        r.pack(fill="x", padx=14)
        for k, v in (("Daily Rides", "30"), ("Daily Earning", "₱600.00")):
            col = tk.Frame(r, bg=WHITE)
            col.pack(side="left", expand=True)
            L(col, k, 7, fg=GREY).pack()
            L(col, v, 14, True).pack()
        tk.Frame(d, bg="#EEE", height=1).pack(fill="x", padx=14, pady=8)
        for k, v in (("Commission Due:", "₱30.00"), ("Net Daily Cash:", "₱600.00")):
            rr_ = tk.Frame(d, bg=WHITE)
            rr_.pack(fill="x", padx=14, pady=1)
            L(rr_, k, 7, fg=GREY).pack(side="left")
            L(rr_, v, 7, True).pack(side="right")
        tk.Frame(d, height=8, bg=WHITE).pack()
        t = card(sf, LIGHT, "#EEEEEE")
        t.pack(fill="x", padx=16, pady=6)
        L(t, "RECENT TRANSACTIONS", 7, True, fg=GREY).pack(anchor="w", padx=12, pady=(10, 4))
        for line in ("-₱1.00 (Transaction Fee) - 10:30 AM", "-₱1.00 (Transaction Fee) - 9:00 AM",
                     "-₱1.00 (Transaction Fee) - 10:25 AM"):
            L(t, line, 7, fg="#555").pack(anchor="w", padx=12, pady=1)
        tk.Frame(t, height=8, bg=LIGHT).pack()
        rl = card(sf, WHITE, YELLOW_D)
        rl.pack(fill="x", padx=16, pady=8)
        L(rl, "RE-LOAD AT TERMINAL", 9, True).pack(side="left", padx=12, pady=12, anchor="n")
        qr = tk.Canvas(rl, width=54, height=54, bg=WHITE, highlightthickness=0)
        rnd = random.Random(3)
        for i in range(9):
            for j in range(9):
                if rnd.random() > .5:
                    qr.create_rectangle(i * 6, j * 6, i * 6 + 6, j * 6 + 6, fill=DARK, outline="")
        qr.pack(side="right", padx=12, pady=8)
        L(rl, "Scan QR code at the booth", 6, fg=GREY).place(x=12, y=34)

    def s_police_driver(self, p):
        self.back_header(p, "Mamburao Police Desk", back=lambda: self.show("emergency"))
        sf = self.scroll_page(p)
        c = card(sf, LIGHT, "#EEEEEE")
        c.pack(fill="x", padx=16, pady=6)
        L(c, "✆  Mamburao PNP Hotline", 8, True).pack(anchor="w", padx=12, pady=(10, 0))
        L(c, "0998 598 5841", 12, True, fg=YELLOW_D).pack(anchor="w", padx=34)
        RButton(c, "CALL NOW", lambda: self.call("Mamburao PNP", "0998 598 5841"), bg=GREEN,
                fg=WHITE, hover=GREEN_D, size=9, height=36, radius=8).pack(fill="x", padx=12,
                                                                         pady=12)
        L(sf, "Submit Digital Report", 10, True).pack(anchor="w", padx=16, pady=(10, 0))
        L(sf, "Type of Incident", 7, True, fg=GREY).pack(anchor="w", padx=16, pady=(8, 2))
        cb = ttk.Combobox(sf, state="readonly", values=[
            "Passenger Dispute", "Theft / Robbery", "Road Accident", "Harassment", "Other"])
        cb.set("Select incident...")
        cb.pack(fill="x", padx=16, ipady=4)
        loc = self.field(sf, "Location Details", "e.g. Near OMSC Mamburao Campus")
        L(sf, "Description", 7, True, fg=GREY).pack(anchor="w", padx=16, pady=(8, 2))
        PText(sf, "Describe what happened...", height=5).pack(fill="x", padx=16)

        def send():
            messagebox.showinfo("Silent Alert", "Silent alert sent to the station.")
            self.show("emergency")

        RButton(sf, "▣  SEND SILENT ALERT", send, bg="#DD3B3B", fg=WHITE, hover="#B02828",
                size=9, height=42, radius=8).pack(fill="x", padx=16, pady=(14, 4))
        L(sf, "Your GPS location will be sent to the station.", 6, fg=GREY).pack(pady=(0, 14))

    def s_medical_driver(self, p):
        self.back_header(p, "Medical Assistance", back=lambda: self.show("emergency"))
        sf = self.scroll_page(p)
        c = card(sf, RED_L, RED_B)
        c.pack(fill="x", padx=16, pady=6)
        L(c, "▥  MDRRMO Mamburao", 10, True, fg="#8B0000").pack(anchor="w", padx=10, pady=(10, 0))
        L(c, "Available 24/7 for Emergencies", 7, fg=GREY).pack(anchor="w", padx=34)
        for net, num in (("GLOBE", "0977-337-9723"), ("SMART", "0960-691-8466")):
            L(c, net, 7, True, fg=BLUE).pack(anchor="w", padx=10, pady=(8, 0))
            r = tk.Frame(c, bg=RED_L)
            r.pack(fill="x", padx=10, pady=(0, 4))
            L(r, num, 13, True).pack(side="left")
            RButton(r, "CALL", lambda n=num: self.call("MDRRMO", n), bg=GREEN, fg=WHITE,
                    hover=GREEN_D, size=7, height=22, radius=6).pack(side="right")
            r.winfo_children()[-1].config(width=50)
        tk.Frame(c, height=8, bg=RED_L).pack()
        h = card(sf, WHITE, "#EEEEEE")
        h.pack(fill="x", padx=16, pady=6)
        L(h, "Nearby Hospitals", 9, True).pack(anchor="w", padx=10, pady=(8, 2))
        L(h, "⛨  Provincial Hospital (OMPH)", 8, True).pack(anchor="w", padx=10)
        L(h, "Payompon, Mamburao", 7, fg=GREY).pack(anchor="w", padx=30, pady=(0, 8))
        L(sf, "Digital Incident Report", 10, True).pack(anchor="w", padx=16, pady=(10, 0))
        L(sf, "Type of Accident", 7, True, fg=GREY).pack(anchor="w", padx=16, pady=(6, 2))
        cb = ttk.Combobox(sf, state="readonly", values=[
            "Collision", "Passenger Injury", "Vehicle Fire", "Medical Emergency", "Other"])
        cb.set("Select Incident Type")
        cb.pack(fill="x", padx=16, ipady=4)
        L(sf, "Situation Details", 7, True, fg=GREY).pack(anchor="w", padx=16, pady=(8, 2))
        PText(sf, "Describe the injury or condition...", height=4).pack(fill="x", padx=16)
        RButton(sf, "▣  SEND SOS ALERT", self.start_sos, bg="#DD3B3B", fg=WHITE,
                hover="#B02828", size=9, height=42, radius=8).pack(fill="x", padx=16, pady=14)

    def s_logs(self, p):
        self.main_header(p)
        L(p, "Trip History", 15, True).pack(anchor="w", padx=16, pady=(6, 6))
        for who, route, meta, fare in (
                ("Carla", "OMSC → Main Road", "4:33 PM | 3 mins.", "Fare: ₱20 | Fee: -₱1.00"),
                ("MJ", "Brgy. 2 → Brgy. 8", "9:15 AM | 5 mins.", "Fare: ₱20 | Fee: -₱1.00")):
            c = card(p, WHITE, YELLOW_B)
            c.pack(fill="x", padx=16, pady=4)
            r = tk.Frame(c, bg=WHITE)
            r.pack(fill="x", padx=10, pady=(8, 0))
            L(r, "Student: ", 7, fg=GREY).pack(side="left")
            L(r, who, 9, True).pack(side="left")
            L(r, "★★★★★", 8, fg=YELLOW_D).pack(side="right")
            r2 = tk.Frame(c, bg=WHITE)
            r2.pack(fill="x", padx=10, pady=4)
            col = tk.Frame(r2, bg=WHITE)
            col.pack(side="left")
            L(col, route, 8, True).pack(anchor="w")
            L(col, meta, 7, fg=GREY).pack(anchor="w")
            tk.Label(r2, text="VERIFIED Arrival", font=F(6, True), fg=GREEN_D, bg=WHITE,
                     highlightthickness=1, highlightbackground=GREEN, padx=4).pack(side="right")
            L(c, fare, 7, fg=GREY).pack(anchor="w", padx=10, pady=(0, 8))

    def s_tools(self, p):
        self.main_header(p)
        sf = self.scroll_page(p)
        c = card(sf, WHITE, YELLOW_B)
        c.pack(fill="x", padx=16, pady=8)
        r = tk.Frame(c, bg=WHITE)
        r.pack(fill="x", padx=12, pady=12)
        avatar(r, 60).pack(side="left")
        t = tk.Frame(r, bg=WHITE)
        t.pack(side="left", padx=10)
        L(t, self.user_name, 13, True).pack(anchor="w")
        L(t, f"Plate # : {self.plate}", 8, fg=GREY).pack(anchor="w")
        tk.Label(t, text="Current Zone: Mamburao", font=F(6, True), bg=YELLOW, fg=DARK,
                 padx=4).pack(anchor="w", pady=2)
        L(sf, "Operational Toolbox", 11, True).pack(anchor="w", padx=16, pady=(6, 4))
        grid = tk.Frame(sf, bg=WHITE)
        grid.pack(fill="x", padx=12)
        for i, (ic, t, s, key) in enumerate((
                ("⚒", "VEHICLE MAINTENANCE", "Track parts replacement and health status.", "vehicle"),
                ("⚙", "ACCOUNT SETTINGS", "Manage profile, vehicle security.", "account"),
                ("▮", "GAS STATION LOCATOR", "Find and navigate to fuel stations.", "gas"),
                ("▥", "FUEL EXPENSE TRACKER", "Log fuel purchases and track efficiency.", "fuel"))):
            c = card(grid, WHITE, YELLOW_B)
            c.grid(row=i // 2, column=i % 2, padx=4, pady=4, sticky="nsew")
            grid.columnconfigure(i % 2, weight=1, uniform="g")
            L(c, ic, 20, fg=YELLOW_D).pack(pady=(12, 2))
            L(c, t, 7, True, fg=YELLOW_D, wraplength=140).pack()
            L(c, s, 6, fg=GREY, wraplength=130, justify="center").pack(pady=(2, 12), padx=6)
            for w in [c] + list(c.winfo_children()):
                w.bind("<Button-1>", lambda e, k=key: self.show(k))
                w.config(cursor="hand2")

    def s_vehicle(self, p):
        self.back_header(p, "Vehicle Health Status", back=lambda: self.show("tools"))
        c = card(p, WHITE, "#EEEEEE")
        c.pack(fill="x", padx=16, pady=6)
        L(c, "Maintenance Alerts", 9, True).pack(anchor="w", padx=12, pady=(10, 6))

        def bar(label, pct, col, note, note_col=GREY):
            r = tk.Frame(c, bg=WHITE)
            r.pack(fill="x", padx=12)
            L(r, label, 8, True).pack(side="left")
            L(r, note[0], 8, True, fg=note_col).pack(side="right")
            cv = tk.Canvas(c, height=12, bg=WHITE, highlightthickness=0)
            cv.pack(fill="x", padx=12, pady=(2, 2))
            cv.bind("<Configure>", lambda e, cv=cv: (
                cv.delete("all"),
                cv.create_rectangle(0, 1, e.width - 1, 11, fill=WHITE, outline="#CCC"),
                cv.create_rectangle(1, 2, (e.width - 2) * pct, 10, fill=col, outline="")))
            L(c, note[1], 6, fg=GREY).pack(anchor="w", padx=12, pady=(0, 8))

        bar("Engine Oil", .8, GREEN, ("80%", "Next change in 150 km"), GREEN_D)
        bar("Tire Condition", .4, "#E67E22", ("Needs Check", ""), "#D35400")
        L(p, "Parts for Replacement", 12, True).pack(anchor="w", padx=16, pady=(16, 6))
        for ic, n, price in (("✹", "Spark Plug", "₱150.00"), ("⛓", "Drive Chain", "₱450.00")):
            r = tk.Frame(p, bg=LIGHT)
            r.pack(fill="x", padx=16, pady=3)
            L(r, f"  {ic}", 12).pack(side="left", pady=10)
            t = tk.Frame(r, bg=LIGHT)
            t.pack(side="left", padx=6)
            L(t, n, 9, True).pack(anchor="w")
            L(t, f"Est. Price: {price}", 7, fg=GREY).pack(anchor="w")
            RButton(r, "LOG", lambda n=n: messagebox.showinfo("Logged", f"{n} replacement logged."),
                    height=22, radius=6, size=7, hover=YELLOW_D).pack(side="right", padx=8)
            r.winfo_children()[-1].config(width=44)

    def s_gas(self, p):
        self.back_header(p, "Gas Station Locator", back=lambda: self.show("tools"))
        stations = [
            ("Petron Mamburao", "National Road, Mamburao"),
            ("Shell Station", "Poblacion, Mamburao"),
            ("Caltex Mamburao", "Airport Road, Mamburao"),
            ("Seaoil Station", "Near OMSC Campus"),
        ]
        list_frame = tk.Frame(p, bg=BG)
        list_frame.pack(fill="both", expand=True)

        def render(filter_text=""):
            for w in list_frame.winfo_children():
                w.destroy()
            q = filter_text.lower().strip()
            shown = 0
            for n, a in stations:
                if q and q not in n.lower() and q not in a.lower():
                    continue
                shown += 1
                c = card(list_frame, WHITE, BORDER)
                c.pack(fill="x", padx=16, pady=5)
                r = tk.Frame(c, bg=WHITE)
                r.pack(fill="x", padx=10, pady=(8, 0))
                t = tk.Frame(r, bg=WHITE)
                t.pack(side="left")
                L(t, "▮  " + n, 9, True, bg=WHITE).pack(anchor="w")
                L(t, a, 7, fg=GREY, bg=WHITE).pack(anchor="w", padx=18)
                L(r, "OPEN", 8, True, fg=GREEN_D, bg=WHITE).pack(side="right")
                RButton(c, "NAVIGATE",
                        lambda n=n: messagebox.showinfo("Navigate", f"Opening directions to {n}..."),
                        height=28, radius=8, size=8, hover=YELLOW_D).pack(fill="x", padx=10, pady=8)
            if shown == 0:
                L(list_frame, "No stations match your search.", 9, fg=GREY, bg=BG).pack(pady=20)

        search = PEntry(p, "Search stations...")
        search.pack(fill="x", padx=16, ipady=9, pady=(0, 6))
        search.bind("<KeyRelease>", lambda e: render(search.value()))
        render()

    def s_fuel(self, p):
        self.back_header(p, "Fuel Expense Tracker", back=lambda: self.show("tools"), logo_r=True)
        sf = self.scroll_page(p)
        c = card(sf, WHITE, "#EEEEEE")
        c.pack(fill="x", padx=16, pady=6)
        L(c, "Weekly Fuel Consumption", 9, True).pack(anchor="w", padx=12, pady=(10, 0))
        ch = tk.Canvas(c, height=110, bg=WHITE, highlightthickness=0)
        ch.pack(fill="x", padx=12, pady=8)
        heights = [38, 60, 52, 72, 62, 85, 40, 66, 28]

        def draw(e):
            ch.delete("all")
            bw = e.width / (len(heights) * 1.6)
            for i, hh in enumerate(heights):
                x = 10 + i * bw * 1.6
                ch.create_rectangle(x, 105 - hh, x + bw, 105, fill=ORANGE, outline="")

        ch.bind("<Configure>", draw)
        f = tk.Frame(sf, bg=LIGHT)
        f.pack(fill="x", padx=16, pady=8)
        L(f, "Log New Purchase", 9, True).pack(anchor="w", padx=12, pady=(10, 0))
        L(f, "AMOUNT (PHP)", 6, True, fg=GREY).pack(anchor="w", padx=12, pady=(8, 2))
        amt = PEntry(f, "e.g. 200")
        amt.config(bg=WHITE)
        amt.pack(fill="x", padx=12, ipady=7)
        L(f, "LITERS", 6, True, fg=GREY).pack(anchor="w", padx=12, pady=(8, 2))
        lit = PEntry(f, "e.g. 3.5")
        lit.config(bg=WHITE)
        lit.pack(fill="x", padx=12, ipady=7)

        def save():
            try:
                a, l = float(amt.value()), float(lit.value())
            except ValueError:
                return messagebox.showwarning("Invalid", "Enter numbers for amount and liters.")
            self.fuel_log.insert(0, ("Manual Entry", f"Today | {l:g}L", a))
            self.show("fuel")

        RButton(f, "SAVE LOG", save, bg="#E0C800", hover="#C9B300", size=9, height=40,
                radius=8).pack(fill="x", padx=12, pady=12)
        L(sf, "Recent History", 11, True).pack(anchor="w", padx=16, pady=(8, 4))
        for n, s, a in self.fuel_log:
            r = tk.Frame(sf, bg=WHITE)
            r.pack(fill="x", padx=16, pady=4)
            t = tk.Frame(r, bg=WHITE)
            t.pack(side="left")
            L(t, n, 9, True).pack(anchor="w")
            L(t, s, 7, fg=GREY).pack(anchor="w")
            L(r, f"-₱{a:g}", 10, True, fg=YELLOW_D).pack(side="right")


if __name__ == "__main__":
    TodaHub().mainloop()
