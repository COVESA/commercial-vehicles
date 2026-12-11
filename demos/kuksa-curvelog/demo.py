#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Local demo of the VISS curvelog filter in Kuksa databroker.

Replays a recorded Vehicle.Speed trace into a running databroker (gRPC
kuksa.val.v2 provider) and subscribes over VISS WebSocket up to four times at once:

  * no filter                  -> every sample (the baseline)
  * curvelog maxerr A (FMD)    -> default 3.8 km/h
  * curvelog maxerr B (tight)  -> default 1.0 km/h
  * an optional third maxerr value

It prints live counts, then writes an HTML report (out/report.html by default):
the raw trace, the points each curvelog subscription kept, the line a client
rebuilds from them, the worst error against the raw samples, and bytes on the wire.

Run it through run.sh, which starts the broker and sets PYTHONPATH so the
generated kuksa.val.v2 stubs in the Kuksa repo's integration_test/gen_proto import.
"""

import argparse
import csv
import html
import json
import os
import queue
import sys
import threading
import time
from datetime import datetime

import grpc
import websocket

from gen_proto.kuksa.val.v2 import types_pb2, val_pb2, val_pb2_grpc

PATH = "Vehicle.Speed"


def parse_args():
    here = os.path.dirname(os.path.abspath(__file__))
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--csv", required=True, help="CSV with field,signal,value,delay rows")
    p.add_argument("--grpc", default="localhost:55556")
    p.add_argument("--viss", default="ws://localhost:8091")
    p.add_argument("--rate", type=float, default=25.0, help="samples per second to replay")
    p.add_argument("--maxerr", default="3.8,1.0", help="comma-separated maxerr values, one subscription each")
    p.add_argument("--bufsize", type=int, default=50)
    p.add_argument("--describe", default="a recorded 1 Hz trip", help="how the dataset is described in the report")
    p.add_argument("--out", default=os.path.join(here, "out", "report.html"))
    return p.parse_args()


# --------------------------------------------------------------------------- VISS side

class Subscription(threading.Thread):
    """One VISS WebSocket connection with one subscription; collects datapoints."""

    def __init__(self, url, label, filt=None):
        super().__init__(daemon=True)
        self.label = label
        self.points = []  # (seconds, value)
        self.notifications = 0
        self.bytes = 0
        self.errors = []
        self.ws = websocket.create_connection(url, timeout=5)
        req = {"action": "subscribe", "path": PATH, "requestId": label}
        if filt:
            req["filter"] = filt
        self.ws.send(json.dumps(req))
        reply = json.loads(self.ws.recv())
        if "error" in reply or "subscriptionId" not in reply:
            raise SystemExit(f"{label}: subscribe failed: {reply}")
        self.ws.settimeout(0.2)
        self.stop = False

    def run(self):
        while not self.stop:
            try:
                raw = self.ws.recv()
            except websocket.WebSocketTimeoutException:
                continue
            except Exception:
                break
            msg = json.loads(raw)
            if "error" in msg:
                self.errors.append(msg["error"])
                continue
            data = msg.get("data")
            if not data:
                continue
            self.notifications += 1
            self.bytes += len(raw)
            dps = data["dp"] if isinstance(data["dp"], list) else [data["dp"]]
            for dp in dps:
                if dp.get("value") is None:  # initial notification before any value is set
                    continue
                ts = datetime.fromisoformat(dp["ts"].replace("Z", "+00:00")).timestamp()
                self.points.append((ts, float(dp["value"])))

    def close(self):
        self.stop = True
        self.join(timeout=2)
        try:
            self.ws.close()
        except Exception:
            pass


# --------------------------------------------------------------------------- provider side

class Provider:
    """Minimal kuksa.val.v2 provider: claims Vehicle.Speed and publishes values."""

    def __init__(self, address):
        self.channel = grpc.insecure_channel(address)
        self.stub = val_pb2_grpc.VALStub(self.channel)
        meta = self.stub.ListMetadata(val_pb2.ListMetadataRequest(root=PATH)).metadata
        self.signal_id = next(m.id for m in meta if m.path == PATH)
        self.q = queue.Queue()
        self.responses = self.stub.OpenProviderStream(iter(self.q.get, None))
        threading.Thread(target=self._drain, daemon=True).start()
        self.q.put(val_pb2.OpenProviderStreamRequest(provide_signal_request=val_pb2.ProvideSignalRequest(
            signals_sample_intervals={self.signal_id: types_pb2.SampleInterval(interval_ms=10)})))
        time.sleep(0.3)
        self.n = 0

    def _drain(self):
        try:
            for _ in self.responses:
                pass
        except grpc.RpcError:
            pass

    def publish(self, value):
        self.n += 1
        dp = types_pb2.Datapoint(value=types_pb2.Value(float=value))
        self.q.put(val_pb2.OpenProviderStreamRequest(publish_values_request=val_pb2.PublishValuesRequest(
            request_id=self.n, data_points={self.signal_id: dp})))

    def close(self):
        self.q.put(None)
        self.channel.close()


# --------------------------------------------------------------------------- analysis

def interpolate(points, t):
    lo, hi = 0, len(points) - 1
    if t <= points[0][0]:
        return points[0][1]
    if t >= points[-1][0]:
        return points[-1][1]
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if points[mid][0] <= t:
            lo = mid
        else:
            hi = mid
    (t0, v0), (t1, v1) = points[lo], points[hi]
    return v0 if t1 <= t0 else v0 + (v1 - v0) * (t - t0) / (t1 - t0)


def worst_error(raw, kept):
    kept = sorted(kept)
    return max((abs(v - interpolate(kept, t)), t, v) for t, v in raw if kept[0][0] <= t <= kept[-1][0])


# --------------------------------------------------------------------------- report

COLORS = ["#257de0", "#f47230", "#00b894"]  # categorical slots 1-3 (validated all-pairs)


def svg_chart(raw, label, kept, color, trip_end, t0, w=1100, h=300):
    """One panel: the raw trace in grey, one curvelog subscription's points and rebuilt line on top."""
    pad_l, pad_r, pad_t, pad_b = 52, 16, 26, 30
    xs = [t for t, _ in raw]
    vmax = max(v for _, v in raw) * 1.05 or 1
    x0, x1 = min(xs), max(xs)
    X = lambda t: pad_l + (t - x0) / (x1 - x0) * (w - pad_l - pad_r)
    Y = lambda v: pad_t + (1 - v / vmax) * (h - pad_t - pad_b)
    kept = sorted(kept)
    n_trip = sum(1 for t, _ in kept if t <= trip_end)
    out = [f'<svg viewBox="0 0 {w} {h}" role="img" aria-label="{html.escape(label)}: raw samples and curvelog points">',
           f'<text x="{pad_l}" y="16" class="ttl">{html.escape(label)}: {n_trip} points sent for the trip</text>']
    for v in range(0, int(vmax) + 1, 20):
        out.append(f'<line x1="{pad_l}" x2="{w-pad_r}" y1="{Y(v):.1f}" y2="{Y(v):.1f}" class="grid"/>'
                   f'<text x="{pad_l-8}" y="{Y(v)+4:.1f}" class="ax" text-anchor="end">{v}</text>')
    out.append(f'<text x="{pad_l-8}" y="{h-8}" class="ax" text-anchor="end">km/h</text>')
    for s in range(0, int(x1 - x0) + 1, 2):
        out.append(f'<text x="{X(x0+s):.1f}" y="{h-8}" class="ax" text-anchor="middle">{s}s</text>')
    if trip_end < x1:
        out.append(f'<rect x="{X(trip_end):.1f}" y="{pad_t}" width="{X(x1)-X(trip_end):.1f}" '
                   f'height="{h-pad_t-pad_b}" class="pad"><title>parked: padding that flushes the last buffer</title></rect>')
    pts = " ".join(f"{X(t):.1f},{Y(v):.1f}" for t, v in raw)
    out.append(f'<polyline points="{pts}" class="raw"/>')
    pts = " ".join(f"{X(t):.1f},{Y(v):.1f}" for t, v in kept)
    out.append(f'<polyline points="{pts}" fill="none" stroke="{color}" stroke-width="2" stroke-opacity="0.85"/>')
    for t, v in kept:
        out.append(f'<circle cx="{X(t):.1f}" cy="{Y(v):.1f}" r="3.5" fill="{color}" stroke="var(--surface)" stroke-width="1.5">'
                   f'<title>{v:.2f} km/h at {t - t0:.2f} s</title></circle>')
    out.append("</svg>")
    return "\n".join(out)


