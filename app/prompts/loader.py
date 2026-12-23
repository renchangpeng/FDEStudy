from pathlib import Path


def load_prompt_template() -> str:
    file_path = Path(__file__).parent / "review_analysis.txt"
    return file_path.read_text(encoding="utf-8")



def build_review_prompt(
        product_name: str,
        reviews: list[str],
        review_analysis_response_json: str,
        analysis_context: str
) -> str:
    content = load_prompt_template()
    reviews_content = "\n".join(reviews)
    prompt = content.format(
        review_analysis_response_json=review_analysis_response_json,
        product_name=product_name,
        reviews=reviews_content,
        analysis_context=analysis_context
    )
    return prompt