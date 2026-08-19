---
name: llm-inference
description: |
  Serve, run, evaluate, and track LLMs locally or in production — llama.cpp for GGUF/edge,
  vLLM for high-throughput production, HuggingFace Hub discovery, lm-evaluation-harness
  benchmarking, and Weights & Biases experiment tracking.
version: 2.0.0
author: Hermes Agent
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [LLM, Inference, Serving, GGUF, Quantization, PagedAttention, vLLM, HuggingFace Hub, Production, OpenAI API]
    related_skills: [huggingface-hub, dev-process]
---

# LLM Inference — Local & Production Serving

Choose the right engine based on deployment target:

| Engine | Use Case | Key Feature |
|--------|----------|-------------|
| **llama.cpp** | CPU/edge/local GGUF | Single-user, GGUF quant selection, cross-platform |
| **vLLM** | Production GPU server | PagedAttention, continuous batching, OpenAI-compatible API |
| **HuggingFace (transformers)** | Research/prototyping | One-off generation, HuggingFace Hub integration |
| **lm-eval-harness** | Academic benchmarking | MMLU, GSM8K, HumanEval, 60+ standardized benchmarks |
| **Weights & Biases** | Experiment tracking | Sweeps, model registry, artifacts, dashboards, team collaboration |

---

## llama.cpp — Local & Edge Inference

### When to use
- Run models on CPU, Apple Silicon, CUDA, ROCm, or Intel GPUs
- Find the right GGUF for a specific Hugging Face repo
- Build a `llama-server` or `llama-cli` command from the Hub
- Enumerate available `.gguf` files and sizes
- Decide between Q4/Q5/Q6/IQ variants for RAM/VRAM budget

### Install
```bash
brew install llama.cpp              # macOS / Linux
winget install llama.cpp            # Windows
# OR build from source (see references/llama-cpp-advanced.md)
```

### Run from HuggingFace Hub directly
```bash
llama-cli -hf bartowski/Llama-3.2-3B-Instruct-GGUF:Q8_0
llama-server -hf bartowski/Llama-3.2-3B-Instruct-GGUF:Q8_0
```

### Python bindings (llama-cpp-python)
```python
from llama_cpp import Llama
llm = Llama(
    model_path="./model-q4_k_m.gguf",
    n_ctx=4096, n_gpu_layers=35, n_threads=8
)
out = llm("What is machine learning?", max_tokens=256, temperature=0.7)
print(out["choices"][0]["text"])
```

### Chat + streaming
```python
from llama_cpp import Llama
llm = Llama(model_path="./model.gguf", n_gpu_layers=35, chat_format="llama-3")
resp = llm.create_chat_completion(
    messages=[{"role": "user", "content": "What is Python?"}],
    max_tokens=256,
)
```

### Embeddings
```python
llm = Llama(model_path="./model.gguf", embedding=True, n_gpu_layers=35)
vec = llm.embed("This is a test.")
```

### Load from HF Hub in Python
```python
llm = Llama.from_pretrained(
    repo_id="bartowski/Llama-3.2-3B-Instruct-GGUF",
    filename="*Q4_K_M.gguf",
    n_gpu_layers=35,
)
```

### Choosing a quant
- **General chat:** Q4_K_M (balanced quality/size)
- **Code/technical:** Q5_K_M or Q6_K if memory allows
- **Tight RAM:** Q3_K_M, IQ variants, or Q2 (quality loss)
- **Multimodal:** mention mmproj-*.gguf separately; not the main model
- Respect repo-native labels (UD-Q4_K_M, etc.)

### Serve with OpenAI-compatible API
```bash
curl http://localhost:8080/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{"messages":[{"role":"user","content":"Write a limerick about Python"}]}'
```

### GGUF discovery workflow
1. Search: `https://huggingface.co/models?apps=llama.cpp&sort=trending`
2. Open repo: `https://huggingface.co/<repo>?local-app=llama.cpp`
3. Tree API: `https://huggingface.co/api/models/<repo>/tree/main?recursive=true`
4. Pick quant from Hardware Compatibility section
5. Run: `llama-server -hf <repo>:<QUANT>`

---

## vLLM — High-Throughput Production Serving

### When to use
- Deploying production LLM APIs (100+ req/sec)
- Serving OpenAI-compatible endpoints
- Limited GPU memory but need large models
- Multi-user applications (chatbots, assistants)
- Need low latency with high throughput

### Install
```bash
pip install vllm
```

