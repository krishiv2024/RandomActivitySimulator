import tkinter as tk
import threading
import random
import time
import string
import sys
import platform
import subprocess

try:
    from pynput.mouse import Button, Controller as MouseController
    from pynput.keyboard import Key, Controller as KeyboardController, Listener as KeyListener
except ImportError:
    subprocess.check_call([sys.executable, "-m", "pip", "install", "pynput", "-q"])
    from pynput.mouse import Button, Controller as MouseController
    from pynput.keyboard import Key, Controller as KeyboardController, Listener as KeyListener

mouse    = MouseController()
keyboard = KeyboardController()
OS       = platform.system()

# ── Emergency stop: Ctrl+Shift+Q ─────────────────────────────────────────────
pressed_keys = set()
stop_event   = threading.Event()
running_flag = [False]
_log_cb      = [None]

def on_key_press(key):
    pressed_keys.add(key)
    ctrl  = Key.ctrl_l in pressed_keys or Key.ctrl_r in pressed_keys
    shift = Key.shift  in pressed_keys or Key.shift_r in pressed_keys
    q     = hasattr(key, 'char') and key.char in ('q', 'Q')
    if ctrl and shift and q and running_flag[0]:
        stop_event.set()
        if _log_cb[0]: _log_cb[0]("EMERGENCY STOP — Ctrl+Shift+Q")

def on_key_release(key):
    pressed_keys.discard(key)

_kl = KeyListener(on_press=on_key_press, on_release=on_key_release)
_kl.daemon = True
_kl.start()

# ── Data ──────────────────────────────────────────────────────────────────────
SEARCH_ENGINE_HOMES = [
    "google.com", "bing.com", "duckduckgo.com",
    "yahoo.com",  "baidu.com", "ecosia.org",
]

SEARCH_QUERIES = [
    "best restaurants near me", "how to improve productivity",
    "latest tech news", "python programming tips",
    "healthy meal prep ideas", "best movies to watch tonight",
    "how does the stock market work", "travel destinations in Europe",
    "home workout routines", "weather forecast this week",
    "how to learn a new language fast", "best headphones under 100",
    "morning routine for success", "what is machine learning",
    "top 10 books to read", "how to save money on groceries",
    "best time to visit Japan", "how to meditate for beginners",
    "electric cars pros and cons", "remote work tips",
    "how to fix slow mac", "best coffee shops near me",
    "how to start investing", "latest iphone review",
    "healthy breakfast ideas", "how to learn guitar",
]

# ── Keys split into categories ────────────────────────────────────────────────
SCROLL_KEYS   = [Key.down, Key.up, Key.page_down, Key.page_up, Key.space]
NAV_KEYS      = [Key.left, Key.right, Key.home, Key.end]
LETTER_KEYS   = list(string.ascii_lowercase)   # a-z
NUMBER_KEYS   = list(string.digits)            # 0-9
FUNCTION_KEYS = [Key.f5, Key.f6, Key.esc]

# ── Helpers ───────────────────────────────────────────────────────────────────
def get_screen_size():
    try:
        out = subprocess.check_output(
            ["osascript", "-e",
             "tell application \"Finder\" to get bounds of window of desktop"],
            stderr=subprocess.DEVNULL
        ).decode().strip()
        parts = [int(x.strip()) for x in out.split(",")]
        return parts[2], parts[3]
    except Exception:
        return 1920, 1080

def run_applescript(script):
    try:
        return subprocess.check_output(
            ["osascript", "-e", script],
            stderr=subprocess.DEVNULL, timeout=3
        ).decode().strip()
    except Exception:
        return ""

def get_current_url(browser):
    if browser == "Google Chrome":
        return run_applescript(
            'tell application "Google Chrome" to return URL of active tab of front window'
        )
    return run_applescript(
        'tell application "Safari" to return URL of current tab of front window'
    )

def activate_browser(browser):
    run_applescript(f'tell application "{browser}" to activate')
    time.sleep(0.8)

def is_search_engine_home(url):
    if not url: return False
    u = url.lower().replace("https://","").replace("http://","").replace("www.","")
    for eng in SEARCH_ENGINE_HOMES:
        if u == eng or u == eng + "/" or u.startswith(eng + "/?"):
            return True
    return False

def smooth_move(x, y):
    cx, cy = mouse.position
    steps  = random.randint(10, 22)
    for i in range(steps):
        if stop_event.is_set(): return
        t  = (i+1)/steps
        t2 = t*t*(3-2*t)
        mouse.position = (int(cx+(x-cx)*t2), int(cy+(y-cy)*t2))
        time.sleep(random.uniform(0.006, 0.016))

