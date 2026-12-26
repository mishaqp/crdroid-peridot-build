#!/usr/bin/env bash
# Builds the upstream target unchanged; run only on a properly provisioned host.
set -euo pipefail
ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
command -v repo >/dev/null || { echo "Install the official Android repo launcher first."; exit 1; }
command -v git-lfs >/dev/null
cd "${ROM_WORKSPACE:?Set ROM_WORKSPACE to a dedicated Linux filesystem}"
python3 "$ROOT/scripts/preflight.py"
python3 - "$ROOT/preflight.json" <<'PY'
import json, sys
r = json.load(open(sys.argv[1]))
if not r["sources_ready"] or not r["resources_ready"]:
    sys.exit("Build stopped before checkout: source or hardware preflight failed.")
PY
repo init -u https://github.com/crdroidandroid/android.git -b 17.0 --git-lfs --no-clone-bundle
mkdir -p .repo/local_manifests
cp "$ROOT/manifests/peridot.xml" .repo/local_manifests/peridot.xml
repo sync -c --no-tags --no-clone-bundle -j4
mkdir -p "$ROOT/results"
repo manifest -r -o "$ROOT/results/resolved-manifest.xml"
# Upstream environment scripts are not guaranteed nounset-safe.
set +u
# shellcheck disable=SC1091
source build/envsetup.sh
export BUILD_WITH_GAPPS=false
brunch peridot
mapfile -t zips < <(find out/target/product/peridot -maxdepth 1 -type f -name 'crDroidAndroid-*.zip' -size +0c -print)
(( ${#zips[@]} > 0 )) || { echo 'No nonempty crDroid ROM ZIP found.'; exit 1; }
printf '%s\n' "${zips[@]}"
sha256sum "${zips[@]}" > "$ROOT/results/rom-sha256.txt"
