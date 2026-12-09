#!/bin/bash
# One-time TRELLIS.2 install in WSL2 Ubuntu on the RTX 5090 workstation. Free. Run by Naveen in his own WSL terminal.
# NOT YET TESTED ON A 5090: stop at the first error and send the last 30 lines of ~/trellis_install.log to the thread.
#
#   bash studio/tools/trellis/install_trellis2_wsl.sh
#
# Why not Microsoft's own setup.sh --new-env: it installs torch 2.6 + CUDA 12.4, which has no kernels for the RTX 5090
# (Blackwell, sm_120). This script installs a CUDA 12.8 torch first, then builds TRELLIS.2's GPU extensions for sm_120.
# Fixes carried over from our cloud runs: build tools, transformers 4.57.x (5.x breaks TRELLIS.2), einops, BiRefNet in float32
# (handled in trellis_res_test.py), and the gated DINOv3 model (accept the licence on huggingface.co, then `hf auth login`).
# Never paste a Hugging Face token into the chat; type it only into your own terminal.
set -eo pipefail
exec > >(tee -a ~/trellis_install.log) 2>&1
echo "=== $(date '+%F %T') TRELLIS.2 WSL2 install"

# 0. The Windows NVIDIA driver provides the GPU inside WSL2. Do NOT install a Linux NVIDIA driver in WSL.
nvidia-smi || { echo "nvidia-smi fails inside WSL: update the Windows NVIDIA driver, then run 'wsl --update' in PowerShell"; exit 1; }

# 1. Build tools and the CUDA 12.8 compiler (toolkit only, from NVIDIA's WSL-Ubuntu repo, which ships no driver).
sudo apt-get update
sudo apt-get install -y build-essential git wget libjpeg-dev libgl1 ninja-build
if ! command -v nvcc >/dev/null && [ ! -x /usr/local/cuda-12.8/bin/nvcc ]; then
  wget -q https://developer.download.nvidia.com/compute/cuda/repos/wsl-ubuntu/x86_64/cuda-keyring_1.1-1_all.deb -O /tmp/cuda-keyring.deb
  sudo dpkg -i /tmp/cuda-keyring.deb && sudo apt-get update && sudo apt-get install -y cuda-toolkit-12-8
fi
export CUDA_HOME=/usr/local/cuda-12.8 PATH=/usr/local/cuda-12.8/bin:$PATH
grep -q cuda-12.8 ~/.bashrc || echo 'export CUDA_HOME=/usr/local/cuda-12.8 PATH=/usr/local/cuda-12.8/bin:$PATH' >> ~/.bashrc
nvcc --version

# 2. Miniforge + env (Python 3.10, as TRELLIS.2 expects).
if [ ! -d ~/miniforge3 ]; then
  wget -q https://github.com/conda-forge/miniforge/releases/latest/download/Miniforge3-Linux-x86_64.sh -O /tmp/mf.sh
  bash /tmp/mf.sh -b -p ~/miniforge3
fi
source ~/miniforge3/etc/profile.d/conda.sh
conda env list | grep -q '^trellis2 ' || conda create -y -n trellis2 python=3.10
conda activate trellis2

# 3. torch + torchvision + xformers from the SAME CUDA 12.8 index in one command, so pip cannot swap torch for an old
#    build without sm_120 (the "xformers trap" on RTX 50 cards). Then check that sm_120 is really there.
pip install --upgrade pip
pip install torch torchvision xformers --index-url https://download.pytorch.org/whl/cu128
python - <<'EOF'
import torch
arch = torch.cuda.get_arch_list()
print("torch", torch.__version__, "cuda", torch.version.cuda, "arch", arch, "gpu", torch.cuda.get_device_name(0))
assert "sm_120" in arch, "this torch has no RTX 5090 (sm_120) kernels"
EOF
TORCH_VER=$(python -c "import torch;print(torch.__version__)")

# 4. TRELLIS.2 code and its GPU extensions, compiled for the 5090.
[ -d ~/TRELLIS.2 ] || git clone --recursive https://github.com/microsoft/TRELLIS.2.git ~/TRELLIS.2
cd ~/TRELLIS.2
export TORCH_CUDA_ARCH_LIST="12.0" MAX_JOBS=${MAX_JOBS:-8}
bash setup.sh --basic || echo "setup.sh --basic reported an error (pillow-simd often fails to build; plain pillow is fine)"
for ext in --nvdiffrast --nvdiffrec --cumesh --flexgemm --o-voxel; do
  echo "--- building $ext"; bash setup.sh $ext
done
pip install "transformers>=4.57,<4.58" einops huggingface_hub

# 5. torch must not have changed under us.
[ "$(python -c 'import torch;print(torch.__version__)')" = "$TORCH_VER" ] || { echo "torch was replaced during install; re-run step 3"; exit 1; }
python -c "import xformers, cumesh, o_voxel, flex_gemm, nvdiffrast.torch; print('extensions import OK')"

cat <<'EOF'

=== Install finished. Two manual steps before the first run:
 1. In a browser, sign in to huggingface.co with your own account and accept the licence on
    https://huggingface.co/facebook/dinov3-vitl16-pretrain-lvd1689m
 2. In this WSL terminal:  conda activate trellis2 && hf auth login   (paste a READ token here only, never in chat)
Then run the test from the repo root:  bash studio/tools/trellis/run_res_test.sh
EOF
