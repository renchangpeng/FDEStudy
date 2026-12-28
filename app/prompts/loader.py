from pathlib import Path

PROMPT_DIR = Path(__file__).parent

def load_prompt_template(version: str = "current") -> str:
    prompt_versions = {
        "current": PROMPT_DIR / "review_analysis.txt",
        "v1": PROMPT_DIR / "versions" / "review_analysis_v1.txt",
        "v2": PROMPT_DIR / "versions" / "review_analysis_v2.txt"
    }

    file_path = prompt_versions.get(version)

    if file_path is None:
        raise FileNotFoundError(f'Prompt 版本不存在：{version}')

    if not file_path.exists():
        raise FileNotFoundError(f'Prompt 版本不存在：{version}')

    return file_path.read_text(encoding="utf-8")



def build_review_prompt(
        product_name: str,
        reviews: list[str],
        review_analysis_response_json: str,
        analysis_context: str,
        prompt_version: str = "current",
) -> str:
    content = load_prompt_template(prompt_version)
    reviews_content = "\n".join(reviews)
    prompt = content.format(
        review_analysis_response_json=review_analysis_response_json,
        product_name=product_name,
        reviews=reviews_content,
        analysis_context=analysis_context
    )
    return prompt