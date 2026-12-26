import string
from collections import Counter

from nltk.tokenize import wordpunct_tokenize
from nltk.translate.bleu_score import SmoothingFunction, sentence_bleu
from rouge_score import rouge_scorer

ROUGE_SCORER = rouge_scorer.RougeScorer(
    ["rouge1", "rouge2", "rougeL"], use_stemmer=True
)
BLEU_SMOOTHER = SmoothingFunction().method1
PUNCTUATION_TABLE = str.maketrans("", "", string.punctuation)


def compute_bleu4(reference: str, hypothesis: str) -> float:
    """Compute smoothed sentence BLEU using 1- through 4-grams."""
    ref_tokens = wordpunct_tokenize(reference.lower())
    hyp_tokens = wordpunct_tokenize(hypothesis.lower())

    if not ref_tokens or not hyp_tokens:
        return 0.0

    return sentence_bleu(
        [ref_tokens],
        hyp_tokens,
        weights=(0.25, 0.25, 0.25, 0.25),
        smoothing_function=BLEU_SMOOTHER,
    )


def compute_rouge(reference: str, hypothesis: str) -> dict[str, float]:
    """Return ROUGE-1, ROUGE-2, and ROUGE-L F1 scores."""
    scores = ROUGE_SCORER.score(reference, hypothesis)
    return {name: round(score.fmeasure, 4) for name, score in scores.items()}


def _normalise(text: str) -> list[str]:
    return text.lower().translate(PUNCTUATION_TABLE).split()


def compute_token_f1(reference: str, hypothesis: str) -> float:
    """Compute F1 over shared tokens, accounting for repeated words."""
    ref_tokens = _normalise(reference)
    hyp_tokens = _normalise(hypothesis)
    shared = sum((Counter(ref_tokens) & Counter(hyp_tokens)).values())

    if shared == 0:
        return 0.0

    precision = shared / len(hyp_tokens)
    recall = shared / len(ref_tokens)
    return round(2 * precision * recall / (precision + recall), 4)


def evaluate_response(reference: str, hypothesis: str) -> dict[str, float]:
    """Return all five lexical scores on a scale from 0 to 1."""
    rouge = compute_rouge(reference, hypothesis)
    return {
        "bleu_4": round(compute_bleu4(reference, hypothesis), 4),
        "rouge_1": rouge["rouge1"],
        "rouge_2": rouge["rouge2"],
        "rouge_l": rouge["rougeL"],
        "token_f1": compute_token_f1(reference, hypothesis),
    }


if __name__ == "__main__":
    reference = (
        "The patient presents with a persistent dry cough lasting two weeks "
        "and a low-grade fever, requiring referral to respiratory testing."
    )
    examples = {
        "Accurate paraphrase": (
            "The patient has had a dry cough for two weeks with a mild fever "
            "and should be referred for respiratory testing."
        ),
        "Vague summary": "The patient has a cough and was told to see a doctor.",
    }

    for label, hypothesis in examples.items():
        print(f"\n{label}")
        for metric, score in evaluate_response(reference, hypothesis).items():
            print(f"  {metric:>9}  {score:.4f}")
