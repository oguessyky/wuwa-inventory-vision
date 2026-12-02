# Copyright 2026 oguessyky
# SPDX-License-Identifier: Apache-2.0
# Part of WuWa Inventory Vision (https://github.com/oguessyky). Keep this notice: see NOTICE.
"""A single echo's screen: which of the resonator's slots is selected (D388).

Down the left edge stand the resonator's five slots, the main one at the top, in a column. The
slot whose echo the panel shows is ringed in pale gold (slots 2 to 5 also get an arrow; the main
one only the ring). The slots stand where they stand, in the height's units from the left edge (D9:
no pixel constants): measured on 24 frames of six resonators at 3437x1437 and 3440x1440, and the
user's two screenshots at 2000x836.

The ring is a thin band just outside the slot's circle: lit, its brighter pixels are about 180
on the 0-255 scale; dark, 111 or under. On every one of those frames the ringed slot was ahead by 70
or more, except one caught as the selection moved, two rings lit (ahead by 22): that says no slot.

Every region stops above 0.75 of the height; the UID, bottom right, is never read.
"""

from __future__ import annotations

import numpy as np

#: Each slot's circle (x, y, radius), in the height's units from the left edge, the main first.
SLOTS = (
    (0.102, 0.228, 0.047),
    (0.102, 0.384, 0.035),
    (0.102, 0.485, 0.035),
    (0.102, 0.585, 0.035),
    (0.102, 0.684, 0.035),
)
#: The ring's band, in the slot's radii from its centre.
BAND = (1.02, 1.12)
#: A ring lit is this bright or more, and this far ahead of every other slot's.
LIT = 140.0
LEAD = 40.0


def _ring(rgb: np.ndarray, x: float, y: float, r: float) -> float:
    """How bright the band just outside a slot's circle is: its 60th percentile (the ring is
    drawn partly behind the slot's badge and level)."""
    h = rgb.shape[0]
    cx, cy, rr = x * h, y * h, r * h
    reach = BAND[1] * rr + 2
    x0, x1 = max(0, int(cx - reach)), min(rgb.shape[1], int(cx + reach) + 1)
    y0, y1 = max(0, int(cy - reach)), min(h, int(cy + reach) + 1)
    if x1 <= x0 or y1 <= y0:
        return 0.0
    area = rgb[y0:y1, x0:x1].astype(np.float32)
    yy, xx = np.mgrid[y0:y1, x0:x1]
    d = np.hypot(xx - cx, yy - cy) / rr
    band = area[(d >= BAND[0]) & (d <= BAND[1])]
    if band.size == 0:
        return 0.0
    return float(np.percentile(band.mean(axis=1), 60))


def selected_slot(rgb: np.ndarray) -> int | None:
    """The slot ringed, 1 to 5 (the main one is 1); None when no one ring stands out (no
    column on screen, or the selection caught moving)."""
    rings = [_ring(rgb, *slot) for slot in SLOTS]
    order = sorted(range(len(rings)), key=lambda i: -rings[i])
    top, next_ = rings[order[0]], rings[order[1]]
    if top < LIT or top - next_ < LEAD:
        return None
    return order[0] + 1
