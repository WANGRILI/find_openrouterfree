import os
import time
import asyncio
import httpx
from fastapi import FastAPI
from dotenv import load_dotenv

load_dotenv()

app = FastAPI()

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY", "YOUR_API_KEY")
OPENROUTER_BASE = "https://openrouter.ai/api/v1"

CACHE_TTL = int(os.getenv("CACHE_TTL", "60"))
TOP_N = int(os.getenv("TOP_N", "10"))

cache_data = None
cache_time = 0

# 简单质量评分（可自行调整）
QUALITY_MAP = {
    "mistral": 7.5,
    "mixtral": 8.5,
    "llama": 7.0,
    "qwen": 8.0,
}

def get_quality(name: str):
    name = name.lower()
    for k, v in QUALITY_MAP.items():
        if k in name:
            return v
    return 6.5


async def fetch_models():
    async with httpx.AsyncClient() as client:
        r = await client.get(f"{OPENROUTER_BASE}/models")
        return r.json()["data"]


async def test_model(model: str):
    try:
        start = time.time()

        async with httpx.AsyncClient(timeout=5) as client:
            await client.post(
                f"{OPENROUTER_BASE}/chat/completions",
                headers={
                    "Authorization": f"Bearer {OPENROUTER_API_KEY}"
                },
                json={
                    "model": model,
                    "messages": [{"role": "user", "content": "hi"}],
                    "max_tokens": 5
                }
            )

        latency = int((time.time() - start) * 1000)
        return True, latency

    except Exception:
        return False, None


async def get_free_models():
    models = await fetch_models()

    free_models = [
        m for m in models if ":free" in m["id"]
    ]

    tasks = [test_model(m["id"]) for m in free_models]
    results = await asyncio.gather(*tasks)

    output = []

    for m, (ok, latency) in zip(free_models, results):
        output.append({
            "name": m["id"],
            "available": ok,
            "latency_ms": latency,
            "context": m.get("context_length", 0),
            "quality_score": get_quality(m["id"])
        })

    # 排序逻辑
    output.sort(
        key=lambda x: (
            not x["available"],
            x["latency_ms"] or 999999,
            -x["quality_score"]
        )
    )

    return output


@app.get("/free-models")
async def free_models():
    global cache_data, cache_time

    # 缓存
    if time.time() - cache_time < CACHE_TTL and cache_data:
        data = cache_data
        cached = True
    else:
        data = await get_free_models()
        cache_data = data
        cache_time = time.time()
        cached = False

    # 可用模型优先
    available_models = [m for m in data if m["available"]]

    # 推荐模型
    if available_models:
        recommended = available_models[0]["name"]
    else:
        recommended = data[0]["name"] if data else None

    # 固定返回 TOP_N
    top_models = data[:TOP_N]

    return {
        "recommended": recommended,
        "models": top_models,
        "cached": cached
    }