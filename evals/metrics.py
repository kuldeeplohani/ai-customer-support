
import math
import time
from statistics import mean, median

from app.ai.decide import decide
from evals.golden_emails import GOLDEN_EMAILS


def calculate_metrics():
    results = []
    latencies = []
    failures = 0

    print("\n========== METRICS EVALUATION ==========")

    for case in GOLDEN_EMAILS:
        if case["name"] != "pump-missing-with-order":
            continue
        print(f"\nRunning: {case['name']}")

        start = time.perf_counter()

        try:
            prediction = decide(case["email"])
            latency = time.perf_counter() - start

            latencies.append(latency)

            results.append({
                "name": case["name"],
                "expected_section": case["section"],
                "predicted_section": prediction.section,
                "expected_action": case["action"],
                "predicted_action": prediction.action,
            })

            print(
                f"Section: {prediction.section} | "
                f"Action: {prediction.action} | "
                f"Latency: {latency:.2f}s"
            )

        except Exception as error:
            failures += 1
            print(f"FAILED: {error}")

    total = len(GOLDEN_EMAILS)
    successful = len(results)

    if successful == 0:
        print("\nNo successful executions.")
        return

    section_correct = sum(
        r["expected_section"] == r["predicted_section"]
        for r in results
    )

    action_correct = sum(
        r["expected_action"] == r["predicted_action"]
        for r in results
    )

    # Treat escalation as the positive class.
    tp = sum(
        r["expected_action"] == "escalate"
        and r["predicted_action"] == "escalate"
        for r in results
    )

    fp = sum(
        r["expected_action"] == "reply"
        and r["predicted_action"] == "escalate"
        for r in results
    )

    fn = sum(
        r["expected_action"] == "escalate"
        and r["predicted_action"] == "reply"
        for r in results
    )

    tn = sum(
        r["expected_action"] == "reply"
        and r["predicted_action"] == "reply"
        for r in results
    )

    precision = tp / (tp + fp) if tp + fp else 0
    recall = tp / (tp + fn) if tp + fn else 0

    f1 = (
        2 * precision * recall / (precision + recall)
        if precision + recall else 0
    )

    latencies.sort()
    p95_index = math.ceil(0.95 * len(latencies)) - 1

    print("\n========== FINAL METRICS ==========")

    print(f"Total test cases       : {total}")
    print(f"Successful executions  : {successful}")
    print(f"Failed executions      : {failures}")
    print(f"Execution success rate : {successful / total * 100:.2f}%")

    print("\n--- Accuracy ---")
    print(f"Section accuracy       : {section_correct / successful * 100:.2f}%")
    print(f"Action accuracy        : {action_correct / successful * 100:.2f}%")

    print("\n--- Escalation Metrics ---")
    print(f"Precision               : {precision * 100:.2f}%")
    print(f"Recall                  : {recall * 100:.2f}%")
    print(f"F1-score                : {f1 * 100:.2f}%")

    print("\n--- Confusion Matrix ---")
    print("                    Predicted")
    print("                 Escalate  Reply")
    print(f"Actual Escalate     {tp:3}     {fn:3}")
    print(f"Actual Reply        {fp:3}     {tn:3}")

    print("\n--- Latency ---")
    print(f"Average latency       : {mean(latencies):.2f} seconds")
    print(f"Median latency        : {median(latencies):.2f} seconds")
    print(f"P95 latency           : {latencies[p95_index]:.2f} seconds")


if __name__ == "__main__":
    calculate_metrics()
