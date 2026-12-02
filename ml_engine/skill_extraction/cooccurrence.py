"""Compute skill co-occurrence pairs across job descriptions and candidate profiles."""
from collections import Counter
from itertools import combinations
from typing import Dict, List, Tuple


def compute_skill_cooccurrence(skill_sets: List[List[str]], top_n: int = 15) -> List[Dict[str, object]]:
    pair_counts: Counter[Tuple[str, str]] = Counter()
    for skills in skill_sets:
        unique = sorted({s.strip() for s in skills if s and s.strip()})
        for a, b in combinations(unique, 2):
            pair_counts[(a, b)] += 1
    return [
        {"skill_a": a, "skill_b": b, "cooccurrence_count": cnt}
        for (a, b), cnt in pair_counts.most_common(top_n)
    ]
