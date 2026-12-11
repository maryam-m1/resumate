from statistics import mean


def precision_recall_f1(pairs):
    true_positive = false_positive = false_negative = 0
    for expected, found in pairs:
        expected, found = set(expected), set(found)
        true_positive += len(expected & found)
        false_positive += len(found - expected)
        false_negative += len(expected - found)
    precision = true_positive / (true_positive + false_positive) if true_positive + false_positive else 0.0
    recall = true_positive / (true_positive + false_negative) if true_positive + false_negative else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return {"precision": round(precision, 3), "recall": round(recall, 3), "f1": round(f1, 3)}


def mean_absolute_error(first, second):
    return round(mean(abs(a - b) for a, b in zip(first, second)), 2)


def spearman(first, second):
    from scipy.stats import spearmanr

    if len(set(first)) < 2 or len(set(second)) < 2:
        return None
    return round(float(spearmanr(first, second).statistic), 3)
