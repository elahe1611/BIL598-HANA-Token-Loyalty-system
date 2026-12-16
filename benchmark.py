import time
import pandas as pd
from itertools import product

results = []

tester = w3.provider.ethereum_tester

cycle = [
    ("earn", shop, customer1, 500),
    ("transfer", customer1, customer2, 10),
    ("redeem", customer1, customer1, 15),
    ("earn", shop, customer2, 200),
    ("redeem", customer2, customer2, 5)
]

chain_tx = lambda op, a, b, n: execute_transaction(contract.functions.earn(b, n) if op == "earn" else contract.functions.redeem(n) if op == "redeem" else contract.functions.transfer(b, n), a)

for n, repeat in product([10, 100, 500, 1000], range(1, 6)):
    workload = cycle * (n // 5)
    db.execute("DELETE FROM history")
    db.execute("UPDATE accounts SET balance = 0")
    snap = tester.take_snapshot()


    start = time.perf_counter()
    sql_results = [db_tx(*tx) for tx in workload]
    sql_time = time.perf_counter() - start

    start = time.perf_counter()
    receipts = [chain_tx(*tx) for tx in workload]
    chain_time = time.perf_counter() - start

    success = sum(r.status for r in receipts)
    gas = sum(r.gasUsed for r in receipts)

    assert success == n
    assert db_balance(customer1) == contract.functions.balances(customer1).call()
    assert db_balance(customer2) == contract.functions.balances(customer2).call()

    results.append(["SQLite", n, repeat, sql_time, sql_time * 1000 / n, n / sql_time, 100, None])
    results.append(["Blockchain", n, repeat, chain_time, chain_time * 1000 / n, n / chain_time, success * 100 / n, gas / n])

    tester.revert_to_snapshot(snap)
    print("Completed:", n, "transactions, repeat", repeat)
df = pd.DataFrame(results, columns=[
    "System", "Transactions", "Repeat",
    "Execution_Time_s", "Latency_ms",
    "TPS", "Success_Rate", "Average_Gas"
])

summary = df.groupby(["System", "Transactions"]).mean(numeric_only=True).drop(columns="Repeat").reset_index()

display(summary.round(4))

