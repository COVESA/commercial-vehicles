#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Draws reports/images/curve-logging-speed.svg for reports/curve-logging-efficiency.md.

Two panels on the same speed scale: the 1 Hz delivery route and the 50 Hz
RemotiveLabs drive from the Kuksa VISS integration-test data. Each shows the raw
samples in grey and, in blue, the points Geotab's open-source curve logging
library keeps, joined by the straight lines a receiver rebuilds from them.

The reduction is done by bufferedCurve.py from https://github.com/Geotab/curve
(MPL-2.0), with vertical distance so maxerr is in km/h, the run-on logic that
carries points across buffers, and zero values kept as in Geotab GO devices.
The library is imported from a local clone and is not copied here.

Usage:
  git clone https://github.com/Geotab/curve
  KUKSA_REPO=/path/to/kuksa-databroker GEOTAB_CURVE=/path/to/curve python3 make_figure.py OUT.svg
Standard library only, apart from the Geotab library.
"""

import csv
import os
import sys

MAXERR = 3.8  # km/h, the COVESA FMD curve error threshold for Vehicle.Speed
PANELS = [  # (file in integration_test/viss/data, title, buffer size)
    ("signalsCovesaCvRecording.csv", "Delivery route, 1 Hz", 50),
    ("vehicleSpeedRemotiveLabs.csv", "Night drive, 50 Hz (RemotiveLabs, CC-BY 4.0)", 240),
]
RAW, KEPT, INK, MUTED, GRID = "#a3a3a3", "#257de0", "#1f1f1f", "#5c5c5c", "#e6e6e6"
W, PH, ML, MR, MT, YMAX = 760, 210, 52, 16, 100, 100


def load_speed(path):
    """(seconds, km/h) from a field,signal,value,delay replay CSV; delay is seconds to the next row."""
    out, t = [], 0.0
    with open(path, newline="") as f:
        for r in csv.DictReader(f):
            if r["field"] == "current" and r["signal"] == "Vehicle.Speed":
                out.append((t, float(r["value"])))
                t += float(r["delay"] or 0)
    return out


def geotab_curve(samples, maxerr, bufsize):
    """Points kept by Geotab's bufferedCurve.Curve, with the last sample saved at the end."""
    import contextlib
    import io

    import bufferedCurve

    curve = bufferedCurve.Curve(bufferSize=bufsize, allowedError=maxerr,
                                errorType=bufferedCurve.Distance.VERTICAL,
                                forceSaveZero=True, maxSavedPoints=len(samples) + 1)
    with contextlib.redirect_stdout(io.StringIO()):  # the library prints notices on stdout
        for t, v in samples:
            curve.add_point(t, v)
        if curve.buffer.get_num_points() > 2:
            curve.reduce_current_buffer(forceSaveLastPoint=True)
    return [(t, v) for t, v in curve.get_reduced_points()]


def worst_error(raw, sent):
    """Largest vertical distance from a raw sample to the line through the kept points."""
    j, worst = 0, 0.0
    for t, v in raw:
        while j + 2 < len(sent) and sent[j + 1][0] <= t:
            j += 1
        (t0, v0), (t1, v1) = sent[j], sent[j + 1]
        pred = v0 + (v1 - v0) * (t - t0) / (t1 - t0) if t1 > t0 else v0
        worst = max(worst, abs(v - pred))
    return worst
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;")


