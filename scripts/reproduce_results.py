#!/usr/bin/env python3
"""Reproduce IEEE LATAMT manuscript 11012 tables and V31 sensitivity checks.

Python 3.9+ standard library only. Run from any working directory:
    python scripts/reproduce_results.py
"""
from __future__ import annotations

import csv
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
RESULTS = ROOT / "results"
DIMS = ("PP", "CI", "SP", "PR")
CITIES = ("Pasto", "Bucaramanga", "Medellín", "Guadalajara", "León", "Querétaro")
TOLERANCE = 1e-10


def load(name):
    with (DATA / name).open(newline="", encoding="utf-8-sig") as handle:
        return list(csv.DictReader(handle))


def output(name, header, rows):
    RESULTS.mkdir(parents=True, exist_ok=True)
    with (RESULTS / name).open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(header)
        writer.writerows(rows)


def require(condition, description):
    if not condition:
        raise AssertionError("VERIFICATION FAILED: " + description)


def near(actual, expected, description):
    require(abs(actual - expected) < TOLERANCE,
            f"{description}: got {actual:.12f}, expected {expected:.12f}")


def parse_rating(value):
    if value == "ND":
        return None
    score = int(value)
    require(score in (1, 2, 3), f"invalid ordinal category: {value}")
    return score


def matrix(ratings, field):
    result = {city: {} for city in CITIES}
    for row in ratings:
        city, dimension = row["municipality"], row["dimension"]
        require(city in result and dimension in DIMS, f"unknown city/dimension: {city}/{dimension}")
        require(dimension not in result[city], f"duplicate record: {city}/{dimension}")
        result[city][dimension] = parse_rating(row[field])
    require(all(set(v) == set(DIMS) for v in result.values()), "each city must have all four dimensions")
    return result


def concordance(a, b, weight):
    """Ordinal directed concordance, not a weighted arithmetic mean of ordinal scores."""
    require(all(a[d] is not None and b[d] is not None for d in DIMS),
            "concordance requires complete four-dimension profiles")
    def symbol(i, j):
        return 1.0 if i > j else (0.5 if i == j else 0.0)
    return sum(weight[d] * symbol(a[d], b[d]) for d in DIMS)


def linear_weighted_kappa(pairs):
    observed = [tuple(parse_rating(v) for v in pair) for pair in pairs]
    jointly_numeric = [(a, b) for a, b in observed if a is not None and b is not None]
    n = len(jointly_numeric)
    require(n > 0, "no jointly numeric assessor pairs")
    row_marginals = Counter(a for a, _ in jointly_numeric)
    col_marginals = Counter(b for _, b in jointly_numeric)
    w = lambda a, b: 1.0 - abs(a - b) / 2.0
    po = sum(w(a, b) for a, b in jointly_numeric) / n
    pe = sum(row_marginals[a] * col_marginals[b] * w(a, b)
             for a in (1, 2, 3) for b in (1, 2, 3)) / (n * n)
    require(pe < 1, "weighted kappa undefined (expected agreement = 1)")
    return {
        "n": n,
        "exact": sum(a == b for a, b in jointly_numeric),
        "nd_excluded": len(observed) - n,
        "observed_weighted_agreement": po,
        "expected_weighted_agreement": pe,
        "kappa": (po - pe) / (1.0 - pe),
        "contingency": Counter(jointly_numeric),
    }


