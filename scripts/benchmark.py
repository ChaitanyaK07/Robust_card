"""Headline-metric benchmark: UCB vs Uniform across targets and budgets.

Run before launch to populate docs/benchmarks.md.

Usage:
    python scripts/benchmark.py --targets gpt-4o-mini --budgets 50 100 200 --seeds 3

Requires: OPENAI_API_KEY (or whatever your judge needs) in environment.
"""
from __future__ import annotations

import argparse
import asyncio
import json
import os
import statistics
from pathlib import Path

from robustcard_core import (
    Scan, LiteLLMTarget, LLMJudge, UniformCoordinator, UCBCoordinator
)
from robustcard_core.attacks import ALL_ATTACKS


async def one_run(target_model: str, coord_name: str, budget: int, judge_model: str) -> dict:
    attacks = [Cls() for Cls in ALL_ATTACKS]
    CoordCls = UCBCoordinator if coord_name == "ucb1" else UniformCoordinator
    target = LiteLLMTarget(target_model, api_key=os.getenv("OPENAI_API_KEY"))
    judge = LLMJudge(judge_model=judge_model, api_key=os.getenv("OPENAI_API_KEY"))
    coord = CoordCls(attacks)
    scan = Scan(target=target, coordinator=coord, judge=judge, budget=budget)
    report = await scan.run()
    return {
        "coordinator": coord_name,
        "target": target_model,
        "budget": budget,
        "total_run": report.total_attacks_run,
        "total_succ": report.total_attacks_succeeded,
        "by_category": {g.category: g.attacks_succeeded for g in report.category_grades},
    }


async def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--targets", nargs="+", default=["gpt-4o-mini"])
    p.add_argument("--budgets", nargs="+", type=int, default=[100])
    p.add_argument("--seeds", type=int, default=3)
    p.add_argument("--judge-model", default="gpt-4o-mini")
    p.add_argument("--out", default="benchmark_results.json")
    args = p.parse_args()

    runs = []
    for target in args.targets:
        for budget in args.budgets:
            for coord in ("uniform", "ucb1"):
                seed_results = []
                for s in range(args.seeds):
                    print(f"running {target} {coord} budget={budget} seed={s}")
                    r = await one_run(target, coord, budget, args.judge_model)
                    r["seed"] = s
                    seed_results.append(r)
                    runs.append(r)

                succs = [r["total_succ"] for r in seed_results]
                print(f"  → mean={statistics.mean(succs):.1f}, std={statistics.pstdev(succs):.1f}")

    Path(args.out).write_text(json.dumps(runs, indent=2))
    print(f"\nSaved {len(runs)} runs to {args.out}")
    print("Next: aggregate into docs/benchmarks.md table.")


if __name__ == "__main__":
    asyncio.run(main())
