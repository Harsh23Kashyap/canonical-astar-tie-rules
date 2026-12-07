# Environment

Fresh machine setup (macOS or Linux, no GPU):

```
# 1. uv (any recent release; 0.11.31 was used)
# 2. Python environment
cd environment
uv sync --frozen          # installs numpy 2.2.6, scipy 1.15.3, pytest 8.4.2 from uv.lock into environment/.venv
# 3. Data (ODC-By 1.0), into the shared cache path the code expects
mkdir -p <root>/cache/datasets/movingai-dao && cd <root>/cache/datasets/movingai-dao
curl -fLO https://movingai.com/benchmarks/dao/dao-map.zip
curl -fLO https://movingai.com/benchmarks/dao/dao-scen.zip
shasum -a 256 dao-map.zip dao-scen.zip   # compare with FEASIBILITY.md
unzip -q dao-map.zip -d maps && unzip -q dao-scen.zip -d scen
```

The data path is `../../cache/datasets/movingai-dao` relative to the package (set `MOVINGAI_DAO_DIR` to use another folder). Tests: `environment/.venv/bin/python -m pytest -q tests` from the package root.
