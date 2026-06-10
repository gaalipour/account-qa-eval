from __future__ import annotations

from collections import defaultdict

from eval.models import EvalReport


def print_report(report: EvalReport) -> str:
    lines = [
        f"\n{'='*70}",
        f"  EVAL REPORT: {report.agent_name} ({report.model})",
        f"  {report.total_cases} cases × {report.runs_per_case} runs",
        f"{'='*70}",
        "",
        f"  Overall Score: {report.overall_score:.1%}",
        "",
        "  By Category:",
    ]
    for cat, score in sorted(report.by_category.items()):
        bar = "█" * int(score * 20) + "░" * (20 - int(score * 20))
        lines.append(f"    {cat:<15} {bar} {score:.1%}")

    lines.append(f"\n  {'Case':<8} {'Run':>4} {'Score':>6}  {'Explanation'}")
    lines.append(f"  {'-'*8} {'-'*4} {'-'*6}  {'-'*40}")

    case_avgs: dict[str, list[float]] = defaultdict(list)
    for r in report.results:
        case_avgs[r.case_id].append(r.grade)

    prev_case = None
    for r in report.results:
        case_label = r.case_id if r.case_id != prev_case else ""
        prev_case = r.case_id
        expl = r.grade_explanation[:50]
        lines.append(f"  {case_label:<8} {r.run_index:>4} {r.grade:>6.1%}  {expl}")

    lines.append(f"\n  Per-Case Averages:")
    lines.append(f"  {'Case':<8} {'Avg':>6}  {'Answer (run 0)'}")
    lines.append(f"  {'-'*8} {'-'*6}  {'-'*50}")
    for case_id, scores in case_avgs.items():
        avg = sum(scores) / len(scores)
        first_answer = next(r.answer for r in report.results if r.case_id == case_id and r.run_index == 0)
        lines.append(f"  {case_id:<8} {avg:>6.1%}  {first_answer[:50]}")

    lines.append(f"\n{'='*70}\n")
    output = "\n".join(lines)
    print(output)
    return output


def compare(baseline: EvalReport, improved: EvalReport) -> str:
    lines = [
        f"\n{'='*70}",
        f"  COMPARISON: {baseline.agent_name} vs {improved.agent_name}",
        f"{'='*70}",
        "",
        f"  Overall: {baseline.overall_score:.1%} → {improved.overall_score:.1%}"
        f"  ({improved.overall_score - baseline.overall_score:+.1%})",
        "",
        "  By Category:",
        f"  {'Category':<15} {'Baseline':>10} {'Improved':>10} {'Delta':>10}",
        f"  {'-'*15} {'-'*10} {'-'*10} {'-'*10}",
    ]

    all_cats = sorted(set(list(baseline.by_category) + list(improved.by_category)))
    for cat in all_cats:
        b = baseline.by_category.get(cat, 0)
        i = improved.by_category.get(cat, 0)
        delta = i - b
        marker = "▲" if delta > 0 else "▼" if delta < 0 else "="
        lines.append(f"  {cat:<15} {b:>10.1%} {i:>10.1%} {marker}{abs(delta):>8.1%}")

    # Per-case comparison
    base_avgs: dict[str, float] = defaultdict(float)
    imp_avgs: dict[str, float] = defaultdict(float)
    for r in baseline.results:
        base_avgs[r.case_id] += r.grade / baseline.runs_per_case
    for r in improved.results:
        imp_avgs[r.case_id] += r.grade / improved.runs_per_case

    lines.append(f"\n  Per-Case:")
    lines.append(f"  {'Case':<8} {'Baseline':>10} {'Improved':>10} {'Delta':>10}")
    lines.append(f"  {'-'*8} {'-'*10} {'-'*10} {'-'*10}")
    for case_id in sorted(set(list(base_avgs) + list(imp_avgs))):
        b = base_avgs.get(case_id, 0)
        i = imp_avgs.get(case_id, 0)
        delta = i - b
        marker = "▲" if delta > 0.01 else "▼" if delta < -0.01 else "="
        lines.append(f"  {case_id:<8} {b:>10.1%} {i:>10.1%} {marker}{abs(delta):>8.1%}")

    lines.append(f"\n{'='*70}\n")
    output = "\n".join(lines)
    print(output)
    return output
