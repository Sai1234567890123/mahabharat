#!/usr/bin/env bash
set -euo pipefail

# Safety deadline: VM shuts itself down after DEADLINE_MIN even if SSH disconnects.
DEADLINE_MIN="${DEADLINE_MIN:-45}"
TARGETS="${1:-CON-0001,CON-0002,CON-0003,CON-0004,CON-0005,REF-0001,REF-0002,REF-0003,REF-0004,REF-0005}"
FRAMES="${FRAMES:-48}"
SAMPLES="${SAMPLES:-24}"
WIDTH="${WIDTH:-960}"
HEIGHT="${HEIGHT:-540}"
ENGINE="${ENGINE:-CYCLES}"
GCS_BASE="gs://mahabharat-ue-render-07zg/blender_factory"
WORK_DIR="$HOME/blender_factory"

echo "[cloud_run] Scheduling auto-shutdown in +${DEADLINE_MIN} min..."
sudo shutdown -h "+${DEADLINE_MIN}" || true

mkdir -p "$WORK_DIR/assets/ue_meshes" "$WORK_DIR/assets/heroes_glb" "$WORK_DIR/code" "$WORK_DIR/out"

# 1. Install Blender 5.2 LTS & ffmpeg/Pillow once (persists on krk-trellis-l4 100GB boot disk)
BLENDER_DIR="$HOME/blender-5.2"
if [ ! -x "$BLENDER_DIR/blender" ]; then
  echo "[cloud_run] Installing Blender 5.2.3 LTS..."
  cd "$HOME"
  BLENDER_URL="https://download.blender.org/release/Blender5.2/blender-5.2.3-linux-x64.tar.xz"
  if ! curl -fsSL -o blender.tar.xz "$BLENDER_URL"; then
    curl -fsSL -o blender.tar.xz "https://mirror.blender.org/release/Blender5.2/blender-5.2.3-linux-x64.tar.xz"
  fi
  mkdir -p "$BLENDER_DIR"
  tar -xf blender.tar.xz --strip-components=1 -C "$BLENDER_DIR"
  rm -f blender.tar.xz
fi

if ! command -v ffmpeg >/dev/null 2>&1; then
  sudo DEBIAN_FRONTEND=noninteractive dpkg --configure -a || true
  sudo apt-get update -qq && sudo DEBIAN_FRONTEND=noninteractive apt-get install -y -qq ffmpeg >/dev/null
fi
if ! python3 -c "import PIL" 2>/dev/null; then
  sudo DEBIAN_FRONTEND=noninteractive apt-get install -y -qq python3-pil >/dev/null || true
fi
if ! "$BLENDER_DIR/blender" --version >/dev/null 2>&1; then
  echo "[cloud_run] Installing Blender headless runtime shared libraries..."
  sudo apt-get update -qq && sudo DEBIAN_FRONTEND=noninteractive apt-get install -y -qq \
    libsm6 libice6 libxext6 libxi6 libxrender1 libxkbcommon0 libgl1 libxxf86vm1 libxfixes3 libglu1-mesa >/dev/null
fi

# 2. Clone/update origin/main inside Google Cloud (fast datacenter network) for hero .blends
if [ ! -d "$HOME/mahabharat_main/.git" ]; then
  echo "[cloud_run] Cloning origin/main into ~/mahabharat_main..."
  git clone --depth 1 --branch main https://github.com/Sai1234567890123/mahabharat.git "$HOME/mahabharat_main"
else
  git -C "$HOME/mahabharat_main" pull --ff-only || true
fi

# 3. Sync scripts + FBX pack + Hanuman GLB from GCS
echo "[cloud_run] Syncing code & assets from $GCS_BASE ..."
gsutil cp "$GCS_BASE/code.tar.gz" "$WORK_DIR/code.tar.gz"
tar -xzf "$WORK_DIR/code.tar.gz" -C "$WORK_DIR/code/"
gsutil cp "$GCS_BASE/manifest.json" "$WORK_DIR/manifest.json"
if [ ! -f "$WORK_DIR/assets/.fbx_ready" ]; then
  gsutil cp "$GCS_BASE/assets/ue_meshes_core.tar.gz" "$WORK_DIR/assets/ue_meshes_core.tar.gz"
  tar -xzf "$WORK_DIR/assets/ue_meshes_core.tar.gz" -C "$WORK_DIR/assets/ue_meshes/"
  touch "$WORK_DIR/assets/.fbx_ready"
fi
if [ ! -f "$WORK_DIR/assets/heroes_glb/Hero_Hanuman.glb" ]; then
  gsutil cp "$GCS_BASE/assets/Hero_Hanuman.glb" "$WORK_DIR/assets/heroes_glb/Hero_Hanuman.glb"
fi

export BF_ASSET_DIR="$WORK_DIR/assets"
export MAHABHARAT_MAIN="$HOME/mahabharat_main"
export BLENDER_BIN="$BLENDER_DIR/blender"

# 4. Export Hero_*.glb from ~/mahabharat_main .blend files once (skips existing)
"$BLENDER_BIN" -b --python-exit-code 1 --python "$WORK_DIR/code/prepare_cloud_assets.py"

echo "[cloud_run] GPU check:"
nvidia-smi --query-gpu=name,memory.total,memory.free --format=csv,noheader || true
"$BLENDER_BIN" --version | head -n 2

# 5. Render batch
python3 -u "$WORK_DIR/code/cloud_batch_render.py" \
  --blender "$BLENDER_BIN" \
  --targets "$TARGETS" \
  --out "$WORK_DIR/out" \
  --manifest "$WORK_DIR/manifest.json" \
  --engine "$ENGINE" \
  --frames "$FRAMES" \
  --samples "$SAMPLES" \
  --width "$WIDTH" \
  --height "$HEIGHT" \
  --gcs-out "$GCS_BASE/outputs" \
  --skip-existing

gsutil cp "$WORK_DIR/out/batch_summary.json" "$GCS_BASE/outputs/batch_summary.json" || true
echo "[cloud_run] COMPLETE. Shutting down VM now to protect credits."
sudo shutdown -h now || true
