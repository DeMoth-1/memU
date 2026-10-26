#!/usr/bin/env python3
"""
Local Qwen3-Embedding-0.6B API server.
Serves OpenAI-compatible /v1/embeddings endpoint.
"""

import sys
sys.path.insert(0, '/home/dministrator/.openclaw/workspace/memU/src')

from transformers import AutoTokenizer, AutoModel
import torch
import torch.nn.functional as F
from fastapi import FastAPI
from pydantic import BaseModel
import httpx
import uvicorn

# Model config
MODEL_PATH = "/home/dministrator/.cache/modelscope/hub/models/Qwen/Qwen3-Embedding-0___6B"
EMBED_DIM = 1024
DEVICE = "cpu"  # Change to "cuda" if GPU available

# Load model
print(f"Loading model from {MODEL_PATH}...")
tokenizer = AutoTokenizer.from_pretrained(MODEL_PATH, trust_remote_code=True)
model = AutoModel.from_pretrained(MODEL_PATH, trust_remote_code=True).to(DEVICE)
model.eval()
print("Model loaded!")

app = FastAPI()


class EmbeddingRequest(BaseModel):
    model: str = "qwen3-embedding"
    input: str | list[str]


class EmbeddingResponse(BaseModel):
    object: str = "list"
    data: list[dict]
    model: str
    usage: dict


def mean_pooling(model_output, attention_mask):
    """Mean pooling - average token embeddings weighted by attention mask."""
    token_embeddings = model_output.last_hidden_state
    input_mask_expanded = attention_mask.unsqueeze(-1).expand(token_embeddings.size()).float()
    return torch.sum(token_embeddings * input_mask_expanded, 1) / torch.clamp(input_mask_expanded.sum(1), min=1e-9)


@app.post("/v1/embeddings")
async def create_embeddings(request: EmbeddingRequest):
    """OpenAI-compatible embeddings endpoint."""
    if isinstance(request.input, str):
        texts = [request.input]
    else:
        texts = request.input

    with torch.no_grad():
        inputs = tokenizer(texts, return_tensors="pt", padding=True, truncation=True, max_length=2048)
        inputs = {k: v.to(DEVICE) for k, v in inputs.items()}
        outputs = model(**inputs)
        embeddings = mean_pooling(outputs, inputs["attention_mask"])
        # Normalize
        embeddings = F.normalize(embeddings, p=2, dim=1)
        embeddings = embeddings.cpu().tolist()

    data = [
        {"object": "embedding", "embedding": emb, "index": i}
        for i, emb in enumerate(embeddings)
    ]

    return EmbeddingResponse(
        data=data,
        model=request.model,
        usage={
            "prompt_tokens": sum(len(t.split()) for t in texts),
            "total_tokens": sum(len(t.split()) for t in texts),
        }
    )


@app.get("/health")
async def health():
    return {"status": "ok"}


if __name__ == "__main__":
    print("Starting Qwen3-Embedding API server on http://localhost:8090")
    uvicorn.run(app, host="0.0.0.0", port=8090, log_level="info")
