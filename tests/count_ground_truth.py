import json
from collections import Counter


with open("./tests/datasets/ground_truth.json", "r", encoding="utf-8") as f:
    data = json.load(f)

counter = Counter()

for annotation in data["annotations"]:
    counter.update(annotation["issues"])

print("问题类别统计：")
for issue, count in counter.items():
    print(f"{issue}: {count}")

print(f"无问题评论数量: {sum(1 for a in data['annotations'] if not a['issues'])}")