def write_report(path, args, raw_sub, curve_subs, trip_end):
    raw = [p for p in raw_sub.points]
    trip_raw = [p for p in raw if p[0] <= trip_end]
    t0 = raw[0][0]
    rows = []
    panels = []
    for sub, maxerr in curve_subs:
        kept_trip = [p for p in sub.points if p[0] <= trip_end]
        err, t, v = worst_error(trip_raw, sub.points)
        panels.append(svg_chart(raw, sub.label, sub.points, COLORS[len(panels)], trip_end, t0))
        rows.append((sub.label, len(kept_trip), 100 * (1 - len(kept_trip) / len(trip_raw)),
                     err, maxerr, sub.notifications, sub.bytes))
    raw_bytes = raw_sub.bytes
    table = "\n".join(
        f"<tr><td><span class='sw' style='background:{COLORS[i]}'></span>{html.escape(l)}</td>"
        f"<td>{k}</td><td>{r:.1f}%</td><td>{e:.2f} km/h (bound {m})</td>"
        f"<td>{'OK' if e <= m + 1e-6 else 'EXCEEDED'}</td><td>{n}</td>"
        f"<td>{b/1024:.1f} KiB ({100*(1-b/raw_bytes):.1f}% less)</td></tr>"
        for i, (l, k, r, e, m, n, b) in enumerate(rows))
    doc = f"""<!doctype html><html><head><meta charset="utf-8">
<title>Kuksa VISS curvelog demo</title>
<style>
.viz-root{{color-scheme:light;--surface:#fff;--text:#191919;--text2:#666;--grid:#e6e6e6;--raw:#9c9c9c;--pad:#f4f4f4}}
@media (prefers-color-scheme:dark){{.viz-root{{color-scheme:dark;--surface:#191919;--text:#efefef;--text2:#9c9c9c;--grid:#333;--raw:#777;--pad:#222}}}}
body{{margin:0}} .viz-root{{background:var(--surface);color:var(--text);font:14px/1.45 system-ui,sans-serif;padding:24px 32px;min-height:100vh}}
h1{{font-size:20px;margin:0 0 4px}} p{{color:var(--text2);max-width:900px}}
svg{{width:100%;max-width:1100px;height:auto}} .grid{{stroke:var(--grid);stroke-width:1}}
.ax{{fill:var(--text2);font-size:12px}} .raw{{fill:none;stroke:var(--raw);stroke-width:1.5}} .pad{{fill:var(--pad)}}
table{{border-collapse:collapse;margin-top:12px}} td,th{{padding:6px 12px;border-bottom:1px solid var(--grid);text-align:left}}
.sw{{display:inline-block;width:10px;height:10px;border-radius:5px;margin-right:6px}}
.legend span{{margin-right:18px}} .ttl{{fill:var(--text);font-size:13px;font-weight:600}} code{{font-size:13px}}
</style></head><body><div class="viz-root">
<h1>VISS curvelog filter in Kuksa databroker: live run</h1>
<p>Three VISS WebSocket subscriptions to <code>{PATH}</code> received the same {len(trip_raw):,} samples from
{html.escape(args.describe)}, published by a gRPC provider. The grey line is the unfiltered subscription. The coloured points are
what each curvelog subscription sent (bufsize {args.bufsize}); the coloured line is what a client rebuilds by joining them.
The x axis is replay time (the recording is replayed at {args.rate:g} samples/s). The shaded strip at the end is the vehicle "parked" for one
more buffer so the last points are flushed. Hover a point for its value.</p>
<div class="legend"><span><span class="sw" style="background:var(--raw)"></span>no filter ({len(trip_raw)} samples)</span>
{"".join(f"<span><span class='sw' style='background:{COLORS[i]}'></span>{html.escape(s.label)}</span>" for i,(s,_) in enumerate(curve_subs))}</div>
{"".join(panels)}
<table><tr><th>Subscription</th><th>Points sent (trip)</th><th>Reduction</th><th>Worst error vs raw</th><th>Bound</th>
<th>Notifications</th><th>JSON on the wire</th></tr>
<tr><td><span class='sw' style='background:var(--raw)'></span>no filter</td><td>{len(trip_raw)}</td><td>-</td><td>-</td><td>-</td>
<td>{raw_sub.notifications}</td><td>{raw_bytes/1024:.1f} KiB</td></tr>
{table}</table>
<p>Byte figures include the parked padding at the end for every subscription. Curvelog batches the kept points of a buffer
into one notification with a <code>dp</code> array, so it saves on message overhead as well as on points. The trade-off is
latency: points are sent when a buffer of {args.bufsize} samples fills (the first sample goes out at once).</p>
<p>Request used: <code>{html.escape(json.dumps({"action":"subscribe","path":PATH,"filter":{"type":"curvelog","parameter":{"maxerr":str(curve_subs[0][1]),"bufsize":str(args.bufsize)}}}))}</code></p>
</div></body></html>"""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        f.write(doc)
    return rows


