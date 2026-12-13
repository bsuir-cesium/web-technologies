.PHONY: fmt typecheck check lab1 lab2

fmt:
	uv run ruff format . && uv run ruff check --fix .

typecheck:
	uv run mypy labs/lab-01 labs/lab-02

lab1:
	cd labs/lab-01 && docker build -t lab1 . && docker run --rm -p 8080:80 lab1

lab2:
	cd labs/lab-02 && docker build -t lab2 . && docker run --rm -p 8080:80 lab2

check: fmt typecheck