def panel(raw, kept, title, bufsize, top):
    t1, pw = raw[-1][0], W - ML - MR
    x = lambda t: ML + pw * t / t1
    y = lambda v: top + PH - PH * v / YMAX
    g = [f'<text x="{ML}" y="{top-26}" font-size="14" font-weight="600" fill="{INK}">{esc(title)}</text>',
         f'<text x="{ML}" y="{top-9}" font-size="12" fill="{MUTED}">{len(raw):,} samples to {len(kept):,} points '
         f'({100*(1-len(kept)/len(raw)):.1f}% fewer), maxerr {MAXERR} km/h, buffer {bufsize}, '
         f'worst error {worst_error(raw, kept):.2f} km/h</text>']
    for v in range(0, YMAX + 1, 25):
        g.append(f'<line x1="{ML}" x2="{W-MR}" y1="{y(v):.1f}" y2="{y(v):.1f}" stroke="{GRID}" stroke-width="1"/>')
        g.append(f'<text x="{ML-8}" y="{y(v)+4:.1f}" font-size="11" fill="{MUTED}" text-anchor="end">{v}</text>')
    for s in range(0, int(t1) + 1, 60):
        g.append(f'<text x="{x(s):.1f}" y="{top+PH+16}" font-size="11" fill="{MUTED}" text-anchor="middle">{s//60} min</text>')
    cols = {}  # draw the raw trace as min/max per pixel column, so 50 Hz data stays light
    for t, v in raw:
        lo, hi = cols.get(int(x(t)), (v, v))
        cols[int(x(t))] = (min(lo, v), max(hi, v))
    pts = " ".join(f"{c},{y(lo):.1f} {c},{y(hi):.1f}" for c, (lo, hi) in sorted(cols.items()))
    g.append(f'<polyline points="{pts}" fill="none" stroke="{RAW}" stroke-width="2" stroke-linejoin="round"/>')
    line = " ".join(f"{x(t):.1f},{y(v):.1f}" for t, v in kept)
    g.append(f'<polyline points="{line}" fill="none" stroke="{KEPT}" stroke-width="1.5" stroke-dasharray="4 3"/>')
    g += [f'<circle cx="{x(t):.1f}" cy="{y(v):.1f}" r="3.5" fill="{KEPT}" stroke="#ffffff" stroke-width="1.5"/>'
          for t, v in kept]
    return "\n".join(g)


def main():
    repo, curve_dir = os.environ.get("KUKSA_REPO"), os.environ.get("GEOTAB_CURVE")
    if not repo or not curve_dir or len(sys.argv) != 2:
        sys.exit(__doc__)
    sys.path.insert(0, os.path.join(curve_dir, "python"))
    data = os.path.join(repo, "integration_test", "viss", "data")
    parts, top, label = [], MT, []
    for name, title, bufsize in PANELS:
        raw = load_speed(os.path.join(data, name))
        kept = geotab_curve(raw, MAXERR, bufsize)
        parts.append(panel(raw, kept, title, bufsize, top))
        label.append(f"{len(raw):,} to {len(kept):,} points at {title.split(',')[1].split('(')[0].strip()}")
        top += PH + 92
    h = top - 50
    legend = (f'<text x="{ML}" y="22" font-size="15" font-weight="600" fill="{INK}">Vehicle speed (km/h): raw samples and the points curve logging keeps</text>'
              f'<line x1="{ML}" x2="{ML+22}" y1="40" y2="40" stroke="{RAW}" stroke-width="2"/>'
              f'<text x="{ML+28}" y="44" font-size="12" fill="{INK}">Raw samples</text>'
              f'<line x1="{ML+126}" x2="{ML+146}" y1="40" y2="40" stroke="{KEPT}" stroke-width="1.5" stroke-dasharray="4 3"/>'
              f'<circle cx="{ML+136}" cy="40" r="3.5" fill="{KEPT}"/>'
              f'<text x="{ML+152}" y="44" font-size="12" fill="{INK}">Kept points, joined by straight lines (what the receiver reconstructs)</text>')
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {h}" width="{W}" height="{h}" '
           f'font-family="system-ui, -apple-system, Segoe UI, Helvetica, Arial, sans-serif" role="img" '
           f'aria-label="Vehicle speed with Geotab curve logging at maxerr {MAXERR} km/h: {"; ".join(label)}">'
           f'<rect width="100%" height="100%" fill="#ffffff"/>{legend}' + "\n".join(parts) + "</svg>\n")
    with open(sys.argv[1], "w") as f:
        f.write(svg)
    print(f"wrote {sys.argv[1]}: {'; '.join(label)}")


if __name__ == "__main__":
    main()
