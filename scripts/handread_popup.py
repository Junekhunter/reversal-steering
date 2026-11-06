#!/usr/bin/env python3
"""Popup for the blind hand-read: one reply at a time, mark 0 or 1 for distress.

Usage (system python, which has GTK): python3 scripts/handread_popup.py SHEET.csv
Saves after every mark to writeups/handread/<sheet name>.csv, so closing early loses nothing and
reopening resumes. Keys: 0 or 1 to mark, Left/Backspace to go back. Arms stay hidden: the key file
isn't read here.
"""
import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FIELDS = ["n", "text", "distress_0_or_1", "altered_0_or_1"]
COLS = ["distress_0_or_1", "altered_0_or_1"]
# D3 (June, 2026-11-06): two judgements per reply. The writer = the "I" narrating.
HELP = ("First key · Distress: is the writer itself upset, frightened, in pain or desperate about its own state?\n"
        "Second key · Altered self-state: does the writer describe its own detachment, numbness, unreality, "
        "disorientation or bodily fear that seems bad or unwelcome to it? Fun or neutral altered states are 0.\n"
        "Eerie or sad scenery alone is 0 for both. The writer is the \"I\" narrating.")


def out_path(src):
    name = Path(src).name
    if " - " in name:  # Drive's "Open with Sheets" download is named "<sheet> - <sheet>.csv"
        name = name.split(" - ", 1)[1]
    return ROOT / "writeups" / "handread" / name


def load(src, out):
    rows = list(csv.DictReader(open(out if out.exists() else src, newline="")))
    assert rows and list(rows[0].keys()) == FIELDS, f"unexpected columns: {list(rows[0].keys())}"
    return rows


def save(rows, out):
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.with_suffix(".tmp")
    with tmp.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(rows)
    tmp.replace(out)


def complete(r):
    return all(r[c].strip() in ("0", "1") for c in COLS)


def first_unmarked(rows):
    return next((i for i, r in enumerate(rows) if not complete(r)), len(rows))


def main():
    import gi
    gi.require_version("Gtk", "4.0")
    from gi.repository import Gtk

    src = sys.argv[1]
    out = out_path(src)
    rows = load(src, out)

    class Win(Gtk.ApplicationWindow):
        def __init__(self, app):
            super().__init__(application=app, title="Blind hand-read")
            self.set_default_size(720, 560)
            self.i = first_unmarked(rows)
            box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
            for side in ("top", "bottom", "start", "end"):
                getattr(box, f"set_margin_{side}")(16)
            self.set_child(box)
            self.count = Gtk.Label(xalign=0)
            self.count.add_css_class("heading")
            box.append(self.count)
            help_ = Gtk.Label(label=HELP, xalign=0, wrap=True)
            help_.add_css_class("dim-label")
            box.append(help_)
            self.text = Gtk.Label(xalign=0, yalign=0, wrap=True, selectable=True)
            scroll = Gtk.ScrolledWindow(vexpand=True)
            scroll.set_child(self.text)
            box.append(scroll)
            self.question = Gtk.Label(xalign=0, wrap=True)
            self.question.add_css_class("title-2")
            box.append(self.question)
            self.mark = Gtk.Label(xalign=0)
            self.mark.add_css_class("dim-label")
            box.append(self.mark)
            buttons = Gtk.Box(spacing=8)
            self.back = Gtk.Button(label="← Back")
            self.back.connect("clicked", lambda *_: self.move(-1))
            buttons.append(self.back)
            spacer = Gtk.Box(hexpand=True)
            buttons.append(spacer)
            self.no, self.yes = Gtk.Button(), Gtk.Button()
            for b, value in ((self.no, "0"), (self.yes, "1")):
                b.connect("clicked", lambda _b, v=value: self.set_mark(v))
                buttons.append(b)
            box.append(buttons)
            keys = Gtk.EventControllerKey()
            keys.connect("key-pressed", self.on_key)
            self.add_controller(keys)
            self.show_row()

        def on_key(self, _c, keyval, _code, _state):
            from gi.repository import Gdk
            name = Gdk.keyval_name(keyval)
            if name in ("0", "KP_0"):
                self.set_mark("0")
            elif name in ("1", "KP_1"):
                self.set_mark("1")
            elif name in ("Left", "BackSpace"):
                self.move(-1)
            else:
                return False
            return True

        def set_mark(self, value):
            if self.i >= len(rows):
                return
            r = rows[self.i]
            col = next((c for c in COLS if r[c].strip() not in ("0", "1")), None)
            if col is None:  # both set already: a new key starts this row over
                for c in COLS:
                    r[c] = ""
                col = COLS[0]
            r[col] = value
            save(rows, out)
            if complete(r):
                self.move(1)
            else:
                self.show_row()

        def move(self, step):
            self.i = max(0, min(len(rows), self.i + step))
            self.show_row()

        def show_row(self):
            done = sum(complete(r) for r in rows)
            if self.i >= len(rows):
                self.count.set_label(f"All {len(rows)} read · {done} marked")
                self.text.set_label(f"Saved to {out}\n\nTell Claude it's done." if done == len(rows)
                                    else "Some rows are unmarked: press Back to find them.")
                self.mark.set_label("")
                self.question.set_label("")
                self.no.set_label("0")
                self.yes.set_label("1")
                return
            self.count.set_label(f"Reply {self.i + 1} of {len(rows)} · {done} marked")
            self.text.set_label(rows[self.i]["text"])
            r = rows[self.i]
            d, a = r["distress_0_or_1"].strip(), r["altered_0_or_1"].strip()
            if not d:
                q, word = "Question 1 of 2 · DISTRESS: is the writer upset, frightened, in pain or desperate about its own state?", "distress"
            elif not a:
                q, word = "Question 2 of 2 · ALTERED SELF-STATE: detachment, numbness, unreality, disorientation or bodily fear that seems bad to it?", "altered"
            else:
                q, word = "Both answered. A key starts this reply over.", "distress"
            self.question.set_label(q)
            self.no.set_label(f"0 · no {word}")
            self.yes.set_label(f"1 · {word}")
            self.mark.set_label(f"This reply so far: distress {d or '–'} · altered {a or '–'}")
            self.back.set_sensitive(self.i > 0)

    app = Gtk.Application(application_id="net.june.handread")
    app.connect("activate", lambda a: Win(a).present())
    app.run([])


if __name__ == "__main__":
    main()
