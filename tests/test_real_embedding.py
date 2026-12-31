import numpy as np
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

model = SentenceTransformer(
    "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
)

documents = [
    "耳机续航时间只有三个小时",
    "耳机蓝牙连接经常断开",
    "耳机充电盒容量不足",
    "耳机佩戴时间长了耳朵疼",
    "耳机充满电后使用时间很短"
]

query = "耳机电量不够用"

query_embedding = model.encode(
    query,
    normalize_embeddings=True,
)

document_embeddings = model.encode(
    documents,
    normalize_embeddings=True,
)

def cosine_similarity(a, b):
    # 两个向量对应元素相乘后求和
    dot_product = np.dot(a, b)

    # 分别计算向量模长
    norm_a = np.linalg.norm(a)
    norm_b = np.linalg.norm(b)

    # 计算余弦相似度
    return dot_product / (norm_a * norm_b)

def semantic_search(query, documents, top_k=3,threshold=0.7):
    query_embedding = model.encode(
        query,
        normalize_embeddings=True,
    )

    document_embeddings = model.encode(
        documents,
        normalize_embeddings=True,
    )

    similarities = np.dot(
        document_embeddings,
        query_embedding
    )

    scores = np.array(similarities)

    indices = np.argsort(scores)[::-1]

    indices = [
        index for index in indices
        if scores[index] >= threshold
    ][:top_k]

    result = []
    for index in indices:
        result.append({
            "content": documents[index],
            "score": float(similarities[index]),
        })

    return result


print(semantic_search(
    "耳机电量不够用",
    documents,
    top_k=3,
    threshold=0.85
))

print(semantic_search(
    "手机屏幕碎了",
    documents,
    top_k=3,
    threshold=0.85
))

# similarities = cosine_similarity(query_embedding[0], document_embeddings)
#
# print(similarities.shape)
