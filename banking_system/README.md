# Banking System

**Time box:** about 90 minutes

**Why this one:** it's the four-level format of the Anthropic CodeSignal assessment, and banking is a classic in it. It shows you can design state that survives changing requirements, keep invariants true when events fire on a clock, and refactor quickly while the timer runs.

## What we're trying to achieve

The goal is an in-memory banking system in Python, written as one `BankingSystem` class. It grows over four levels, and each level adds requirements that the design from the earlier levels has to absorb.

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

## How to work

- Solve one level at a time, and only read the next level once the current level's tests pass. The real test doesn't show you the next level until you've passed the current one.
- Run one level's tests with `pytest test_banking_system.py -k level1 -v` (then `level2`, and so on).
- Rough pacing: Level 1 15 min, Level 2 15 min, Level 3 30 min, Level 4 30 min.
- Python 3.10+, standard library only.

## Rules for every level

- Every method takes `timestamp` first. Timestamps are integers and strictly increase from one call to the next, so no two calls share one.
- Amounts are positive integers, and a balance never goes below 0.
- A failed operation returns `None` or `False` (as stated for each method), never raises, and changes no state at all.

## Level 1: accounts, deposits and transfers (about 15 min)

```python
class BankingSystem:
    def create_account(self, timestamp: int, account_id: str) -> bool: ...
    def deposit(self, timestamp: int, account_id: str, amount: int) -> int | None: ...
    def transfer(self, timestamp: int, source_account_id: str,
                 target_account_id: str, amount: int) -> int | None: ...
```

- `create_account` makes an account with balance 0. Returns `True`, or `False` if the ID already exists.
- `deposit` adds money and returns the new balance, or `None` if the account doesn't exist.
- `transfer` moves money and returns the **source** account's balance afterwards. Returns `None` if either account doesn't exist, the two IDs are the same, or the source has less than `amount`.
- Edge cases to think about: transferring the whole balance, and failed transfers leaving both accounts untouched.

```python
bank = BankingSystem()
bank.create_account(1, "alice")         # True
bank.create_account(2, "alice")         # False (already exists)
bank.create_account(3, "bob")           # True
bank.deposit(4, "alice", 500)           # 500
bank.deposit(5, "carol", 100)           # None (no such account)
bank.transfer(6, "alice", "bob", 200)   # 300 (alice's balance afterwards)
bank.transfer(7, "bob", "alice", 1000)  # None (bob only has 200)
bank.transfer(8, "alice", "alice", 10)  # None (same account)
bank.deposit(9, "bob", 1)               # 201
```

## Level 2: ranking (about 15 min)

```python
    def top_spenders(self, timestamp: int, n: int) -> list[str]: ...
```

- Returns up to `n` accounts ranked by **total outgoing money**: the sum of successful transfers out of the account. Deposits and incoming transfers don't count.
- Each entry is formatted `"<account_id>(<total_outgoing>)"`, e.g. `"alice(200)"`.
- Sort by total outgoing, highest first, and break ties by `account_id` in ascending order. Every existing account is ranked, including accounts with 0 outgoing.
- Edge cases to think about: `n` larger than the number of accounts, and failed transfers.

```python
bank = BankingSystem()
bank.create_account(1, "alice"); bank.create_account(2, "bob"); bank.create_account(3, "carol")
bank.deposit(4, "alice", 500)
bank.deposit(5, "carol", 1000)
bank.transfer(6, "alice", "bob", 200)   # 300
bank.transfer(7, "carol", "bob", 400)   # 600
bank.transfer(8, "bob", "alice", 50)    # 550
bank.top_spenders(9, 2)                 # ["carol(400)", "alice(200)"]
bank.top_spenders(10, 3)                # ["carol(400)", "alice(200)", "bob(50)"]
```

## Level 3: scheduled payments (about 30 min)

```python
    def schedule_payment(self, timestamp: int, account_id: str,
                         amount: int, delay: int) -> str | None: ...
    def cancel_payment(self, timestamp: int, account_id: str, payment_id: str) -> bool: ...
```

