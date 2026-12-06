# Contributing

Thank you for taking a look.

- **Questions and problems:** open an issue with one of the forms. To check your own invoices, use *Use it with your data*.
- **Corrections:** a regulatory correction needs the current official text and a reproducible SYNTHETIC example. A policy correction needs the exact section, effective date, day basis and expected boundaries.
- **Changes:** open a pull request against `main`. Every change goes through a pull request, the required checks and a review by the owner. Rule titles change in Python, YAML and the README together; a test checks that they match.
- **Data:** only SYNTHETIC fixtures. Never post names, real container identifiers, invoice documents, account details or private correspondence.
- **AI assistance:** say in the pull request which model built the change and which one reviewed it. Acceptance is the same for everyone: the tests.

## Run the checks

```sh
python3 -m venv .venv && . .venv/bin/activate
pip install -e ".[test]" ruff==0.16.9 mypy==2.4.1
ruff check . && ruff format --check .
mypy
pytest -q
python scripts/build_reports.py --check
node --test tests/js/calc.test.cjs
```
