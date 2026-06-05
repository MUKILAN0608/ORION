#!/usr/bin/env bash
# Fix docker-compose 1.29 KeyError: 'ContainerConfig' (ghost *orion-frontend* containers)
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT"

unset DOCKER_CONTEXT DOCKER_TLS_VERIFY DOCKER_CERT_PATH
export DOCKER_HOST="${DOCKER_HOST:-unix:///var/run/docker.sock}"

DOCKER=(docker)
if ! docker info >/dev/null 2>&1; then
  DOCKER=(sudo docker)
fi

_has_v2() {
  "${DOCKER[@]}" compose version >/dev/null 2>&1
}

compose() {
  if _has_v2; then
    env DOCKER_HOST="$DOCKER_HOST" "${DOCKER[@]}" compose "$@"
  else
    env -u DOCKER_CONTEXT DOCKER_HOST="$DOCKER_HOST" PYTHONNOUSERSITE=1 docker-compose "$@"
  fi
}

echo "==> Removing ALL orion-frontend containers (including ghost IDs like 6bd160e23dc4_orion-frontend)"
compose rm -sfv frontend 2>/dev/null || true
while IFS= read -r cid; do
  [[ -n "$cid" ]] && "${DOCKER[@]}" rm -f "$cid" || true
done < <("${DOCKER[@]}" ps -aq --filter "name=orion-frontend" 2>/dev/null || true)

echo "==> Rebuilding frontend image..."
compose build frontend

echo "==> Starting frontend (create + start, avoids broken 'recreate' path on compose 1.29)..."
if _has_v2; then
  compose up -d --no-deps frontend
else
  compose rm -sf frontend 2>/dev/null || true
  if ! compose create frontend 2>/dev/null; then
    echo "    compose create failed; using direct docker run..."
    IMG="orion_frontend"
    if ! "${DOCKER[@]}" image inspect "$IMG" >/dev/null 2>&1; then
      IMG=$("${DOCKER[@]}" images --format '{{.Repository}}' | grep -E 'orion.*frontend' | head -1 || true)
    fi
    if [[ -z "${IMG:-}" ]]; then
      echo "ERROR: frontend image not found after build. Run: docker images | grep frontend"
      exit 1
    fi
    NET="orion_default"
    if "${DOCKER[@]}" inspect orion-backend >/dev/null 2>&1; then
      NET=$("${DOCKER[@]}" inspect -f '{{range $k,$v := .NetworkSettings.Networks}}{{$k}}{{end}}' orion-backend)
    fi
    "${DOCKER[@]}" run -d \
      --name orion-frontend \
      --network "$NET" \
      -p 5173:80 \
      --restart unless-stopped \
      "$IMG"
  else
    compose start frontend
  fi
fi

echo ""
echo "==> Status:"
"${DOCKER[@]}" ps --filter "name=orion-frontend" --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}"

echo ""
echo "==> Verifying JS/CSS assets (must be HTTP 200, not 404)..."
sleep 2
_html=$(curl -sf "http://127.0.0.1:5173/" 2>/dev/null || true)
if [[ -z "$_html" ]]; then
  echo "WARN: could not fetch http://127.0.0.1:5173/ — is the container running?"
else
  _js=$(echo "$_html" | grep -oE 'src="/assets/index-[^"]+\.js"' | head -1 | sed 's|src="||;s|"||')
  _css=$(echo "$_html" | grep -oE 'href="/assets/index-[^"]+\.css"' | head -1 | sed 's|href="||;s|"||')
  for _path in "$_js" "$_css"; do
    if [[ -n "$_path" ]]; then
      _code=$(curl -s -o /dev/null -w "%{http_code}" "http://127.0.0.1:5173${_path}")
      echo "  ${_path} -> HTTP ${_code}"
      if [[ "$_code" != "200" ]]; then
        echo "ERROR: asset missing in container. Re-run with: docker-compose build --no-cache frontend"
        exit 1
      fi
    fi
  done
fi

echo ""
echo "Open http://localhost:5173"
echo "IMPORTANT: Hard refresh (Ctrl+Shift+R) or clear site data for localhost — old index.html causes 404 on wrong .js/.css hashes."
