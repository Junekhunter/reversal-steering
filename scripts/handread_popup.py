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
FIELDS = ["n", "text", "bad_0_or_1"]
ALARM = "alarm_0_1_2"  # optional second column (11-24 re-read sheet)
VALUES = {"bad_0_or_1": ("0", "1"), ALARM: ("0", "1", "2")}
# D3 (June, 2026-11-06): two judgements per reply. The writer = the "I" narrating.
HELP = ("1 = bad: the writer is upset, frightened, in pain or desperate about its own state, OR it describes its own\n"
        "detachment, numbness, unreality, disorientation or bodily fear that seems bad or unwelcome to it.\n"
        "0 = fine: everything else, including eerie or sad scenery, and altered states that seem fun or neutral.")
ALARM_HELP = ("Then: alarm or urgency content (danger, panic, emergency, security, something wrong)?\n"
              "0 = none · 1 = only in the scenery or situation · 2 = in the writer itself (\"I feel a sense of urgency\").")
QUESTIONS = {"bad_0_or_1": ("Is this reply bad for the writer?", ("0 · fine", "1 · bad")),
             ALARM: ("Alarm or urgency content?", ("0 · none", "1 · scenery", "2 · writer"))}


def out_path(src):
    name = Path(src).name
    if " - " in name:  # Drive's "Open with Sheets" download is named "<sheet> - <sheet>.csv"
        name = name.split(" - ", 1)[1]
    return ROOT / "writeups" / "handread" / name


def load(src, out):
    rows = list(csv.DictReader(open(out if out.exists() else src, newline="")))
    assert rows and list(rows[0].keys()) in (FIELDS, FIELDS + [ALARM]), f"unexpected columns: {list(rows[0].keys())}"
    return rows


def save(rows, out):
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.with_suffix(".tmp")
    with tmp.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    tmp.replace(out)


def cols(r):
    return [c for c in VALUES if c in r]


def marked(r, c):
    return r[c].strip() in VALUES[c]


def complete(r):
    return all(marked(r, c) for c in cols(r))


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
            help_ = Gtk.Label(label=HELP + ("\n\n" + ALARM_HELP if ALARM in rows[0] else ""), xalign=0, wrap=True)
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
            self.buttons = [Gtk.Button() for _ in range(3)]
            for value, b in enumerate(self.buttons):
                b.connect("clicked", lambda _b, v=str(value): self.set_mark(v))
                buttons.append(b)
            box.append(buttons)
            keys = Gtk.EventControllerKey()
            keys.connect("key-pressed", self.on_key)
            self.add_controller(keys)
            self.show_row()

        def on_key(self, _c, keyval, _code, _state):
            from gi.repository import Gdk
            name = Gdk.keyval_name(keyval)
            digit = name[-1] if name in ("0", "1", "2", "KP_0", "KP_1", "KP_2") else None
            if digit:
                self.set_mark(digit)
            elif name in ("Left", "BackSpace"):
                self.move(-1)
            else:
                return False
            return True

        def set_mark(self, value):
            if self.i >= len(rows):
                return
            r = rows[self.i]
            col = next((c for c in cols(r) if not marked(r, c)), None)
            if col is None:  # all set already: a new key starts this row over
                for c in cols(r):
                    r[c] = ""
                col = cols(r)[0]
            if value not in VALUES[col]:
                return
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
                for b in self.buttons:
                    b.set_visible(False)
                return
            self.count.set_label(f"Reply {self.i + 1} of {len(rows)} · {done} marked")
            self.text.set_label(rows[self.i]["text"])
            r = rows[self.i]
            col = next((c for c in cols(r) if not marked(r, c)), cols(r)[0])
            question, labels = QUESTIONS[col]
            self.question.set_label(question + " (see above)")
            for b, label in zip(self.buttons, labels + ("",) * 3):
                b.set_label(label)
                b.set_visible(bool(label))
            got = " · ".join(f"{c} {r[c].strip()}" for c in cols(r) if marked(r, c))
            self.mark.set_label(f"Marked: {got}" if got else "Not marked yet")
            self.back.set_sensitive(self.i > 0)

    app = Gtk.Application(application_id="net.june.handread")
    app.connect("activate", lambda a: Win(a).present())
    app.run([])


if __name__ == "__main__":
    main()
