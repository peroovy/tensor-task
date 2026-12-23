FROM python:3.11.18-alpine3.25

WORKDIR /app

COPY pyproject.toml .
COPY orgtree ./orgtree

RUN pip install --no-cache-dir .

ENTRYPOINT ["orgtree"]