### Basic server
```bash
# Single GPU, 7-13B model
vllm serve meta-llama/Llama-3-8B-Instruct \
  --gpu-memory-utilization 0.9 --max-model-len 8192 --port 8000

# Multi-GPU tensor parallelism, quantized
vllm serve meta-llama/Llama-2-70b-hf \
  --tensor-parallel-size 4 --quantization awq --gpu-memory-utilization 0.9

# Production with caching + metrics
vllm serve meta-llama/Llama-3-8B-Instruct \
  --enable-prefix-caching --enable-metrics --metrics-port 9090 --host 0.0.0.0
```

### OpenAI-compatible client
```python
from openai import OpenAI
client = OpenAI(base_url='http://localhost:8000/v1', api_key='EMPTY')
print(client.chat.completions.create(
    model='meta-llama/Llama-3-8B-Instruct',
    messages=[{'role': 'user', 'content': 'Hello!'}]
).choices[0].message.content)
```

### Offline batch inference
```python
from vllm import LLM, SamplingParams
llm = LLM(model="meta-llama/Llama-3-8B-Instruct")
sampling = SamplingParams(temperature=0.7, max_tokens=256)
outputs = llm.generate(["Explain quantum computing"], sampling)
print(outputs[0].outputs[0].text)
```

### Monitor with Prometheus
```bash
curl http://localhost:9090/metrics | grep vllm
# Key metrics: time_to_first_token_seconds, num_requests_running, gpu_cache_usage_perc
```

### Docker deployment
```bash
docker run --gpus all -p 8000:8000 \
  vllm/vllm-openai:latest --model meta-llama/Llama-3-8B-Instruct --gpu-memory-utilization 0.9
```

### Common issues
- **OOM:** `--gpu-memory-utilization 0.7` or `--quantization awq`
- **Slow TTFT:** `--enable-prefix-caching` or `--enable-chunked-prefill`
- **Not found:** `--trust-remote-code`
- **Low throughput:** `--max-num-seqs 512`, check `nvidia-smi` GPU util >80%
- **Tensor parallelism:** power of 2 (2, 4, 8)

---

## HuggingFace Hub — Model Discovery & Management

### Quick start
```bash
curl -LsSf https://hf.co/cli/install.sh | bash -s   # install hf CLI
hf auth login                                         # or use HF_TOKEN env var
```

### Core commands
```bash
hf models list --search "llama vision"               # search models
hf download meta-llama/Llama-3.2-11B-Vision-Instruct # download
hf upload REPO_ID ./model/                           # upload
hf datasets list                                      # list datasets
hf ds/sql "SELECT * FROM 'hf://...'"                # query parquet via DuckDB
```

### Repo management
```bash
hf repos create namespace/repo-name --type model
hf repos delete namespace/repo-name
hf repos duplicate org/original target/copy
hf repos move old-namespace/repo new-namespace/repo
```

### Endpoints & Spaces
```bash
hf endpoints list                # Inference Endpoints
hf endpoints deploy repo-id
hf spaces list                  # Interactive apps
hf spaces dev-mode repo-id      # hot-reload
```

### Cache management
```bash
hf cache list
hf cache prune                  # remove detached revisions
hf cache verify                 # checksum
```

---

## Choosing Between Engines

| Factor | llama.cpp | vLLM | HF transformers |
|--------|-----------|------|-----------------|
| Target | Edge / CPU / single user | Production / multi-user | Research / prototyping |
| Format | GGUF (quantized) | Original / GPTQ / AWQ / FP8 | Original |
| Latency | Medium (KV cache) | Lowest (PagedAttention) | High |
| Throughput | Moderate | Highest (24x vs Standard) | Lowest |
| API | OpenAI-compatible (llama-server) | OpenAI-compatible (vLLM API) | Python API only |
| Multi-GPU | No | Yes (tensor parallelism) | DataParallel / DeepSpeed |
| No GPU | Yes (CPU/Apple Silicon) | No (NVIDIA required) | Yes (slow) |

When in doubt: start with vLLM for serving, llama.cpp for edge/local experimentation.

---

## Evaluation & Benchmarking — lm-evaluation-harness

### When to use
Evaluate LLMs across 60+ standardized benchmarks (MMLU, GSM8K, HumanEval, TruthfulQA, HellaSwag) when benchmarking model quality, comparing models, reporting academic results, or tracking training progress.

### Quick start
```bash
pip install lm-eval
lm_eval --model hf \
  --model_args pretrained=meta-llama/Llama-2-7b-hf \
  --tasks mmlu,gsm8k,hellaswag \
  --device cuda:0 --batch_size 8
```

