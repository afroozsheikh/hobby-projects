# Hobby projects

## Projects

### [Banking System](banking_system/)

**Goal:** build an in-memory banking system in Python as one `BankingSystem` class. It grows over four levels, and each level adds requirements that the design from the earlier levels has to absorb.

By the end, the system can:

1. **Hold accounts and move money.** Create accounts, deposit into them and transfer between them. Anything that would make a balance negative, or that names an account that doesn't exist, is rejected and changes nothing.
2. **Rank accounts by spending.** List the accounts that have sent out the most money. This means keeping a running total of outgoing money for each account, not just its balance.
3. **Run scheduled payments.** A payment is set up at one time and goes out at a later one. When it comes due it runs before anything else happens at that time. If the money isn't there it is skipped, and until it runs it can be cancelled.
4. **Merge accounts and answer questions about the past.** Merging moves one account's balance, its spending total and its pending payments into another, and the merged-away account stops existing. The system can also say what any account's balance was at any earlier time, including accounts that were merged away and IDs that were later reused for a new account.

What it exercises:

- **State that changes over time.** Every call carries a timestamp. From Level 3 on, things also happen between calls, so every operation first has to bring the system up to date. Level 4 needs a record of the past, not just the current state.
- **Invariants.** Money is never created or lost, a balance never goes below zero, and a failed operation leaves everything as it was.
- **Designing for change.** Shortcuts that work early on, such as storing only a balance per account ID, break in later levels and have to be refactored. Part of the exercise is seeing which design choices hold up.
- **Edge cases and ordering.** These include payments due at the same moment, a payment due at the exact time of another call, and an ID that is merged away and then created again.

**Done means** all four levels pass their tests, every edge case above is handled, the code is easy to read, and the cost of the ranking and history queries is stated.

## Running a project's tests

Each project folder has the brief (`README.md`), a starter module and a pytest file. From the repo root:

```bash
pip install pytest
cd banking_system
pytest -v                # every level
pytest -k level1 -v      # one level at a time
```

When I finish a project, my solution goes in a `solution/` folder inside it.
