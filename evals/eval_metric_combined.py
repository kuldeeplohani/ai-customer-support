
import math
import time
from statistics import mean, median

from rich.progress import track

from app.ai.decide import decide
from evals.golden_emails import GOLDEN_EMAILS


# Set to None to run all 18 cases.
SELECTED_CASES = None


def run_evaluation():
    selected_emails = [
        case for case in GOLDEN_EMAILS
        if SELECTED_CASES is None or case["name"] in SELECTED_CASES
    ]

    results = []
    latencies = []
    failures = 0

    total = len(selected_emails)

    if total == 0:
        print("No test cases selected.")
        return

    print("\n========== COMBINED EVALUATION ==========")
    print(f"Selected test cases: {total}")

    # Run each email through the AI pipeline only once.
    for case in track(selected_emails, description="Evaluating emails..."):

        start = time.perf_counter()

        try:
            prediction = decide(case["email"])
            print("\n[DEBUG] FINAL DECISION:")
            print(f"Expected action: {case['action']}")
            print(f"Predicted action: {prediction.action}")
            print(f"Reason: {prediction.reason}")
            print(f"Proposed action: {prediction.proposed_action}")
            latency = time.perf_counter() - start

            latencies.append(latency)

            results.append({
                "name": case["name"],
                "expected_section": case["section"],
                "predicted_section": prediction.section,
                "expected_action": case["action"],
                "predicted_action": prediction.action,
            })

        except Exception as error:
            failures += 1
            print(f"\nFAILED: {case['name']} - {error}")

    successful = len(results)

    if successful == 0:
        print("\nNo successful executions.")
        return

    # Accuracy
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

    precision = tp / (tp + fp) if tp + fp else None
    recall = tp / (tp + fn) if tp + fn else None

    f1 = (
        2 * precision * recall / (precision + recall)
        if precision is not None
        and recall is not None
        and precision + recall
        else None
    )

    # Latency
    latencies.sort()
    p95_index = math.ceil(0.95 * len(latencies)) - 1

    print("\n========== TEST CASE RESULTS ==========")

    for result in results:
        section_status = (
            "PASS" if result["expected_section"] == result["predicted_section"]
            else "FAIL"
        )

        action_status = (
            "PASS" if result["expected_action"] == result["predicted_action"]
            else "FAIL"
        )

        print(f"\n{result['name']}")
        print(
            f"Section: {result['predicted_section']} "
            f"[{section_status}]"
        )
        print(
            f"Action: {result['predicted_action']} "
            f"[{action_status}]"
        )

    print("\n========== FINAL EVALUATION REPORT ==========")

    print(f"Total test cases       : {total}")
    print(f"Successful executions  : {successful}")
    print(f"Failed executions      : {failures}")
    print(f"Execution success rate : {successful / total * 100:.2f}%")

    print("\n--- Accuracy ---")
    print(f"Section accuracy       : {section_correct / successful * 100:.2f}%")
    print(f"Action accuracy        : {action_correct / successful * 100:.2f}%")

    print("\n--- Escalation Metrics ---")
    print(f"Precision              : {precision * 100:.2f}%" if precision is not None else "Precision: N/A")
    print(f"Recall                 : {recall * 100:.2f}%" if recall is not None else "Recall: N/A")
    print(f"F1-score               : {f1 * 100:.2f}%" if f1 is not None else "F1-score: N/A")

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
    run_evaluation()
