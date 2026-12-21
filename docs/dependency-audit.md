# Dependency audit — preliminary, not release approval
Inspected source configuration or README on all 21 repositories. Default branch files are mutable; pin exact revisions before installation.
| Tool | Evidence path | Gate |
|---|---|---|
| LangGraph | libs/langgraph/pyproject.toml | Python >=3.11; pinned CI subset |
| Huey | pyproject.toml | SQLite backend; avoid optional servers |
| LiteLLM | pyproject.toml | 1.116.0; supply-chain review; live disabled |
| Mem0 | pyproject.toml | optional LiteLLM <1.98 conflicts with selected fork version; isolate; telemetry review |
| Langfuse | package.json | Node 26/pnpm; install scripts and infrastructure review |
| SearXNG | requirements.txt | separate service, AGPL compliance |
| Crawl4AI | pyproject.toml | unclecode-litellm==1.81.13 provenance review; no stealth/bypass |
| Playwright | package.json | upstream Node source; separately pin Python SDK/browser binaries |
| Requests | pyproject.toml | urllib3/idna/certifi/charset-normalizer audit |
| trendspyg | pyproject.toml | Selenium/Requests; permitted RSS only until authorization |
| ARIS | README.md | CLI/MCP script inventory pending |
| BERTopic | pyproject.toml | numerical/model stack; isolate |
| scikit-learn | pyproject.toml | Python >=3.12; native wheels |
| ComfyUI | requirements.txt | Torch and custom nodes/model rights; isolate |
| VieNeu | pyproject.toml | unsafe-best-match index strategy; explicit trusted index and hashes required |
| FFmpeg | configure | native build flags and binary provenance pending |
| faster-whisper | requirements.txt | CTranslate2/ONNX/native wheels and weights |
| Guardrails | pyproject.toml | LiteLLM dependency; validator provenance |
| DuckDB | CMakeLists.txt | native build/extensions provenance |
| Optuna | pyproject.toml | SQLAlchemy/Alembic; sequential SQLite |
| Desktop | ci/windows-py312.lock | pinned CI subset only; license pending |
No new installs or live calls. Upstream parent metadata not exposed by connector. Source links in package manifests are identity evidence, not fork provenance. Full transitive lock, vulnerability audit, SBOM, model licenses and binary verification remain release gates.
