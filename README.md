# Trab 7

## Setup

```bash
uv sync
```

## Uso

```bash
uv run python main.py validate test.yaml
uv run python main.py search test.yaml --node n1 --resource r8 --ttl 4 --algo flooding
uv run python main.py compare test.yaml --ttl 4 --runs 30
uv run python test.py
```
