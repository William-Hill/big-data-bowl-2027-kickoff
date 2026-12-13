FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

COPY pyproject.toml README.md ./
COPY src ./src
COPY scripts ./scripts
COPY docs/workshop-analysis-plan.json docs/athleticism-plan.json \
     docs/opportunity-plan.json docs/interior-line-plan.json \
     docs/pedigree-pilot.json docs/experiment-catalog.json docs/pose-plan.json \
     docs/workshop-slides.html ./docs/

RUN pip install --no-cache-dir '.[web,research,cache]'
RUN python scripts/write_fixture_data.py --data-root data/fixture

ENV BDB2027_DATA_ROOT=/app/data/fixture
ENV PORT=8000

EXPOSE 8000

CMD ["sh", "-c", "uvicorn bdb2027.web.app:app --host 0.0.0.0 --port ${PORT:-8000}"]