- `schedule_payment` schedules a payment out of the account, due at `timestamp + delay` (`delay >= 1`). It returns an ID `"payment1"`, `"payment2"`, ... numbered across the whole system in the order of successful calls, or `None` if the account doesn't exist. A failed call doesn't use up a number.
- When a payment comes due:
  - it runs before any operation whose timestamp is at or after its due time, including `top_spenders` and `cancel_payment`, and it counts as having happened at its due time;
  - payments due at the same time run in the order they were scheduled;
  - if the account holds less than `amount`, the payment is skipped (not retried) and the balance stays the same;
  - a payment that runs counts towards the account's outgoing total in `top_spenders`.
- `cancel_payment` returns `True` if it cancelled a pending payment. It returns `False` if the account doesn't exist, the payment doesn't exist or belongs to another account, or the payment has already run, been skipped or been cancelled.

```python
bank = BankingSystem()
bank.create_account(1, "alice")               # True
bank.deposit(2, "alice", 100)                 # 100
bank.schedule_payment(3, "alice", 60, 10)     # "payment1" (due at 13)
bank.schedule_payment(4, "alice", 60, 5)      # "payment2" (due at 9)
bank.schedule_payment(5, "bob", 10, 1)        # None (no such account)
bank.deposit(10, "alice", 10)                 # 50: payment2 ran at 9 (100 -> 40), then +10
bank.cancel_payment(11, "alice", "payment2")  # False (already ran)
bank.deposit(14, "alice", 5)                  # 55: payment1 came due at 13, but 50 < 60, so it was skipped
bank.top_spenders(15, 1)                      # ["alice(60)"]
bank.schedule_payment(16, "alice", 5, 10)     # "payment3"
bank.cancel_payment(17, "alice", "payment3")  # True
bank.cancel_payment(18, "alice", "payment3")  # False (already cancelled)
```

## Level 4: merges and balance history (about 30 min)

```python
    def merge_accounts(self, timestamp: int, account_id_1: str, account_id_2: str) -> bool: ...
    def get_balance(self, timestamp: int, account_id: str, time_at: int) -> int | None: ...
```

- `merge_accounts` merges account 2 into account 1. Account 1 gains account 2's balance and its outgoing total, and account 2's pending payments now belong to account 1. Account 2 stops existing, and its ID can be used to create a new account later. Returns `False` if the IDs are the same or either account doesn't exist.
- `get_balance` returns the account's balance at `time_at` (`0 <= time_at <= timestamp`). "At `time_at`" means after every operation and payment at that time. It returns `None` if no account with that ID existed at `time_at`.
- Edge cases to think about: a merged-away ID that is created again later, payments that moved between accounts, and `time_at` falling between two events.

```python
bank = BankingSystem()
bank.create_account(1, "alice"); bank.create_account(2, "bob")
bank.deposit(3, "alice", 100)                 # 100
bank.deposit(4, "bob", 50)                    # 50
bank.schedule_payment(5, "bob", 30, 10)       # "payment1" (due at 15)
bank.transfer(6, "bob", "alice", 10)          # 40
bank.merge_accounts(7, "alice", "bob")        # True: alice now holds 150
bank.deposit(8, "bob", 1)                     # None (bob no longer exists)
bank.top_spenders(9, 5)                       # ["alice(10)"] (bob's outgoing moved to alice)
bank.cancel_payment(10, "bob", "payment1")    # False (bob doesn't exist)
bank.get_balance(16, "alice", 15)             # 120: payment1 ran from alice's account at 15
bank.get_balance(17, "alice", 6)              # 110 (before the merge)
bank.get_balance(18, "bob", 6)                # 40
bank.get_balance(19, "bob", 7)                # None (merged away at 7)
bank.get_balance(20, "alice", 0)              # None (alice didn't exist yet)
```

## Stretch ideas

- **Complexity:** state the cost of `top_spenders` and `get_balance` in your design, then make `top_spenders` O(N log n) for N accounts and `get_balance` O(log h) for h history entries.
- **Cashback:** 2% of every completed payment comes back to the account 10 time units later, with `get_payment_status(timestamp, account_id, payment_id)` returning `"PENDING"`, `"DONE"`, `"SKIPPED"` or `"CANCELLED"`.
- **Recurring payments:** a payment that repeats every `k` time units until it is cancelled or skipped.
- **Thread safety:** make `transfer` safe when called from many threads at once, using per-account locks with a fixed lock order to avoid deadlock, and write a stress test that checks the total money in the system never changes (a good warm-up for Tuesday).
- **Property-based tests:** use Hypothesis to generate random operation sequences and check invariants, such as the total money equalling deposits minus completed payments.
