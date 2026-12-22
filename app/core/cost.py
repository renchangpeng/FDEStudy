

def calculate_cost(
    prompt_tokens: int,
    completion_tokens: int,
    input_price: float,
    output_price: float
) -> float:
    return (prompt_tokens/1000000)*input_price + (completion_tokens/1000000)*output_price

