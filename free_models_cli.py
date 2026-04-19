import os
import time
import asyncio
import httpx
import re
from dotenv import load_dotenv

load_dotenv()

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY", "YOUR_API_KEY")
BASE_URL = "https://openrouter.ai/api/v1"

TOP_N = int(os.getenv("TOP_N", "10"))


def estimate_quality(name: str):
    name = name.lower()

    # size-based
    match = re.search(r'(\d+)b', name)
    if match:
        size = int(match.group(1))
        return round(min(9.0, 6.0 + size / 50), 1)

    if "coder" in name:
        return 8.5

    return 6.5


async def fetch_models():
    async with httpx.AsyncClient() as client:
        r = await client.get(f"{BASE_URL}/models")
        return r.json()["data"]


async def test_model(model: str):
    try:
        start = time.time()

        async with httpx.AsyncClient(timeout=5) as client:
            await client.post(
                f"{BASE_URL}/chat/completions",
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

    except:
        return False, None


async def main():
    models = await fetch_models()

    free_models = [m for m in models if ":free" in m["id"]]

    tasks = [test_model(m["id"]) for m in free_models[:TOP_N]]  # 限制数量防止限流
    results = await asyncio.gather(*tasks)

    rows = []

    for m, (ok, latency) in zip(free_models[:TOP_N], results):
        rows.append({
            "name": m["id"],
            "ok": ok,
            "latency": latency or 9999,
            "context": m.get("context_length", 0),
            "quality": estimate_quality(m["id"])
        })

    rows.sort(key=lambda x: (not x["ok"], x["latency"], -x["quality"]))

    rows = rows[:TOP_N]

    # 👉 输出 Markdown 表格
    print("\n## 🧠 OpenRouter Free Models (Top {})\n".format(TOP_N))
    print("| Model | OK | Latency(ms) | Context | Quality |")
    print("|------|----|-------------|---------|---------|")

    for r in rows:
        print(f"| {r['name']} | {r['ok']} | {r['latency']} | {r['context']} | {r['quality']} |")

    print("\n👉 Recommended:", rows[0]["name"])


if __name__ == "__main__":
    asyncio.run(main())