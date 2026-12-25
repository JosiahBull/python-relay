#!/bin/sh
set -eu
id=$(docker run -d --network none --read-only --cap-drop ALL --tmpfs /outbox:uid=65532,gid=65532,mode=0700 test-image)
trap 'docker rm -f "$id" >/dev/null' EXIT
docker exec -i "$id" python3 -I - <<'PY'
import json, pathlib, time, urllib.request
url="http://127.0.0.1:8080/"
for _ in range(20):
    try:
        if urllib.request.urlopen(url+"health",timeout=1).status==200:break
    except OSError:time.sleep(.2)
else:raise Exception("not ready")
body={"receiver":"heartbeat","status":"firing","alerts":[{"status":"firing","labels":{"alertname":"OakWatchdog","site":"oak","severity":"heartbeat"}}]}
assert urllib.request.urlopen(url+"heartbeat",json.dumps(body).encode()).status==200
assert json.loads(pathlib.Path("/outbox/pulse.json").read_bytes())["route"]=="heartbeat"
body["status"]="resolved"
try:urllib.request.urlopen(url+"heartbeat",json.dumps(body).encode())
except urllib.error.HTTPError as e:assert e.code==400
else:raise Exception("resolved watchdog refreshed heartbeat")
PY
