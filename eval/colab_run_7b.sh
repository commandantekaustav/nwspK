#!/usr/bin/env bash
# Self-contained Google Colab T4 GPU runner for Qwen2.5-7B-Instruct-Q4_K_M.gguf.
# Runs all 6 newspeak_guard conditions on eval/cases.jsonl (60 cases) and saves
# eval/results_llamacpp_qwen7b_60.json.
#
# Usage in Colab:
#   !bash eval/colab_run_7b.sh
# Optional overrides:
#   REPO_URL=https://github.com/commandantekaustav/nwspK.git BRANCH=eval/phase1-5-tier2-prep bash colab_run_7b.sh
set -euo pipefail

REPO_URL="${REPO_URL:-https://github.com/commandantekaustav/nwspK.git}"
BRANCH="${BRANCH:-eval/phase1-5-tier2-prep}"
WORKDIR="${WORKDIR:-/content/nwspK}"
MODEL_REPO="${MODEL_REPO:-bartowski/Qwen2.5-7B-Instruct-GGUF}"
MODEL_FILE="${MODEL_FILE:-Qwen2.5-7B-Instruct-Q4_K_M.gguf}"
OUT_JSON="${OUT_JSON:-eval/results_llamacpp_qwen7b_60.json}"
N_GPU_LAYERS="${N_GPU_LAYERS:-99}"

if [[ ! -f "eval/run_eval.py" ]]; then
  if [[ ! -d "$WORKDIR/.git" ]]; then
    git clone --branch "$BRANCH" "$REPO_URL" "$WORKDIR"
  fi
  cd "$WORKDIR"
fi

mkdir -p .tools

echo "[1/4] Installing Python dependencies..."
python3 -m pip install -q --upgrade pip
python3 -m pip install -q tiktoken pytest huggingface_hub

echo "[2/4] Building llama.cpp (llama-completion) with CUDA for T4 (sm_75)..."
if [[ ! -x ".tools/llama.cpp/build/bin/llama-completion" ]]; then
  if [[ ! -d ".tools/llama.cpp/.git" ]]; then
    git clone --depth 1 https://github.com/ggml-org/llama.cpp.git .tools/llama.cpp
  fi
  cmake -S .tools/llama.cpp -B .tools/llama.cpp/build \
    -DGGML_CUDA=ON \
    -DCMAKE_CUDA_ARCHITECTURES=75 \
    -DLLAMA_BUILD_TESTS=OFF \
    -DLLAMA_BUILD_EXAMPLES=ON
  cmake --build .tools/llama.cpp/build --config Release --target llama-completion -j"$(nproc)"
fi
LLAMA_EXE=".tools/llama.cpp/build/bin/llama-completion"

echo "[3/4] Downloading ${MODEL_FILE} from ${MODEL_REPO}..."
MODEL_PATH=".tools/${MODEL_FILE}"
if [[ ! -f "$MODEL_PATH" ]]; then
  python3 - <<PY
from huggingface_hub import hf_hub_download
path = hf_hub_download(
    repo_id="${MODEL_REPO}",
    filename="${MODEL_FILE}",
    local_dir=".tools",
)
print("Downloaded:", path)
PY
fi

echo "[4/4] Running 60-case evaluation across all 6 conditions..."
python3 eval/run_eval.py \
  --backend llamacpp \
  --exe "$LLAMA_EXE" \
  --model-file "$MODEL_PATH" \
  --n-gpu-layers "$N_GPU_LAYERS" \
  --conditions prompt-only validate retry gbnf gbnf+validate gbnf+retry \
  --json "$OUT_JSON"

echo "Done! Results saved to: ${OUT_JSON}"