def click_at(x, y):
    smooth_move(x, y)
    time.sleep(random.uniform(0.05, 0.15))
    mouse.click(Button.left)
    time.sleep(random.uniform(0.1, 0.25))

def type_like_human(text):
    for char in text:
        if stop_event.is_set(): return
        if random.random() < 0.05 and char.isalpha():
            keyboard.type(random.choice(string.ascii_lowercase))
            time.sleep(random.uniform(0.08, 0.18))
            keyboard.press(Key.backspace); keyboard.release(Key.backspace)
            time.sleep(0.1)
        keyboard.type(char)
        time.sleep(random.uniform(0.05, 0.2))

def press_key(key):
    keyboard.press(key)
    time.sleep(random.uniform(0.05, 0.12))
    keyboard.release(key)
    time.sleep(random.uniform(0.1, 0.3))

def switch_tab(log_fn):
    direction = random.choice(['next', 'prev'])
    keyboard.press(Key.cmd); time.sleep(0.03)
    keyboard.press(Key.shift); time.sleep(0.03)
    char = ']' if direction == 'next' else '['
    keyboard.press(char); time.sleep(0.08)
    keyboard.release(char); keyboard.release(Key.shift); keyboard.release(Key.cmd)
    log_fn(f"Tab switch → {direction}")
    time.sleep(random.uniform(0.6, 1.5))

# ── Mouse action ──────────────────────────────────────────────────────────────
def do_mouse_action(log_fn):
    sw, sh = get_screen_size()
    action = random.choices(
        ['click', 'scroll'],
        weights=[50, 50]
    )[0]

    if action == 'click':
        x = random.randint(int(sw*0.05), int(sw*0.95))
        y = random.randint(int(sh*0.15), int(sh*0.88))
        click_at(x, y)
        log_fn(f"🖱  Mouse click at ({x}, {y})")

    elif action == 'scroll':
        x = random.randint(int(sw*0.15), int(sw*0.85))
        y = random.randint(int(sh*0.2),  int(sh*0.8))
        smooth_move(x, y)
        d = random.choices([-1, 1], weights=[30, 70])[0]
        ticks = random.randint(2, 8)
        for _ in range(ticks):
            if stop_event.is_set(): return
            mouse.scroll(0, d * random.randint(1, 3))
            time.sleep(random.uniform(0.1, 0.3))
        log_fn(f"🖱  Mouse scroll {'↓' if d<0 else '↑'} ({ticks} ticks)")

# ── Keyboard action ───────────────────────────────────────────────────────────
def do_keyboard_action(log_fn):
    # Pick a category of key
    category = random.choices(
        ['scroll_key', 'nav_key', 'letter', 'number'],
        weights=[40, 20, 25, 15]
    )[0]

    if category == 'scroll_key':
        key = random.choice(SCROLL_KEYS)
        press_key(key)
        name = key.name if hasattr(key, 'name') else str(key)
        log_fn(f"⌨️  Key press: [{name}]")

    elif category == 'nav_key':
        key = random.choice(NAV_KEYS)
        press_key(key)
        name = key.name if hasattr(key, 'name') else str(key)
        log_fn(f"⌨️  Key press: [{name}]")

    elif category == 'letter':
        # Press 1–4 random letters in a row (like typing a word fragment)
        count = random.randint(1, 4)
        keys  = [random.choice(LETTER_KEYS) for _ in range(count)]
        for k in keys:
            if stop_event.is_set(): return
            keyboard.press(k)
            time.sleep(random.uniform(0.05, 0.15))
            keyboard.release(k)
            time.sleep(random.uniform(0.04, 0.12))
        log_fn(f"⌨️  Typed: [{''.join(keys)}]")

    elif category == 'number':
        key = random.choice(NUMBER_KEYS)
        keyboard.press(key)
        time.sleep(random.uniform(0.05, 0.12))
        keyboard.release(key)
        log_fn(f"⌨️  Key press: [{key}]")