def evaluate():
    ratings = load("municipal_ratings_2024.csv")
    assessors = load("independent_assessor_ratings.csv")
    weights_rows = load("weight_scenarios.csv")
    reference_rows = load("workbook_reference_sensitivity.csv")

    require(len(ratings) == 24, "expected 24 city-dimension records")
    require(len({r['record_id'] for r in ratings}) == 24, "duplicate record ID")
    strict = matrix(ratings, "strict_rating")
    forced = matrix(ratings, "forced_hypothesis")
    stress = matrix(ratings, "five_cell_stress_hypothesis")
    numeric = sum(v is not None for city in CITIES for v in strict[city].values())
    nd = 24 - numeric
    require((numeric, nd) == (15, 9), "strict 15 numeric / 9 ND")
    complete = [city for city in CITIES if all(x is not None for x in strict[city].values())]
    require(complete == ["Medellín", "León"], "only Medellín/León have strict complete profiles")
    expected_stress_ids = {"T07", "T31", "T04", "T10", "T34"}
    actual_stress_ids = set()
    for r in ratings:
        s, f, t = (parse_rating(r[x]) for x in
                   ("strict_rating", "forced_hypothesis", "five_cell_stress_hypothesis"))
        if s is not None:
            require(f == s == t, f"adjudicated score must be unchanged: {r['record_id']}")
        if t != f:
            require(s is None and f == 2 and t == 1,
                    f"invalid stress shift for {r['record_id']}")
            actual_stress_ids.add(r['record_id'])
    require(actual_stress_ids == expected_stress_ids, "five-cell stress IDs")

    require(len(assessors) == 24 and {x["record_id"] for x in assessors} ==
            {x["record_id"] for x in ratings}, "assessor pairing IDs")
    agreement = linear_weighted_kappa([(r["assessor_A"], r["assessor_B"]) for r in assessors])
    require((agreement["n"], agreement["exact"], agreement["nd_excluded"]) == (15, 14, 9),
            "assessor subset: 15 numeric, 14 exact agreements, 9 ND")
    near(agreement["kappa"], 0.7761194029850746, "linearly weighted Cohen kappa")
    require(agreement["contingency"] == Counter({(2, 2): 12, (3, 3): 2, (1, 2): 1}),
            "joint numeric assessor contingency")

    weights = {}
    for r in weights_rows:
        label = r["scenario"]
        require(label not in weights, "duplicate weight vector")
        weights[label] = {d: float(r[d]) for d in DIMS}
        near(sum(weights[label].values()), 1.0, "weights sum to one")
    require(list(weights) == ["Equal", "Institution-oriented", "Infrastructure-oriented", "Market-oriented"],
            "four scenario ordering")

    table_iii = []
    for city in CITIES:
        cells = strict[city]
        table_iii.append([city] + [cells[d] if cells[d] is not None else "ND" for d in DIMS] +
                         [sum(cells[d] is not None for d in DIMS), 4])
    output("table_iii_municipal_matrix.csv", ["Municipality", *DIMS, "Numeric_records", "Total_dimensions"], table_iii)

    table_iv = []
    published_iv = {"Equal": 0.625, "Institution-oriented": 0.675,
                    "Infrastructure-oriented": 0.600, "Market-oriented": 0.575}
    for name, weight in weights.items():
        val = concordance(strict["Medellín"], strict["León"], weight)
        near(val, published_iv[name], f"Table IV / {name}")
        table_iv.append([name] + [weight[d] for d in DIMS] + [f"{val:.3f}"])
    output("table_iv_medellin_leon.csv", ["Weight_scenario", *DIMS,
                                          "Concordance_Medellin_relative_to_Leon"], table_iv)

    reference = {(r["matrix"], r["weight_scenario"], r["municipality"]):
                 float(r["workbook_cached_mean_concordance"]) for r in reference_rows}
    require(len(reference) == 48, "48 unique source-workbook sensitivity results")
    sensitivity_all = []
    sensitivity_map = {}
    for matrix_label, matrix_data in [("FORZADA", forced), ("ESTRES5", stress)]:
        for name, weight in weights.items():
            for city in CITIES:
                val = sum(concordance(matrix_data[city], matrix_data[other], weight)
                          for other in CITIES if other != city) / (len(CITIES) - 1)
                key = (matrix_label, name, city)
                require(key in reference, f"missing source reference: {key}")
                near(val, reference[key], f"workbook V31 sensitivity {key}")
                sensitivity_map[key] = val
                sensitivity_all.append([matrix_label, name, city, f"{val:.3f}"])
    output("exploratory_sensitivity_all_weights.csv",
           ["Matrix", "Weight_scenario", "Municipality", "Mean_directed_concordance"], sensitivity_all)

    expected_table_v = {
        "Pasto": (0.550, 0.375), "Bucaramanga": (0.400, 0.525),
        "Medellín": (0.675, 0.800), "Guadalajara": (0.550, 0.225),
        "León": (0.550, 0.675), "Querétaro": (0.275, 0.400),
    }
    table_v = []
    for city in CITIES:
        f = sensitivity_map[("FORZADA", "Equal", city)]
        s = sensitivity_map[("ESTRES5", "Equal", city)]
        near(f, expected_table_v[city][0], f"Table V forced / {city}")
        near(s, expected_table_v[city][1], f"Table V stress / {city}")
        table_v.append([city, f"{f:.3f}", f"{s:.3f}", f"{s-f:+.3f}"])
    output("table_v_sensitivity_equal_weights.csv",
           ["Municipality", "Forced_completion", "Five_cell_stress", "Difference"], table_v)

    output("inter_rater_agreement.csv", ["Joint_numeric", "Exact_matches", "ND_excluded",
          "Exact_agreement_percent", "Observed_weighted_agreement", "Expected_weighted_agreement",
          "Linear_weighted_Cohen_kappa"], [[agreement["n"], agreement["exact"], agreement["nd_excluded"],
          f"{100*agreement['exact']/agreement['n']:.4f}",
          f"{agreement['observed_weighted_agreement']:.9f}",
          f"{agreement['expected_weighted_agreement']:.9f}",
          f"{agreement['kappa']:.9f}"]])

    summary = """REPRODUCIBILITY CHECKS - IEEE LATAMT MANUSCRIPT 11012
===================================================
PASS  Table III strict matrix: 24 records, 15 numeric / 9 ND.
PASS  Exactly two complete city profiles: Medellín and León.
PASS  Assessor subset: n=15; 14 exact matches (93.3333%); 9 ND excluded.
PASS  Linear weighted Cohen kappa = {k:.9f} (manuscript rounded 0.776).
PASS  Table IV: equal 0.625, institutional 0.675, infrastructure 0.600, market 0.575.
PASS  Table V: all six manuscript values under each of forced/stress matrices.
PASS  Full 48 exploratory values matched workbook V31 cached results.
PASS  Exactly five hypothetical 2 -> 1 stress modifications.

IMPORTANT SCIENTIFIC LIMITS:
- ND is not zero or a low rating. Strict matrix does not allow full six-city ranking.
- Forced/stress values are hypothetical, not observed municipal data.
- Kappa describes ONLY jointly numeric assessor ratings, not all 24 records.
- External documentary sources and copyright permissions have not been independently validated.
""".format(k=agreement["kappa"])
    (RESULTS / "verification_summary.txt").write_text(summary, encoding="utf-8")
    return summary


if __name__ == "__main__":
    print(evaluate())
