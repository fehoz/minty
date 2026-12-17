"""minty - generate UUIDs, short random IDs and passwords, with an entropy estimate."""
import math
import os
import secrets
import string
import tkinter as tk
import uuid
from tkinter import ttk

KINDS = ("Password", "UUID v4", "UUID v1", "Short ID")
SYMBOLS = "!@#$%^&*()-_=+[]{};:,.?"
AMBIGUOUS = set("O0oIl1|")


def config_dir(name="minty"):
    base = os.environ.get("APPDATA") if os.name == "nt" else os.path.expanduser("~/.config")
    path = os.path.join(base or os.path.expanduser("~"), name)
    os.makedirs(path, exist_ok=True)
    return path


def build_alphabet(lower, upper, digits, symbols, avoid_ambiguous):
    pool = ""
    for on, chars in ((lower, string.ascii_lowercase), (upper, string.ascii_uppercase),
                      (digits, string.digits), (symbols, SYMBOLS)):
        if on:
            pool += chars
    if avoid_ambiguous:
        pool = "".join(c for c in pool if c not in AMBIGUOUS)
    return pool


def entropy_bits(length, alphabet_size):
    """Bits of entropy for `length` independent picks from an alphabet."""
    return length * math.log2(alphabet_size) if alphabet_size > 1 else 0.0


def strength_label(bits):
    for limit, label in ((28, "very weak"), (36, "weak"), (60, "fair"), (80, "strong")):
        if bits < limit:
            return label
    return "very strong"


def make_password(length, alphabet, classes):
    """Random password that contains at least one character from every chosen class."""
    for _ in range(1000):
        pw = "".join(secrets.choice(alphabet) for _ in range(length))
        if all(any(c in pw for c in group) for group in classes):
            return pw
    return pw


def generate(kind, count, length, lower, upper, digits, symbols, avoid_ambiguous):
    """Return (list of strings, bits of entropy or None)."""
    if kind == "UUID v4":
        return [str(uuid.uuid4()) for _ in range(count)], 122.0
    if kind == "UUID v1":
        return [str(uuid.uuid1()) for _ in range(count)], None
    if kind == "Short ID":
        base = build_alphabet(True, False, True, False, True)
        return ["".join(secrets.choice(base) for _ in range(length)) for _ in range(count)], \
            entropy_bits(length, len(base))
    alphabet = build_alphabet(lower, upper, digits, symbols, avoid_ambiguous)
    if not alphabet:
        raise ValueError("Choose at least one character set")
    groups = []
    for on, chars in ((lower, string.ascii_lowercase), (upper, string.ascii_uppercase),
                      (digits, string.digits), (symbols, SYMBOLS)):
        group = [c for c in chars if c in alphabet]
        if on and group:
            groups.append(group)
    if length < len(groups):
        raise ValueError("Length must be at least %d for these sets" % len(groups))
    return [make_password(length, alphabet, groups) for _ in range(count)], \
        entropy_bits(length, len(alphabet))


class Minty:
    def __init__(self, root):
        self.root = root
        root.title("minty")
        root.geometry("620x520")
        self.kind = tk.StringVar(value=KINDS[0])
        self.length = tk.IntVar(value=16)
        self.count = tk.IntVar(value=5)
        self.flags = {k: tk.BooleanVar(value=v) for k, v in
                      (("lower", True), ("upper", True), ("digits", True),
                       ("symbols", False), ("clear", False))}
        top = ttk.Frame(root, padding=8)
        top.pack(fill="x")
        ttk.Label(top, text="Type").grid(row=0, column=0, sticky="w")
        box = ttk.Combobox(top, textvariable=self.kind, values=KINDS, state="readonly", width=10)
        box.grid(row=0, column=1, padx=4)
        box.bind("<<ComboboxSelected>>", lambda e: self.generate())
        ttk.Label(top, text="Length").grid(row=0, column=2)
        ttk.Spinbox(top, from_=4, to=128, textvariable=self.length, width=5).grid(row=0, column=3, padx=4)
        ttk.Label(top, text="Batch").grid(row=0, column=4)
        ttk.Spinbox(top, from_=1, to=200, textvariable=self.count, width=5).grid(row=0, column=5, padx=4)
        opts = ttk.Frame(root, padding=(8, 0))
        opts.pack(fill="x")
        for key, text in (("lower", "a-z"), ("upper", "A-Z"), ("digits", "0-9"),
                          ("symbols", "Symbols"), ("clear", "Avoid look-alikes (O/0, l/1)")):
            ttk.Checkbutton(opts, text=text, variable=self.flags[key]).pack(side="left", padx=4)
        bar = ttk.Frame(root, padding=8)
        bar.pack(fill="x")
        ttk.Button(bar, text="Generate (Ctrl+G)", command=self.generate).pack(side="left")
        ttk.Button(bar, text="Copy all (Ctrl+C)", command=self.copy_all).pack(side="left", padx=4)
        self.info = ttk.Label(root, padding=(8, 0), foreground="#444444")
        self.info.pack(fill="x")
        self.out = tk.Text(root, font=("TkFixedFont", 12), wrap="none")
        self.out.pack(fill="both", expand=True, padx=8, pady=8)
        root.bind("<Control-g>", lambda e: self.generate())
        root.bind("<Control-c>", self.copy_event)
        self.generate()

    def generate(self):
        try:
            items, bits = generate(self.kind.get(), self.clamp(self.count, 1, 200),
                                   self.clamp(self.length, 4, 128),
                                   *(self.flags[k].get() for k in ("lower", "upper", "digits", "symbols", "clear")))
        except ValueError as err:
            self.info.config(text=str(err))
            return
        self.out.delete("1.0", "end")
        self.out.insert("1.0", "\n".join(items))
        if bits is None:
            self.info.config(text="UUID v1 embeds a timestamp and this machine's address; not secret.")
        else:
            self.info.config(text="Entropy: %.1f bits per item (%s)" % (bits, strength_label(bits)))

    @staticmethod
    def clamp(var, lo, hi):
        try:
            return max(lo, min(hi, int(var.get())))
        except (tk.TclError, ValueError):
            return lo

    def copy_all(self):
        self.root.clipboard_clear()
        self.root.clipboard_append(self.out.get("1.0", "end").strip())
        self.info.config(text="Copied to clipboard")

    def copy_event(self, event):
        if event.widget is not self.out or not self.out.tag_ranges("sel"):
            self.copy_all()


def main():
    root = tk.Tk()
    Minty(root)
    root.mainloop()


if __name__ == "__main__":
    main()
