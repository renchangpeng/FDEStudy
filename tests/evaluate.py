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

DATASET_DIR = Path(__file__).parent / "datasets"

with open(DATASET_DIR / "model_output_v2.json", "r", encoding="utf-8") as f:
    model_data = json.load(f)

with open(DATASET_DIR / "ground_truth.json", "r", encoding="utf-8") as f:
    truth_data = json.load(f)

with open(DATASET_DIR / "bluetooth_earphone_reviews.json", "r", encoding="utf-8") as f:
    reviews_data = json.load(f)

reviews = reviews_data["reviews"]

review_map = {
    index + 1: review
    for index, review in enumerate(reviews)
}

# 建立评论内容 -> 评论ID 的映射
review_id_map = {
    review: review_id
    for review_id, review in review_map.items()
}

# 保存每条评论对应的模型预测类别
predicted_by_review = {}

for item in model_data["main_issues"]:
    issue = count_issues([item["issue"]])
    normalized_issue = next(iter(issue))

    for evidence in item["evidence"]:
        review_id = review_id_map[evidence]

        if review_id is None:
            print(f"警告：找不到对应评论：{evidence}")
            continue

        predicted_by_review.setdefault(review_id, []).append(
            normalized_issue
        )

print("模型预测评论数量：",len(predicted_by_review))
print("模型预测详情：")

for review_id, issues in sorted(predicted_by_review.items()):
    print(f"评论ID={review_id},预测问题={issues}")


# 建立每条评论对应的人工标准类别
truth_by_review = {}

for annotation in truth_data["annotations"]:
    review_id = annotation["review_id"]

    truth_by_review[review_id] = [
        normalize_issue(issue)
        for issue in annotation["issues"]
    ]

print("\n人工标准详情：")
for review_id, issues in sorted(truth_by_review.items()):
    if issues:
        print(f"评论ID={review_id}，标准问题={issues}")


# 计算逐条评论级别的 TP、FP、FN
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

precision = tp / (tp + fp) if tp + fp > 0 else 0
recall = tp / (tp + fn) if tp + fn > 0 else 0
f1 = 2 * precision * recall / (precision + recall) if precision + recall > 0 else 0

print("\n逐条评论评估结果：")
print(f"TP = {tp}")
print(f"FP = {fp}")
print(f"FN = {fn}")
print(f"Precision = {precision:.2%}")
print(f"Recall = {recall:.2%}")
print(f"F1 = {f1:.2%}")


predicted_issues = []

for item in model_data["main_issues"]:
    predicted_issues.extend(
        [item["issue"]] * item["count"]
    )

truth_issues = []

for annotation in truth_data["annotations"]:
    truth_issues.extend(annotation["issues"])

predicted_counts = count_issues(predicted_issues)
truth_counts = count_issues(truth_issues)


def calculate_metrics(predicted_counts, truth_counts):
    categories = predicted_counts.keys() | truth_counts.keys()
    tp = sum(
        min(predicted_counts[c], truth_counts[c])
        for c in categories
    )

    fp = sum(
        max(predicted_counts[key]-truth_counts[key], 0)
        for key in categories
    )

    fn = sum(
        max(truth_counts[key] - predicted_counts[key], 0)
        for key in categories
    )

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


metrics = calculate_metrics(predicted_counts, truth_counts)
print("评估指标：",metrics)


print("\n分类不一致的评论：")

for review_id in sorted(all_reviews_ids):
    predicted = set(predicted_by_review.get(review_id, []))
    truth = set(truth_by_review.get(review_id, []))

    if predicted != truth:
        print(f"\n评论ID：{review_id}")
        print(f"评论内容：{review_map[review_id]}")
        print(f"模型预测：{predicted}")
        print(f"人工标准：{truth}")
