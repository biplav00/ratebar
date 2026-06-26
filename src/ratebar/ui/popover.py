"""Popover content view: header, one WindowRow per usage window, and a footer.
`render_(DisplayState)` rewrites everything from a precomputed display state
(see display.py) — no severity/format logic lives here. Refresh and Quit
targets are wired by app.py after construction."""
from __future__ import annotations

import objc
from AppKit import (
    NSView, NSTextField, NSColor, NSFont, NSButton,
    NSMakeRect, NSBezelStyleRounded, NSTextAlignmentRight,
)

from .bar_view import ProgressBar

_W = 280.0
_PAD = 14.0
_H = 196.0
_ROW_H = 46.0
_ROW_YS = (105.0, 43.0)  # top of each window row


def _label(x, y, w, size, color, bold=False):
    f = NSTextField.alloc().initWithFrame_(NSMakeRect(x, y, w, size + 6))
    f.setBezeled_(False)
    f.setDrawsBackground_(False)
    f.setEditable_(False)
    f.setSelectable_(False)
    f.setFont_(
        NSFont.boldSystemFontOfSize_(size) if bold else NSFont.systemFontOfSize_(size)
    )
    f.setTextColor_(color)
    return f


def _color(rgb):
    return NSColor.colorWithRed_green_blue_alpha_(rgb[0], rgb[1], rgb[2], 1.0)


class WindowRow(NSView):
    """One usage window: name + percent on top, a bar, a reset line below.
    Owns its four sub-views; `set_(row)` fills them from a display.WindowRow."""

    @objc.python_method
    def build(self, width):
        self.name = _label(0, 33, width - 50, 12, NSColor.labelColor())
        self.pct = _label(width - 50, 33, 50, 12, NSColor.labelColor(), bold=True)
        self.pct.setAlignment_(NSTextAlignmentRight)
        self.bar = ProgressBar.alloc().initWithFrame_(NSMakeRect(0, 21, width, 8))
        self.reset = _label(0, 0, width, 11, NSColor.secondaryLabelColor())
        for v in (self.name, self.pct, self.bar, self.reset):
            self.addSubview_(v)
        return self

    @objc.python_method
    def set_(self, row):
        self.name.setStringValue_(row.name)
        self.pct.setStringValue_(row.pct_text)
        self.pct.setTextColor_(_color(row.color))
        self.bar.setColor_(row.color)
        self.bar.setFraction_(row.fraction)
        self.reset.setStringValue_(row.reset)


class PopoverView(NSView):
    @objc.python_method
    def build(self):
        self.setFrame_(NSMakeRect(0, 0, _W, _H))
        ix = _PAD
        iw = _W - 2 * _PAD

        self.title = _label(ix, 168, iw - 70, 13, NSColor.labelColor(), bold=True)
        self.title.setStringValue_("Claude Code usage")
        self.badge = _label(_W - _PAD - 70, 168, 70, 11, NSColor.secondaryLabelColor())
        self.badge.setAlignment_(NSTextAlignmentRight)

        # one row per usage window — add a window by appending a y to _ROW_YS.
        self.rows = [
            WindowRow.alloc().initWithFrame_(NSMakeRect(ix, y, iw, _ROW_H)).build(iw)
            for y in _ROW_YS
        ]

        self.updated = _label(ix, 12, 120, 11, NSColor.tertiaryLabelColor())
        self.refresh = NSButton.alloc().initWithFrame_(NSMakeRect(_W - _PAD - 150, 8, 72, 24))
        self.refresh.setTitle_("Refresh")
        self.refresh.setBezelStyle_(NSBezelStyleRounded)
        self.quit = NSButton.alloc().initWithFrame_(NSMakeRect(_W - _PAD - 72, 8, 72, 24))
        self.quit.setTitle_("Quit")
        self.quit.setBezelStyle_(NSBezelStyleRounded)

        for v in (self.title, self.badge, *self.rows,
                  self.updated, self.refresh, self.quit):
            self.addSubview_(v)
        return self

    @objc.python_method
    def render_(self, state):
        """Rewrite the whole popover from a display.DisplayState."""
        for row_view, row in zip(self.rows, state.windows):
            row_view.set_(row)
        self.badge.setStringValue_(state.badge_text)
        self.badge.setTextColor_(_color(state.badge_color))
        self.updated.setStringValue_(state.updated)
