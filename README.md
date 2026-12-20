# Hobby projects

One interview-style problem a day while I prepare for software-engineering interviews at AI labs. Claude sets the problem and coaches me with hints; I write the solutions myself.

## Categories

| Day | Category |
|---|---|
| Mon | Progressive OOP build |
| Tue | Concurrency, async and file systems |
| Wed | LLM infrastructure |
| Thu | Fault tolerance and distributed systems |
| Fri | System design write-up |
| Sat | Bigger LLM-infrastructure or multimodal build (2 to 3 hours) |
| Sun | Free choice: a Part 2 of an earlier problem, or a new one |

## Problems

| Date | Category | Problem |
|---|---|---|
| 2026-12-21 | Progressive OOP build | [Banking System](2026-12-21-banking_system/) |

## Running a problem's tests

Each coding problem's folder has the brief (`README.md`), a starter module and a pytest file. From the repo root:

```bash
pip install pytest
cd 2026-12-21-banking_system
pytest -v                # every level
pytest -k level1 -v      # one level at a time
```

When I finish a problem, my solution goes in a `solution/` folder inside it.
