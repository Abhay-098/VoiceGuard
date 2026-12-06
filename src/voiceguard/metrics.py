def classification_metrics(results, labels):
    """Call-level binary metrics. labels maps call_id -> bool (human ground truth)."""
    tp = fp = tn = fn = 0
    for result in results:
        if result.call_id not in labels:
            continue
        predicted = bool(result.findings)
        actual = bool(labels[result.call_id])
        if predicted and actual: tp += 1
        elif predicted and not actual: fp += 1
        elif not predicted and actual: fn += 1
        else: tn += 1
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return {"tp": tp, "fp": fp, "tn": tn, "fn": fn,
            "precision": precision, "recall": recall, "f1": f1}
