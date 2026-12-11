# Curve logging demo: VISS `curvelog` in Eclipse Kuksa databroker

This folder reproduces the speed figures in [curve-logging-efficiency.md](../../reports/curve-logging-efficiency.md). It runs a real databroker and replays a recorded `Vehicle.Speed` trace into it. Several VISS clients subscribe at once, with and without the `curvelog` filter, and the demo compares what each one receives.

## What you need

- A checkout of [kuksa-databroker](https://github.com/eclipse-kuksa/kuksa-databroker) that contains the VISS `curvelog` filter (`databroker/src/viss/v2/curvelog.rs`). Until the upstream pull request is merged, use the branch [`tguild/kuksa-databroker@viss-curvelog`](https://github.com/tguild/kuksa-databroker/tree/viss-curvelog).
- Rust (`cargo`), to build the databroker. The first run builds it with `cargo build -p databroker --features viss`.
- Python 3.10 or later. `run.sh` creates a virtual environment here with `grpcio`, `protobuf` and `websocket-client`.
- The generated gRPC stubs in the Kuksa checkout. Create them once with `integration_test/update-proto.sh`.

```sh
git clone -b viss-curvelog https://github.com/tguild/kuksa-databroker.git
(cd kuksa-databroker/integration_test && ./update-proto.sh)
export KUKSA_REPO=$PWD/kuksa-databroker
```

The datasets come from the Kuksa repository (`integration_test/viss/data`, with sources and licences in its `README.md`), so nothing is copied here.

## Live demo

```sh
./run.sh            # 1 Hz delivery route, 472 samples, about 25 seconds
./run.sh 50hz       # 50 Hz drive recorded by RemotiveLabs (CC-BY 4.0), 13,520 samples, about 40 seconds
```

Each run does the following:

1. It starts the databroker on gRPC port 55556 and VISS port 8091 (set `GRPC_PORT` and `VISS_PORT` to change them). The broker stops when the script exits.
2. It opens one unfiltered VISS WebSocket subscription to `Vehicle.Speed` and one `curvelog` subscription per `maxerr` value. The defaults are 3.8 km/h, the COVESA Fleet Management Data (FMD) threshold, and 1.0 km/h.
3. Acting as a `kuksa.val.v2` gRPC provider, it replays the trace faster than real time, and the terminal shows live counts.
4. It holds the last value for one more buffer, so the last points are sent, and writes an HTML report to `out/`. The report has a chart per `curvelog` subscription and a table of points kept, the worst error against the raw samples (always within `maxerr`), and the JSON bytes on the wire. Set `NO_OPEN=1` to skip opening it in a browser.

Expected results at 3.8 km/h:

| Run | Samples | Points sent | Reduction | JSON on the wire |
|---|---|---|---|---|
| `./run.sh` (bufsize 50) | 472 | about 98 | 79% | about 93% less |
| `./run.sh 50hz` (bufsize 240) | 13,520 | about 65 | 99.5% | 2.6 MB to 12 KB |

The broker timestamps each sample on arrival, so replay jitter shifts the counts by a few points between runs.

Other settings to try:

```sh
./run.sh --maxerr 3.8,8               # a looser second run: 8 km/h keeps about 69 points (85% fewer)
./run.sh 50hz --bufsize 50            # smaller buffer: less delay, about 272 points instead of 65
./run.sh --maxerr 5,1,0.5 --bufsize 20   # up to three maxerr values
./run.sh --rate 5                     # slower replay, easier to watch
```

`bufsize` trades delay for compression. A subscriber receives points when a buffer fills, so at 1 Hz with `bufsize` 50 a point can arrive up to 50 seconds late. Kuksa and the COVESA VISSR server cap `bufsize` at 240.

To try it by hand, start the broker the same way `run.sh` does and use any WebSocket client, for example `websocat ws://localhost:8091`. Send:

```json
{"action":"subscribe","path":"Vehicle.Speed","filter":{"type":"curvelog","parameter":{"maxerr":"3.8","bufsize":"10"}},"requestId":"1"}
```

## The report's chart

`make_figure.py` draws [`reports/images/curve-logging-speed.svg`](../../reports/images/curve-logging-speed.svg) from the same two datasets with Geotab's open-source curve logging library, [`bufferedCurve.py` from Geotab/curve](https://github.com/Geotab/curve) (MPL-2.0). It uses vertical distance, so `maxerr` is in km/h, and keeps zero values as GO devices do. It does not need the databroker running.

```sh
git clone https://github.com/Geotab/curve
GEOTAB_CURVE=$PWD/curve python3 make_figure.py ../../reports/images/curve-logging-speed.svg
```

The library is imported from your clone and is not copied into this repository. It keeps 95 and 45 points where the Kuksa filter keeps 98 and 65, because it also carries points across buffers instead of reducing each buffer separately as the VISS specification describes.
