.PHONY: lint type test eval gen

lint:
	ruff check .

type:
	mypy src

test:
	pytest

gen:
	python scripts/gen_dataset.py --out data/golden/cases.jsonl --n 60

eval:
	PYTHONPATH=src python scripts/run_eval.py --dataset data/golden/cases.jsonl --limit 10