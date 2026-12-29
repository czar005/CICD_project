#!/usr/bin/env bash
# Run from repository root. Only one rollout at a time on this lab.
set -euo pipefail
candidate=${1:?Usage: bash scripts/deploy.sh parcel-rollout:TAG}
docker image inspect "$candidate" >/dev/null
old_container=$(docker compose ps -q api)
previous=""
if [[ -n "$old_container" ]]; then
    # Preserve the actual running image even when a local tag has moved.
    old_id=$(docker inspect --format '{{.Image}}' "$old_container")
    previous="parcel-rollout:restore-${old_id#sha256:}"
    docker image tag "$old_id" "$previous"
fi

activate() {
    echo "Deploying $1"
    PARCEL_IMAGE="$1" docker compose up -d --wait --wait-timeout 35 api || return 1
    python3 scripts/smoke.py || return 1
}

if activate "$candidate"; then
    echo "Release accepted"
    exit 0
fi
echo "Release rejected" >&2
docker compose logs --tail=10 api >&2 || true
if [[ -z "$previous" ]]; then
    echo "No previous version. Stopping failed first release." >&2
    docker compose down
    exit 1
fi
if activate "$previous"; then
    echo "Previous image restored and verified" >&2
    exit 2
fi
echo "Rollback failed. Inspect docker compose logs api" >&2
exit 3