# --------------------------------------------------------------------------- main

def main():
    args = parse_args()
    values = []
    with open(args.csv, newline="") as f:
        for row in csv.DictReader(f):
            if row["field"] == "current" and row["signal"] == PATH:
                values.append(float(row["value"]))
    maxerrs = [float(m) for m in args.maxerr.split(",") if m.strip()][:3]

    raw_sub = Subscription(args.viss, "no filter")
    curve_subs = [(Subscription(args.viss, f"curvelog maxerr {m:g}",
                                {"type": "curvelog", "parameter": {"maxerr": str(m), "bufsize": str(args.bufsize)}}), m)
                  for m in maxerrs]
    subs = [raw_sub] + [s for s, _ in curve_subs]
    for s in subs:
        s.start()

    provider = Provider(args.grpc)
    print(f"Replaying {len(values)} Vehicle.Speed samples at {args.rate:g}/s "
          f"(about {len(values)/args.rate:.0f} s). Ctrl-C to stop.\n")
    delay = 1.0 / args.rate
    try:
        for i, v in enumerate(values, 1):
            provider.publish(v)
            time.sleep(delay)
            if i % 5 == 0 or i == len(values):
                line = f"\r  sample {i:4d}/{len(values)}  speed {v:6.1f} km/h | no filter {len(raw_sub.points):4d}"
                for s, _ in curve_subs:
                    line += f" | {s.label}: {len(s.points):4d}"
                print(line, end="", flush=True)
        time.sleep(0.5)
        trip_end = raw_sub.points[-1][0]
        held = [len(values) - len(s.points) for s, _ in curve_subs]
        print(f"\n\nTrip done. Each curvelog subscription is still holding up to {args.bufsize} samples in its "
              f"buffer (it sends when the buffer fills).\nParking the vehicle for {args.bufsize} more samples to "
              f"flush them...")
        for _ in range(args.bufsize):
            provider.publish(values[-1])
            time.sleep(delay / 2)
        time.sleep(0.8)
    finally:
        # Close subscriptions first: closing the provider first makes the broker
        # report "service unavailable" to subscribers, which is correct but noisy here.
        for s in subs:
            s.close()
        provider.close()

    for s in subs:
        if s.errors:
            print(f"{s.label}: errors {s.errors}")
    rows = write_report(args.out, args, raw_sub, curve_subs, trip_end)
    print()
    for label, kept, red, err, m, n, b in rows:
        status = "within bound" if err <= m + 1e-6 else "BOUND EXCEEDED"
        print(f"  {label:22s} kept {kept:4d} of {len([p for p in raw_sub.points if p[0] <= trip_end])} "
              f"({red:.1f}% fewer), worst error {err:.2f} km/h ({status})")
    print(f"\nReport: {args.out}")


if __name__ == "__main__":
    sys.exit(main())