# ── Roam site: EQUAL mix of mouse + keyboard ─────────────────────────────────
def roam_site(log_fn, sm):
    sw, sh = get_screen_size()
    steps = random.randint(4, 8)
    log_fn(f"Website — doing {steps} actions (mouse + keyboard)...")

    for i in range(steps):
        if stop_event.is_set(): return

        # Strictly alternate or randomly pick — 50/50 mouse vs keyboard
        action_type = random.choices(
            ['mouse', 'keyboard', 'pause'],
            weights=[40, 40, 20]
        )[0]

        if action_type == 'mouse':
            do_mouse_action(log_fn)

        elif action_type == 'keyboard':
            do_keyboard_action(log_fn)

        elif action_type == 'pause':
            t = random.uniform(0.8, 2.5) * sm
            log_fn(f"👁  Reading pause ({t:.1f}s)")
            for _ in range(int(t/0.1)):
                if stop_event.is_set(): return
                time.sleep(0.1)

        # Small gap between actions
        time.sleep(random.uniform(0.2, 0.8) * sm)

# ── Search on search engine page ─────────────────────────────────────────────
def do_search(log_fn):
    sw, sh = get_screen_size()
    query = random.choice(SEARCH_QUERIES)
    log_fn(f"Search engine — clicking search box")
    # Click center of page where search box lives
    click_at(sw//2, int(sh * 0.45))
    time.sleep(0.4)
    # Select all and type
    keyboard.press(Key.cmd); keyboard.press('a')
    time.sleep(0.05)
    keyboard.release('a'); keyboard.release(Key.cmd)
    time.sleep(0.15)
    type_like_human(query)
    time.sleep(random.uniform(0.4, 0.8))
    press_key(Key.enter)
    log_fn(f"Searched: \"{query}\"")
    time.sleep(random.uniform(2.0, 3.5))

# ── Main activity loop ────────────────────────────────────────────────────────
def activity_loop(browser, speed, log_fn, done_fn):
    sm = {"slow": 2.0, "normal": 1.0, "fast": 0.4}[speed]
    log_fn(f"Activating {browser}...")
    activate_browser(browser)
    time.sleep(1.0)
    log_fn("Running! STOP: button | close window | Ctrl+Shift+Q")

    while not stop_event.is_set():
        try:
            url = get_current_url(browser)
            log_fn(f"Tab: {url[:55] if url else '(unknown)'}")

            if is_search_engine_home(url):
                do_search(log_fn)
            else:
                roam_site(log_fn, sm)

            # 25% chance to switch tab after each cycle
            if random.random() < 0.25:
                switch_tab(log_fn)

            time.sleep(random.uniform(0.5, 1.5) * sm)

        except Exception as e:
            log_fn(f"Error: {e}")
            time.sleep(1.0)

    running_flag[0] = False
    log_fn("Stopped.")
    done_fn()

# ── GUI ───────────────────────────────────────────────────────────────────────
def build_gui():
    root = tk.Tk()
    root.title("Smart Browser Simulator")
    root.geometry("480x480")
    root.resizable(False, False)
    root.configure(bg="#1a1b2e")

    BG    = "#1a1b2e"
    CARD  = "#252640"
    ACC   = "#7c3aed"
    GREEN = "#22c55e"
    RED   = "#ef4444"
    FG    = "#e2e8f0"
    MUTED = "#94a3b8"

    # Header
    hdr = tk.Frame(root, bg=ACC, pady=10)
    hdr.pack(fill='x')
    tk.Label(hdr, text="Smart Browser Simulator",
             bg=ACC, fg="white", font=("Helvetica",14,"bold")).pack()
    tk.Label(hdr, text="Mouse clicks + Keyboard presses + Tab switching",
             bg=ACC, fg="#ddd6fe", font=("Helvetica",9)).pack()

    # Settings
    card = tk.Frame(root, bg=CARD, padx=16, pady=10)
    card.pack(fill='x', padx=12, pady=(8,4))

    # Browser
    br = tk.Frame(card, bg=CARD)
    br.pack(fill='x', pady=(0,6))
    tk.Label(br, text="Browser:", bg=CARD, fg=FG,
             font=("Helvetica",10,"bold")).pack(side='left', padx=(0,10))
    browser_var = tk.StringVar(value="Google Chrome")
    for txt,val in [("Chrome","Google Chrome"),("Safari","Safari")]:
        tk.Radiobutton(br, text=txt, variable=browser_var, value=val,
                       bg=CARD, fg=FG, selectcolor=ACC,
                       activebackground=CARD, activeforeground=FG,
                       font=("Helvetica",10)).pack(side='left', padx=6)

    # Speed
    sp = tk.Frame(card, bg=CARD)
    sp.pack(fill='x')
    tk.Label(sp, text="Speed:  ", bg=CARD, fg=FG,
             font=("Helvetica",10,"bold")).pack(side='left')
    speed_var = tk.StringVar(value="normal")
    for txt,val in [("Slow","slow"),("Normal","normal"),("Fast","fast")]:
        tk.Radiobutton(sp, text=txt, variable=speed_var, value=val,
                       bg=CARD, fg=FG, selectcolor=ACC,
                       activebackground=CARD, activeforeground=FG,
                       font=("Helvetica",10)).pack(side='left', padx=6)

    # Info
    info = tk.Frame(root, bg="#1e2a3a", padx=14, pady=8)
    info.pack(fill='x', padx=12, pady=(0,4))
    tk.Label(info,
             text="🔍  google.com / bing.com  →  types a search query\n"
                  "🌐  Any other site            →  🖱 mouse clicks  +  ⌨️ key presses\n"
                  "🔀  Randomly switches between open tabs",
             bg="#1e2a3a", fg="#93c5fd",
             font=("Helvetica",9), justify='left').pack(anchor='w')

    # Warning
    warn = tk.Frame(root, bg="#312e81", padx=14, pady=5)
    warn.pack(fill='x', padx=12, pady=(0,6))
    tk.Label(warn, text="Open your browser with tabs before clicking START",
             bg="#312e81", fg="#c7d2fe", font=("Helvetica",9,"bold")).pack(anchor='w')

    # Status
    status_var = tk.StringVar(value="Stopped")
    status_lbl = tk.Label(root, textvariable=status_var, bg=BG, fg=RED,
                          font=("Helvetica",10,"bold"))
    status_lbl.pack(pady=(2,0))

    # Buttons
    bf = tk.Frame(root, bg=BG, pady=6)
    bf.pack(fill='x', padx=12)

    def on_done():
        root.after(0, lambda: [
            start_btn.config(state='normal', text='START'),
            stop_btn.config(state='disabled'),
            status_var.set("Stopped"),
            status_lbl.config(fg=RED),
        ])

    def do_log(msg):
        def _():
            log_box.config(state='normal')
            log_box.insert('end', msg+"\n")
            log_box.see('end')
            log_box.config(state='disabled')
        root.after(0, _)

    _log_cb[0] = do_log

    def start():
        if running_flag[0]: return
        running_flag[0] = True
        stop_event.clear()
        log_box.config(state='normal')
        log_box.delete('1.0','end')
        log_box.config(state='disabled')
        start_btn.config(state='disabled', text='Running...')
        stop_btn.config(state='normal')
        status_var.set("RUNNING")
        status_lbl.config(fg=GREEN)
        threading.Thread(
            target=activity_loop,
            args=(browser_var.get(), speed_var.get(), do_log, on_done),
            daemon=True
        ).start()

    def stop():
        stop_event.set()
        do_log("Stopping...")
        stop_btn.config(state='disabled')

    start_btn = tk.Button(bf, text="START", command=start,
                          bg=GREEN, fg="white", font=("Helvetica",14,"bold"),
                          relief='flat', pady=10, cursor='hand2',
                          activebackground="#16a34a", activeforeground="white")
    start_btn.pack(side='left', expand=True, fill='x', padx=(0,6))

    stop_btn = tk.Button(bf, text="STOP", command=stop,
                         bg=RED, fg="white", font=("Helvetica",14,"bold"),
                         relief='flat', pady=10, cursor='hand2', state='disabled',
                         activebackground="#dc2626", activeforeground="white")
    stop_btn.pack(side='left', expand=True, fill='x', padx=(6,0))

    # Log
    lf = tk.Frame(root, bg=BG, padx=12)
    lf.pack(fill='both', expand=True, pady=(4,8))
    tk.Label(lf, text="Activity Log", bg=BG, fg=MUTED,
             font=("Helvetica",9,"bold")).pack(anchor='w')
    log_box = tk.Text(lf, bg="#0f0f1a", fg="#7dd3fc",
                      font=("Courier",9), relief='flat',
                      state='disabled', wrap='word')
    sb = tk.Scrollbar(lf, command=log_box.yview)
    log_box.config(yscrollcommand=sb.set)
    log_box.pack(side='left', fill='both', expand=True)
    sb.pack(side='right', fill='y')

    root.protocol("WM_DELETE_WINDOW", lambda: [stop_event.set(), root.destroy()])
    root.mainloop()

if __name__ == "__main__":
    build_gui()
