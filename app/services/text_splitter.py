import math

from pathlib import Path

def split_text(text: str) -> list[str]:
    chunks = text.split("\n\n")

    return [
        chunk.strip()
        for chunk in chunks
        if chunk.strip()
    ]

def load_knowledge(file_path: str) -> str:
    path = Path(file_path)
    return path.read_text(encoding="utf-8")


def split_text_by_length(text: str, chunk_size: int) -> list[str]:
    chunks = []

    for i in range(0, len(text), chunk_size):
        chunks.append(text[i : i + chunk_size])

    return chunks

def split_text_with_overlap(text: str, chunk_size: int, overlap: int) -> list[str]:
    if chunk_size <= 0:
        raise ValueError("chunk_size must be greater than 0")

    if overlap < 0:
        raise ValueError("overlap must be greater than or equal to 0")

    if overlap >= chunk_size:
        raise ValueError("overlap must be less than chunk_size")

    chunks = []

    step = chunk_size - overlap

    for i in range(0, len(text), step):
        chunk = text[i : i + chunk_size]
        chunks.append(chunk)

    return chunks

def get_chunk_stats(chunks: list[str]) -> dict:
    lengths = [len(chunk) for chunk in chunks]

    return {
        "total_chunks": len(chunks),
        "total_characters": sum(lengths),
        "average_length": sum(lengths) / len(lengths) if lengths else 0,
        "max_length": max(lengths) if lengths else 0,
        "min_length": min(lengths) if lengths else 0,
    }

def build_knowledge_chunks(file_path: str, chunk_size: int, overlap: int):
    text = load_knowledge(file_path)

    chunks = split_text_with_overlap(
        text,
        chunk_size,
        overlap
    )

    stats = get_chunk_stats(chunks)

    return chunks, stats

def build_chunks_with_metadata(
        chunks: list[str],
        source: str
) -> list[dict]:
    result = []

    for index, chunk in enumerate(chunks):
        result.append(
            {
                "chunk_id": index,
                "content": chunk,
                "source": source,
            }
        )

    return result

def cosine_similarity(
        vector_a: list[float],
        vector_b: list[float]
) -> float:
    dot_product = sum(
        a * b
        for a, b in zip(vector_a, vector_b)
    )

    norm_a = math.sqrt(sum(a ** 2 for a in vector_a))
    norm_b = math.sqrt(sum(b ** 2 for b in vector_b))

    if norm_a == 0 or norm_b == 0:
        return 0.0

    return dot_product / (norm_a * norm_b)


def mock_embedding(text: str) -> list[float]:
    keywords = [
        "耳机",
        "续航",
        "蓝牙",
        "充电",
        "无线",
        "多久",
        "支持",
    ]

    return [
        float(len(text)),
        *[
            float(text.count(keyword))
            for keyword in keywords
        ]
    ]

def search_similar_chunks(
        query: str,
        chunks: list[str],
        top_k: int = 2,
        score_threshold: float = 0.9
) -> list[dict]:
    if top_k <= 0:
        return []
    query_embedding = mock_embedding(query)

    score_result = []
    for chunk in chunks:
        chunk_embedding = mock_embedding(chunk)
        score = cosine_similarity(query_embedding, chunk_embedding)
        score_result.append({
            "content": chunk,
            "score": score,
        })

    score_result = [
        item
        for item in score_result
        if item["score"] > score_threshold
    ]


    score_result.sort(key=lambda x: x["score"], reverse=True)

    return score_result[:top_k]


def build_rag_prompt(
        query: str,
        retrieved_chunks: list[str]
) -> str:
    search_content = "\n".join(
        chunk["content"]
        for chunk in retrieved_chunks
    )

    return f"""你是一个产品知识助手。

    请根据以下知识内容回答用户问题。
    如果知识内容没有提供相关信息，请明确说明不知道，不要编造。

    知识内容：
    {search_content}

    用户问题：
    {query}"""


def evaluate_retrieval(
        retrieved: list[str],
        relevant: list[str]
) -> dict:
    retrieved_set = set(retrieved)
    relevant_set = set(relevant)

    # 计算 TP、FP、FN

    tp = len(retrieved_set & relevant_set)
    fp = len(retrieved_set - relevant_set)
    fn = len(relevant_set - retrieved_set)

    precision = tp / (tp + fp) if tp + fp else 0
    recall = tp / (tp + fn) if tp + fn else 0

    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0

    return {
        "TP": tp,
        "FP": fp,
        "FN": fn,
        "Precision": precision,
        "Recall": recall,
        "F1": f1,
    }

def evaluate_retrieval_dataset(dataset: list[dict]) -> list[dict]:
    results = []

    for item in dataset:
        metrics = evaluate_retrieval(
            item["retrieved"],
            item["relevant"]
        )

        #**会把字典中的键值展开到新字典中
        results.append({
            "query": item["query"],
            **metrics
        })

    return results

def calculate_overall_metrics(results: list[dict]) -> dict:

    total_tp = 0
    total_fp = 0
    total_fn = 0

    for item in results:
        total_tp += item["TP"]
        total_fp += item["FP"]
        total_fn += item["FN"]

    total_precision = total_tp / (total_tp + total_fp) if total_tp + total_fp else 0
    total_recall = total_tp / (total_tp + total_fn) if total_tp + total_fn else 0
    total_f1 = 2 * total_precision * total_recall / (total_precision + total_recall) if total_precision + total_recall else 0
    return {
        "TP": total_tp,
        "FP": total_fp,
        "FN": total_fn,
        "Precision": total_precision,
        "Recall": total_recall,
        "F1": total_f1,
    }

if __name__ == "__main__":
    evaluation_dataset = [
        {
            "query": "耳机续航时间有多久？",
            "retrieved": [
                "耳机单次充电可使用约5小时。",
                "充电盒电池容量为500mAh。"
            ],
            "relevant": [
                "耳机单次充电可使用约5小时。"
            ]
        },
        {
            "query": "充电盒电池容量是多少？",
            "retrieved": [
                "充电盒电池容量为500mAh。"
            ],
            "relevant": [
                "充电盒电池容量为500mAh。"
            ]
        },
        {
            "query": "这款耳机支持无线充电吗？",
            "retrieved": [
                "耳机单次充电可使用约5小时。",
                "产品提供12个月质保。"
            ],
            "relevant": []
        }
    ]

    results = evaluate_retrieval_dataset(evaluation_dataset)

    print(calculate_overall_metrics(results))
