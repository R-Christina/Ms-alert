FROM python:3.13-slim

WORKDIR /app

# gcc requis pour compiler certaines dépendances
RUN apt-get update && apt-get install -y \
    gcc \
    build-essential \
    python3-dev \
    zlib1g-dev \
    libffi-dev \
    && rm -rf /var/lib/apt/lists/*

RUN pip install poetry==1.8.3

COPY alert/pyproject.toml alert/poetry.lock* ./

RUN poetry config virtualenvs.create false \
    && poetry install --no-interaction --no-ansi --only main

COPY alert/src/alert ./alert

CMD ["uvicorn", "alert.main:app", "--host", "0.0.0.0", "--port", "8005"]