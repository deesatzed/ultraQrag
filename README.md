# UltraQ: The Universal MFRS Intelligence Proxy
⚡ **Maximum Intelligence on Apple Silicon via MFRS** ⚡

UltraQ is an intelligent Ollama-style CLI and router that unlocks the ability to run **massive Mixture-of-Expert (MoE)** models on incredibly constrained memory spaces (like an M-series Mac with 24GB or 64GB RAM). It achieves this by shifting the intelligence load into a dynamic routing and pre-processing pipeline called **MFRS (MoE-Flash-RAG-Shorthand)**.

## How it works
Standard tools (like pure Ollama or llama.cpp) are blocked by two fundamentally opposing limitations on Apple Silicon:
1. **Raw Intelligence requires Huge Parameter Space**: Running a 35B dense model OOMs (out of memory) immediately.
2. **Raw Context requires Huge RAM Space**: Filling the KV cache with 10k+ tokens eats RAM exponentially.

UltraQ elegantly solves this with a **fluid dual-path approach**:

### 1. The Max Intelligence Path (`flash-moe`) 🧠
For reasoning and typical queries (<8k prompt size), UltraQ automatically:
- Proxies the prompt through **Shorthand Compression** (smart pointers) to shrink the context safely.
- Employs **Render-of-Thought (RoT)** to compress multi-step reasoning requests.
- Pipes the miniature prompt into `anemll-flash-mlx` to stream the active weights of massive MoE models (e.g., Qwen3.5-35B/397B!) dynamically from your SSD into a customized "slot-bank".

### 2. The Max Context Path (`turboquant`) 📚
For raw ingest where shrinking isn't physically possible (like 32,000 token system logs):
- It bypasses MLX entirely and invokes the `llama-server-turboq` subprocess running a dense 8B-14B model, relying specifically on **TurboQuant's** incredible ~5x KV Cache compression (`--cache-type-k turbo3`) to keep the session alive.

## Setup & Run
Create an UltraQ Modelfile:

```dockerfile
FROM /Models/mlx-Qwen3.5-35B-A3B-4bit
PARAMETER backend auto
PARAMETER fallback_dense /Models/dense-fallback.gguf 
PARAMETER kv_cache turbo3
PARAMETER use_shorthand true
```

Run interacting:
```bash
ultraq run "my-moe-model"
```

## Features
- **Hardware Autotuning Engine**: Automatically detects if you're on a 16GB, 24GB, 64GB or 128GB M-series chip, and dynamically expands your SSD slot-banks or KV cache allowances.
- **Unified Proxy API**: Drop-in compatible with Ollama UI extensions (`localhost:11434`).
