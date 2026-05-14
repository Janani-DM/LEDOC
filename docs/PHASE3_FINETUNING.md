## Phase 3 — Fine-tuning (Kaggle / Unsloth / MLflow)

Use this offline from the main repo; no code wiring is required until you export artifacts.

### 1. Dataset

Download legal corpora inside a Kaggle notebook (Atticus/Open Contracts, CUAD, Kaggle Legal Text Classification, etc.). Format JSONL instruct rows consistent with downstream instructions you want (`instruction`/`response`, or QA pairs).

### 2. Kaggle notebook skeleton

Install Unsloth and load a quantized instruct model sized for dual T4 (e.g. Llama 3.2 **3B** with 4-bit).

```bash
pip install unsloth
```

Fine-tune with LoRA (rank 16 usual starting point); track `eval_loss`.

### 3. MLflow

Point `MLFLOW_TRACKING_URI` locally or wire Databricks / managed MLflow if workspace allows notebooks-only experiments. Log adapters and metrics.

### 4. Serve (free tiers)

Prefer Hugging Face Spaces (GPU optional) exposing a REST wrapper, Modal free credits when available, or local Ollama with exported GGUF for development.

### 5. Integrate later

Expose a configurable `FINETUNE_LLM_ENDPOINT` in `backend/.env.example` and route specialised prompts via `backend/services/llm.py`.
