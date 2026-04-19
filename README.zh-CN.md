# OpenRouter 免费模型查找器

自动查找并测试 OpenRouter 上的免费模型，按延迟和质量排序。

提供两种使用方式：命令行版本 和 FastAPI Web API 版本。

[English](./README.md) | 简体中文

## 功能

- 🧠 自动获取所有免费模型列表
- ⚡ 测试模型可用性和延迟
- 📊 按延迟升序、质量降序排序
- 🔝 输出 TOP N 推荐模型（可配置）
- 🌐 提供 REST API 接口（带缓存）

## 安装

```bash
git clone <你的仓库地址>
cd find_openrouterfree
pip install -r requirements.txt
```

## 配置

复制 `.env.example` 到 `.env` 并填写配置：

```bash
cp .env.example .env
```

编辑 `.env`:

```env
# OpenRouter API 密钥，从 https://openrouter.ai/keys 获取
OPENROUTER_API_KEY=your_api_key_here

# 显示前 N 个模型，默认 10
TOP_N=10

# 缓存时间（秒，仅 API 版本有效），默认 60
CACHE_TTL=60
```

## 使用

### 命令行版本

直接运行输出 Markdown 表格：

```bash
python free_models_cli.py
```

输出示例：

```
## 🧠 OpenRouter Free Models (Top 10)

| Model | OK | Latency(ms) | Context | Quality |
|------|----|-------------|---------|---------|
| ...  | ...|  ...        | ...     | ...     |

👉 Recommended: model_name
```

### Web API 版本

启动 FastAPI 服务：

```bash
uvicorn free_models_api:app --host 0.0.0.0 --port 8000
```

访问接口：

```
GET http://localhost:8000/free-models
```

响应示例：

```json
{
  "recommended": "model/name:free",
  "models": [...],
  "cached": false
}
```

API 文档：
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## 排序规则

1. 可用模型优先
2. 延迟越低排名越高
3. 质量评分越高排名越高

## 依赖

- Python 3.8+
- httpx
- python-dotenv
- fastapi (仅 API 版本需要)
- uvicorn (仅 API 版本需要)

## 许可证

MIT
