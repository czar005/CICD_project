#!/usr/bin/env bash
set -euo pipefail

docker build -t parcel-rollout:stable --build-arg RELEASE=v1 .
docker build -t parcel-rollout:broken --build-arg RELEASE=v2 --build-arg RATE=offline .
bash scripts/deploy.sh parcel-rollout:stable
expected=$(docker image inspect -f '{{.Id}}' parcel-rollout:stable)

status=0
bash scripts/deploy.sh parcel-rollout:broken || status=$?
if [[ "$status" != 2 ]]; then
    echo "Expected a rejected release with verified rollback, got exit code $status" >&2
    exit 1
fi
current=$(docker inspect -f '{{.Image}}' "$(docker compose ps -q api)")
[[ "$current" == "$expected" ]] || { echo "Image ID mismatch" >&2; exit 1; }
python3 scripts/smoke.py
echo "PASS: v2 rejected, v1 restored ($current)"
