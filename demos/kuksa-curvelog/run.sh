#!/usr/bin/env bash
# SPDX-License-Identifier: Apache-2.0
#
# Kuksa VISS curvelog demo: starts a local databroker built from a Kuksa checkout
# that has the VISS curvelog filter, replays a recorded trace, and opens an HTML report.
#
#   KUKSA_REPO=/path/to/kuksa-databroker ./run.sh            # 1 Hz trip: maxerr 3.8 and 1.0 km/h, bufsize 50
#   KUKSA_REPO=... ./run.sh 50hz                             # 50 Hz RemotiveLabs drive (CC-BY 4.0), bufsize 240
#   KUKSA_REPO=... ./run.sh --maxerr 5,0.5 --bufsize 20 --rate 50
#
# Env: KUKSA_REPO (required), NO_OPEN=1 to skip opening the browser.
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
if [[ -z "${KUKSA_REPO:-}" ]]; then
  echo "Set KUKSA_REPO to a kuksa-databroker checkout with the VISS curvelog filter (see README.md)." >&2
  exit 1
fi
REPO="$(cd "$KUKSA_REPO" && pwd)"
BIN="$REPO/target/debug/databroker"
VENV="$HERE/.venv"
GRPC_PORT="${GRPC_PORT:-55556}"
VISS_PORT="${VISS_PORT:-8091}"

if [[ ! -f "$REPO/databroker/src/viss/v2/curvelog.rs" ]]; then
  echo "$REPO has no VISS curvelog filter (databroker/src/viss/v2/curvelog.rs); see README.md." >&2
  exit 1
fi
if [[ ! -x "$BIN" ]]; then
  echo "Building databroker with VISS (first run only)..."
  (cd "$REPO" && cargo build -p databroker --features viss)
fi
if [[ ! -d "$REPO/integration_test/gen_proto" ]]; then
  echo "Missing $REPO/integration_test/gen_proto (generated gRPC stubs); run integration_test/update-proto.sh there." >&2
  exit 1
fi
if [[ ! -x "$VENV/bin/python" ]]; then
  echo "Creating Python venv for the demo..."
  python3 -m venv "$VENV"
  "$VENV/bin/pip" -q install "grpcio==1.86.0" "protobuf==5.29.6" "websocket-client==1.9.2"
fi

DATA="$REPO/integration_test/viss/data"
PRESET=(--csv "$DATA/signalsCovesaCvRecording.csv" --out "$HERE/out/report.html")
if [[ "${1:-}" == "50hz" ]]; then
  shift
  PRESET=(--csv "$DATA/vehicleSpeedRemotiveLabs.csv" --rate 400 --bufsize 240 --maxerr 3.8,1.0
          --describe "a 50 Hz night drive recorded by RemotiveLabs (CC-BY 4.0), 13,520 samples over 4.5 min"
          --out "$HERE/out/report-50hz.html")
fi

mkdir -p "$HERE/out"
"$BIN" --insecure --enable-viss --port "$GRPC_PORT" --viss-port "$VISS_PORT" \
  --vss "$REPO/data/vss-core/vss_release_6.0.json" >"$HERE/out/broker.log" 2>&1 &
BROKER_PID=$!
trap 'kill "$BROKER_PID" 2>/dev/null || true' EXIT

for _ in $(seq 50); do
  if (exec 3<>"/dev/tcp/127.0.0.1/$VISS_PORT") 2>/dev/null; then break; fi
  sleep 0.1
done
echo "Databroker running (pid $BROKER_PID): gRPC :$GRPC_PORT, VISS ws://localhost:$VISS_PORT"

# Later --out/--rate/... arguments override the preset (argparse keeps the last one).
OUT="${PRESET[-1]}"
args=("$@")
for ((i = 0; i < ${#args[@]}; i++)); do
  if [[ "${args[i]}" == "--out" && $((i + 1)) -lt ${#args[@]} ]]; then OUT="${args[i + 1]}"; fi
done

PYTHONPATH="$REPO/integration_test" "$VENV/bin/python" "$HERE/demo.py" \
  "${PRESET[@]}" --grpc "localhost:$GRPC_PORT" --viss "ws://localhost:$VISS_PORT" "$@"

if [[ -z "${NO_OPEN:-}" ]]; then
  (command -v xdg-open >/dev/null && xdg-open "$OUT" || open "$OUT") >/dev/null 2>&1 || true
fi
