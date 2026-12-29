FROM python:3.12-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONUTF8=1

COPY pyproject.toml LICENSE README.md theseus_mcp.py theseus_studio.py nous6.py nous_bench.py nous_mcp.py nous_legat_audit.py ./
COPY theseus ./theseus
COPY nous ./nous
COPY capsules ./capsules

RUN pip install --no-cache-dir -e . && python -B -X utf8 theseus_mcp.py --self-test

ENTRYPOINT ["python", "-B", "-X", "utf8", "theseus_mcp.py"]
