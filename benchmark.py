"""Reproduce the numbers in the demo: python3 benchmark.py"""
import json

from core import run_benchmark

if __name__ == "__main__":
    results = run_benchmark()
    for mode, r in results.items():
        print(f"{mode:8s} caught {r['fraud_caught']}/{r['fraud_total']} "
              f"({r['catch_rate']:.0%})  false blocks {r['false_blocks']}  "
              f"tokens {r['tokens_sent']:,} vs {r['tokens_baseline']:,} stuffed "
              f"(-{r['token_reduction_pct']}%)")
    with open("benchmark-results.json", "w") as f:
        json.dump(results, f, indent=2)
    print("wrote benchmark-results.json")