### Core benchmarks
| Benchmark | What it measures | Speed |
|-----------|-----------------|-------|
| MMLU | 57 subjects, multiple choice | ~2 hours on single GPU |
| GSM8K | Grade-school math word problems | ~5 minutes |
| HellaSwag | Common sense reasoning | ~10 minutes |
| TruthfulQA | Truthfulness and factuality | ~15 minutes |
| ARC | Science questions | ~10 minutes |
| HumanEval | Python code generation (164 problems) | ~20 minutes |

### Speed-up: vLLM backend (5-10x faster)
```bash
lm_eval --model vllm \
  --model_args pretrained=meta-llama/Llama-2-7b-hf,tensor_parallel_size=2 \
  --tasks mmlu --batch_size auto
```

### Common issues
| Issue | Fix |
|-------|-----|
| Too slow | Use vLLM backend; reduce fewshot to 0; subset MMLU |
| OOM | `--batch_size 1`; `--model_args load_in_8bit=True` |
| Different results than reported | Verify `--num_fewshot 5`; exact task name; tokenizer match |
| HumanEval not executing | `pip install human-eval --allow_code_execution` |

### Loading results into W&B
```python
import wandb
wandb.init(project="llm-eval", config={"model": "Llama-2-7B", "tasks": "mmlu,gsm8k"})
results = json.load(open("results/llama2-7b-eval.json"))
for task, metrics in results["results"].items():
    wandb.log({f"eval/{task}": metrics})
wandb.finish()
```

---

## Experiment Tracking — Weights & Biases

### When to use
Track ML experiments with automatic metric logging, hyperparameter sweeps, model registry, artifacts, dashboards, and team collaboration.

### Quick start
```bash
pip install wandb
wandb login
```

### Basic run
```python
import wandb
run = wandb.init(project="my-project", config={"learning_rate": 0.001, "epochs": 10})
for epoch in range(run.config.epochs):
    wandb.log({"epoch": epoch, "train/loss": loss, "val/accuracy": acc})
wandb.finish()
```

### Hyperparameter sweeps
```python
sweep_config = {
    'method': 'bayes',
    'metric': {'name': 'val/accuracy', 'goal': 'maximize'},
    'parameters': {
        'learning_rate': {'distribution': 'log_uniform', 'min': 1e-5, 'max': 1e-1},
        'batch_size': {'values': [16, 32, 64, 128]},
        'optimizer': {'values': ['adam', 'sgd', 'rmsprop']},
        'dropout': {'distribution': 'uniform', 'min': 0.1, 'max': 0.5}
    }
}
sweep_id = wandb.sweep(sweep_config, project="my-project")
wandb.agent(sweep_id, function=train, count=50)
```

### Model registry
```python
artifact = wandb.Artifact('resnet50-model', type='model',
    metadata={'architecture': 'ResNet50', 'accuracy': 0.95})
artifact.add_file('model.pth')
wandb.log_artifact(artifact)
run.link_artifact(artifact, 'model-registry/production-models')
```

### Common pitfalls
- Forgetting `wandb.finish()` leaves runs open forever
- Logging images/figures without closing matplotlib figures causes memory leaks
- Sweep configs must exactly match training script parameter names
- Artifacts need explicit linking to model registry; logging alone is not enough

---

## References
- `references/llama-cpp-advanced.md` — speculative decoding, batched inference, LoRA, multi-GPU, custom builds
- `references/llama-cpp-quantization.md` — Q4/Q5/Q6/IQ tradeoffs, imatrix
- `references/vllm-server-deployment.md` — Docker, Kubernetes, NGINX, load balancing
- `references/vllm-optimization.md` — PagedAttention tuning, continuous batching, benchmarks
- `references/vllm-troubleshooting.md` — detailed error messages, diagnostics
- `references/hf-hub-guide.md` — full CLI reference, authentication, buckets, webhooks
- `references-evaluation/lm-eval-benchmark-guide.md` — full benchmark catalog and interpretation
- `references-evaluation/lm-eval-custom-tasks.md` — domain-specific task creation
- `references-evaluation/lm-eval-api-evaluation.md` — evaluating API models (OpenAI, Anthropic)
- `references-evaluation/lm-eval-distributed-eval.md` — multi-GPU evaluation strategies
- `references-evaluation/wandb-sweeps.md` — sweep configuration and strategies
- `references-evaluation/wandb-integrations.md` — HF, PyTorch Lightning, Keras integration
- `references-evaluation/wandb-artifacts.md` — dataset/model artifact tracking and registry
