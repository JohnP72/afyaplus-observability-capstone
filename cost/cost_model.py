# Example lesson prices in USD per million tokens.
MODEL_PRICING = {
    "gpt-4o": {"input": 2.50, "output": 10.00},
    "gpt-4o-mini": {"input": 0.15, "output": 0.60},
}

USD_TO_KSH = 130.0


def calculate_cost(
    model: str, prompt_tokens: int, completion_tokens: int
) -> float:
    if model not in MODEL_PRICING:
        raise ValueError(f"No pricing configured for {model}")

    pricing = MODEL_PRICING[model]
    input_cost = prompt_tokens * pricing["input"] / 1_000_000
    output_cost = completion_tokens * pricing["output"] / 1_000_000
    return round(input_cost + output_cost, 8)
