import json
from pathlib import Path

from issue_mapping import count_issues,normalize_issue

"""
TP	True Positive	真正例，正确识别	模型识别出1次佩戴问题，人工标准也认为是佩戴问题
FP	False Positive	假正例，错误识别	模型多识别了1次声道异常
FN	False Negative	假负例，漏掉的问题	人工标准中的1次硬件故障，模型没有识别出来

Precision（精确率）  Recall（召回率） F1 Score（F1 分数）
公式
Precision = TP / (TP + FP)

Recall = TP / (TP + FN)

F1 = 2 * Precision * Recall / (Precision + Recall)
"""

PROMPT_VERSIONS = ["v1", "v2"]

DATASET_DIR = Path(__file__).parent / "datasets"

def load_json(file_path):
    with open(file_path, "r", encoding="utf-8") as f:
        return json.load(f)

model_data = load_json(DATASET_DIR / "model_output_v1.json")
truth_data = load_json(DATASET_DIR / "ground_truth.json")
reviews_data = load_json(DATASET_DIR / "bluetooth_earphone_reviews.json")



def calculate_metrics(counts):
    tp = counts["TP"]
    fp = counts["FP"]
    fn = counts["FN"]

    precision = tp / (tp + fp) if tp + fp > 0 else 0
    recall = tp / (tp + fn) if tp + fn else 0

    f1 = (
        2 * precision * recall / (precision + recall)
        if precision + recall > 0 else 0
    )

    return {
        "TP": tp,
        "FP": fp,
        "FN": fn,
        "Precision": precision,
        "Recall": recall,
        "F1": f1
    }

def evaluate_model_output(model_data, truth_data, reviews_data):
    reviews = reviews_data["reviews"]

    review_map = {
        index + 1: review
        for index, review in enumerate(reviews)
    }

    review_id_map = {
        review: review_id
        for review_id, review in review_map.items()
    }

    # 模型预测结果
    predicted_by_review = {}

    for item in model_data["main_issues"]:
        issue = count_issues([item["issue"]])
        normalized_issue = next(iter(issue))

        for evidence in item["evidence"]:
            review_id = review_id_map.get(evidence)

            if review_id is None:
                print(f"警告：找不到对应的评论：{evidence}")
                continue

            predicted_by_review.setdefault(review_id, []).append(normalized_issue)

    # 人工标准
    truth_by_review = {}

    for annotation in truth_data["annotations"]:
        review_id = annotation["review_id"]

        truth_by_review[review_id] = [
            normalize_issue(issue)
            for issue in annotation["issues"]
        ]

    #计算 TP、FP、FN
    tp = 0
    fp = 0
    fn = 0

    all_reviews_ids = set(predicted_by_review) | set(truth_by_review)

    for review_id in all_reviews_ids:
        predicted = set(predicted_by_review.get(review_id, []))
        truth = set(truth_by_review.get(review_id, []))

        tp += len(predicted & truth)
        fp += len(predicted - truth)
        fn += len(truth - predicted)

    # 计算指标
    metrics = calculate_metrics(
        {"TP": tp, "FP": fp, "FN": fn}
    )

    return {
        "metrics": metrics,
        "predicted_by_review": predicted_by_review,
        "truth_by_review": truth_by_review,
        "review_map": review_map,
    }

def evaluate_prompt_versions():
    results = {}

    for version in PROMPT_VERSIONS:
        print(f"\n开始评测 Prompt 版本：{version}")

        model_data = load_json(DATASET_DIR / f"model_output_{version}.json")

        truth_data = load_json(DATASET_DIR / f"ground_truth.json")

        reviews_data = load_json(DATASET_DIR / f"bluetooth_earphone_reviews.json")

        result = evaluate_model_output(
            model_data,
            truth_data,
            reviews_data
        )
        metrics = result["metrics"]
        results[version] = metrics
        print(f"评测结果：{metrics}")

    return results

def compare_metrics(results,old_version,new_version):
    old_metrics = results[old_version]
    new_metrics = results[new_version]

    comparison = {}

    for metric in ["Precision", "Recall", "F1"]:
        old_value = old_metrics[metric]
        new_value = new_metrics[metric]

        improvement = (new_value - old_value) * 100

        comparison[metric] = improvement

    return comparison

def find_errors(results):
    predicted_by_review = results["predicted_by_review"]
    truth_by_review = results["truth_by_review"]
    review_map = results["review_map"]

    errors = []

    all_review_ids = set(predicted_by_review) | set(truth_by_review)

    for review_id in all_review_ids:
        predicted = set(predicted_by_review.get(review_id, []))
        truth = set(truth_by_review.get(review_id, []))

        false_positive = predicted - truth
        false_negative = truth - predicted

        if false_positive or false_negative:
            errors.append({
                "review_id": review_id,
                "review": review_map[review_id],
                "predicted": list(predicted),
                "truth": list(truth),
                "false_positives": list(false_positive),
                "false_negatives": list(false_negative),
            })

    return errors

def generate_report(results, comparisons, error_results):
    report = []

    report.append("Prompt 版本评测报告")
    report.append("=" * 50)
    report.append("\n一、版本指标对比")

    for version, metrics in results.items():
        report.append(f"\n{version}")
        for metric, value in metrics.items():
            report.append(f"    {metric}: {value:.4f}" if isinstance(value, float) else f"{metric}: {value}")

    report.append("\n二、版本提升幅度")

    for metric, value in comparisons.items():
        report.append(f"    {metric}:{value:+.2f} 个百分点")

    report.append("\n三、错误案例分析")

    for version, errors in error_results.items():
        report.append(f"\n{version} 错误数量：{len(errors)}")

        for error in errors:
            report.append(f"  评论 ID：{error['review_id']}")
            report.append(f"  评论内容：{error['review']}")
            report.append(f"  模型预测：{error['predicted']}")
            report.append(f"  人工标注：{error['truth']}")
            report.append(f"  误报：{error['false_positives']}")
            report.append(f"  漏报：{error['false_negatives']}")


    return "\n".join(report)

def save_report(report):
    report_path = DATASET_DIR / "prompt_evaluation_report.md"
    with open(report_path, "w", encoding="utf-8") as f:
        f.write(report)

    print(f"评测报告已保存：{report_path}")


def main():
    #1. 评测所有Prompt 版本
    results = evaluate_prompt_versions()

    #2. 比较版本指标
    comparisons = compare_metrics(results, "v1", "v2")

    #3. 收集各版本错误案例
    error_results = {}

    for version in PROMPT_VERSIONS:
        model_data = load_json(
            DATASET_DIR / f"model_output_{version}.json"
        )
        truth_data = load_json(DATASET_DIR / "ground_truth.json")
        reviews_data = load_json(
            DATASET_DIR / "bluetooth_earphone_reviews.json"
        )

        result = evaluate_model_output(
            model_data,
            truth_data,
            reviews_data
        )

        error_results[version] = find_errors(result)

    #4. 生成报告
    report = generate_report(results, comparisons, error_results)


    save_report(report)

    print("\n" + report)


if __name__ == "__main__":
    main()
