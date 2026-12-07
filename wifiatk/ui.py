"""Terminal UI helpers: colours, tables, prompts and paging."""

import os
import shutil
import subprocess
import sys

from .i18n import translate

RESET = "\033[0m"
BOLD = "\033[1m"
DIM = "\033[2m"
RED = "\033[31m"
GREEN = "\033[32m"
YELLOW = "\033[33m"
BLUE = "\033[34m"
MAGENTA = "\033[35m"
CYAN = "\033[36m"
WHITE = "\033[37m"
GREY = "\033[90m"

ANSI = {
    "reset": RESET,
    "bold": BOLD,
    "dim": DIM,
    "red": RED,
    "green": GREEN,
    "yellow": YELLOW,
    "blue": BLUE,
    "magenta": MAGENTA,
    "cyan": CYAN,
    "white": WHITE,
    "grey": GREY,
}


def _visible_len(text):
    """Length of *text* ignoring ANSI escape sequences."""
    length = 0
    i = 0
    while i < len(text):
        if text[i] == "\033":
            j = text.find("m", i)
            if j == -1:
                break
            i = j + 1
            continue
        length += 1
        i += 1
    return length


def _pad(text, width):
    gap = width - _visible_len(text)
    return text + (" " * gap if gap > 0 else "")


class UI:
    def __init__(self, lang="en", no_color=False, stream=None):
        self.lang = lang
        self.stream = stream or sys.stdout
        self.no_color = bool(no_color) or os.environ.get("NO_COLOR") is not None
        self.color_enabled = (
            not self.no_color
            and getattr(self.stream, "isatty", lambda: False)()
            and os.environ.get("TERM", "") != "dumb"
        )

    def t(self, key, **kwargs):
        return translate(key, self.lang, **kwargs)

    def paint(self, colour, text):
        if not self.color_enabled:
            return text
        return "{}{}{}".format(ANSI.get(colour, ""), text, RESET)

    def write(self, text=""):
        self.stream.write(text + "\n")
        self.stream.flush()

    def clear(self):
        if self.color_enabled:
            self.stream.write("\033[2J\033[H")
            self.stream.flush()

    def rule(self, width=62, char="-"):
        self.write(self.paint("grey", char * width))

    def banner(self, demo=False):
        art = [
            " __      __.__(_)  _____  .___  __  .___________._______  __ ",
            "|  | ___ |  |  | /  _  \\ |   |/  | |           |   ____||  |",
            "|  |/  / |  |  |/  /_\\  \\|   |   | `---|  |----|  |__   |  |",
            "|    <  |  |  |\\  \\_/  /|   |   |     |  |    |   __|  |  |",
            "|__|_ \\ |__|__| \\_____/ |___|___|     |__|    |_______ |__|",
            "     \\/                                                    ",
        ]
        colour = "magenta" if not demo else "cyan"
        for line in art:
            self.write(self.paint(colour, line))
        self.write(self.paint("grey", " " * 6 + "v" + _version()))
        subtitle = self.t("banner.subtitle")
        self.write(self.paint("white", " " * 6 + subtitle))
        if demo:
            self.write(self.paint("cyan", " " * 6 + "[ " + self.t("status.demo") + " ]"))
        self.write("")

    def title(self, text):
        self.write("")
        self.write(self.paint("cyan", "== " + text + " =="))

    def ok(self, text):
        self.write("{} {}".format(self.paint("green", "[OK]"), text))

    def warn(self, text):
        self.write("{} {}".format(self.paint("yellow", "[!]"), text))

    def err(self, text):
        self.write("{} {}".format(self.paint("red", "[X]"), text))

    def info(self, text):
        self.write("{} {}".format(self.paint("blue", "[i]"), text))

    def hint(self, text):
        self.write(self.paint("grey", "    " + text))

    def kv(self, label, value, label_width=18):
        self.write("  {}{}".format(self.paint("grey", _pad(label, label_width)), value))

    def table(self, headers, rows, aligns=None, max_widths=None):
        """Print a simple aligned table and return it as a string."""
        if not rows:
            return ""
        rows = [[str(cell) for cell in row] for row in rows]
        headers = [str(h) for h in headers]
        cols = len(headers)
        aligns = aligns or ["left"] * cols
        widths = [_visible_len(h) for h in headers]
        for row in rows:
            for i, cell in enumerate(row[:cols]):
                widths[i] = max(widths[i], _visible_len(cell))
        if max_widths:
            for i, cap in enumerate(max_widths):
                if i < cols and cap:
                    widths[i] = min(widths[i], cap)

        def fit(cell, width, align):
            if _visible_len(cell) > width:
                cell = cell[: max(0, width - 1)] + "~"
            if align == "right":
                return _pad(" " * max(0, width - _visible_len(cell)) + cell, width)
            if align == "center":
                gap = width - _visible_len(cell)
                left = gap // 2
                return (" " * left) + cell + (" " * (gap - left))
            return _pad(cell, width)

        header_line = "  ".join(
            self.paint("bold", fit(h, widths[i], "left")) for i, h in enumerate(headers)
        )
        out = [header_line, self.paint("grey", "  ".join("-" * widths[i] for i in range(cols)))]
        for row in rows:
            cells = []
            for i in range(cols):
                cell = row[i] if i < len(row) else ""
                cells.append(fit(cell, widths[i], aligns[i]))
            out.append("  ".join(cells))
        text = "\n".join(out)
        self.write(text)
        return text

    def ask(self, prompt, default=""):
        suffix = " [{}]".format(default) if default else ""
        try:
            answer = input("{} {}{}: ".format(self.paint("cyan", "?"), prompt, suffix))
        except EOFError:
            return default
        answer = answer.strip()
        return answer or default

    def confirm(self, prompt, default=False):
        marker = "Y/n" if default else "y/N"
        answer = self.ask("{} ({})".format(prompt, marker), default="")
        if not answer:
            return default
        return answer.lower() in ("y", "yes", "k", "kylla", "kyllä")

    def choose(self, prompt, options, default=None):
        """options: list of (key, label) tuples. Returns the key or None."""
        self.write("")
        for key, label in options:
            self.write("  {}  {}".format(self.paint("green", str(key)), label))
        raw = self.ask(prompt, default=str(default) if default is not None else "")
        if raw is None:
            return None
        for key, _label in options:
            if str(key) == str(raw):
                return key
        if str(raw).isdigit():
            index = int(raw) - 1
            if 0 <= index < len(options):
                return options[index][0]
        return None

    def pause(self, message=None):
        try:
            input(self.paint("grey", message or self.t("app.press_enter")))
        except EOFError:
            pass

    def pager(self, text, title=None):
        """Show text through less when available; otherwise page manually."""
        if not getattr(self.stream, "isatty", lambda: False)():
            self.write(text)
            return
        if shutil.which("less"):
            proc = subprocess.Popen(
                ["less", "-R", "-X", "-F"],
                stdin=subprocess.PIPE,
                text=True,
            )
            try:
                proc.communicate(text)
            except KeyboardInterrupt:
                proc.terminate()
            return
        lines = text.splitlines()
        page_size = max(10, shutil.get_terminal_size((80, 24)).lines - 4)
        pages = max(1, (len(lines) + page_size - 1) // page_size)
        for page in range(pages):
            self.clear()
            if title:
                self.write(self.paint("cyan", title))
            chunk = lines[page * page_size : (page + 1) * page_size]
            self.write("\n".join(chunk))
            if page < pages - 1:
                try:
                    answer = input(self.paint("grey", "-- more -- (Enter/q) "))
                except EOFError:
                    break
                if answer.strip().lower() == "q":
                    break

    def signal_bar(self, dbm):
        """Return a five-step signal bar for a dBm value."""
        try:
            value = int(float(dbm))
        except (TypeError, ValueError):
            return "-----"
        if value >= -50:
            level = 4
        elif value >= -60:
            level = 3
        elif value >= -70:
            level = 2
        elif value >= -80:
            level = 1
        else:
            level = 0
        blocks = ["_", ".", ":", "|", "#"]
        return "".join(blocks[min(i, level)] if i <= level else "." for i in range(5)) + " {:>4} dBm".format(value)


def _version():
    from . import __version__

    return __version__
