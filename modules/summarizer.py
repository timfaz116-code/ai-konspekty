import re
from collections import Counter
from typing import List


STOP_WORDS = {
    "и", "в", "во", "не", "что", "он", "на", "я", "с", "со", "как", "а",
    "то", "все", "она", "так", "его", "но", "да", "ты", "к", "у", "же",
    "вы", "за", "бы", "по", "только", "ее", "мне", "было", "вот", "от",
    "меня", "еще", "нет", "о", "из", "ему", "теперь", "когда", "даже",
    "вдруг", "если", "уже", "или", "ни", "быть", "был", "него", "до",
    "вас", "нибудь", "опять", "уж", "вам", "ведь", "там", "потом",
    "себя", "ничего", "ей", "может", "они", "тут", "где", "есть",
    "надо", "ней", "для", "тебя", "чем", "была", "сам", "чтоб", "без",
    "будто", "человек", "чего", "разве", "сейчас", "были", "можно",
    "при", "об", "другой", "хоть", "после", "над", "больше", "тот",
    "через", "эти", "нас", "про", "них", "какой", "перед", "них",
    "страна", "уже", "это", "этого", "этом", "этот", "этих", "этим",
    "такой", "такие", "таких", "таким", "такая", "такие", "также",
    "чтобы", "потому", "поэтому", "который", "которая", "которые",
    "которых", "которым", "всего", "всё", "весь", "всей", "всех",
    "всем", "всему", "тем", "те", "та", "то", "теми", "тех",
    "your", "you", "the", "and", "for", "are", "all", "can", "has",
    "was", "not", "but", "its", "out", "one", "say", "who", "may",
    "see", "get", "now", "than", "how", "our", "way", "new", "any",
    "too", "two", "use", "own", "day", "did", "got", "say", "says",
    "made", "make", "over", "such", "take", "come", "came", "show",
    "like", "just", "also", "back", "much", "some", "same", "well",
    "most", "even", "here", "very", "each", "need", "mean", "long",
}


def _split_sentences(text: str) -> List[str]:
    text = re.sub(r"\s+", " ", text).strip()
    raw = re.split(r"(?<=[.!?])\s+", text)
    sentences = []
    for s in raw:
        s = s.strip()
        if len(s) > 15:
            sentences.append(s)
    return sentences


def _tokenize(text: str) -> List[str]:
    words = re.findall(r"[а-яА-ЯёЁa-zA-Z]+", text.lower())
    return [w for w in words if w not in STOP_WORDS and len(w) > 2]


def _score_sentences(sentences: List[str]) -> List[float]:
    word_freq = Counter()
    for s in sentences:
        word_freq.update(_tokenize(s))

    max_freq = max(word_freq.values()) if word_freq else 1
    normalized = {w: f / max_freq for w, f in word_freq.items()}

    scores = []
    for s in sentences:
        words = _tokenize(s)
        if not words:
            scores.append(0)
        else:
            scores.append(sum(normalized.get(w, 0) for w in words) / len(words))
    return scores


def _extract_key_terms(text: str, top_n: int = 10) -> List[str]:
    words = _tokenize(text)
    freq = Counter(words)
    return [w for w, _ in freq.most_common(top_n)]


def _group_by_topic(sentences: List[str], scores: List[float], top_n: int = 6):
    ranked = sorted(
        [(s, sc) for s, sc in zip(sentences, scores) if sc > 0],
        key=lambda x: x[1],
        reverse=True,
    )
    return ranked[:top_n]


def summarize(text: str, model_name: str = None) -> dict:
    try:
        if len(text.strip()) < 50:
            return {
                "success": True,
                "error": None,
                "summary": f"## Текст\n\n{text.strip()}",
            }

        sentences = _split_sentences(text)
        if len(sentences) < 3:
            return {
                "success": True,
                "error": None,
                "summary": f"## Текст\n\n{text.strip()}",
            }

        scores = _score_sentences(sentences)
        top_sentences = _group_by_topic(sentences, scores, top_n=min(8, len(sentences)))
        terms = _extract_key_terms(text)

        summary = "## Основные мысли\n\n"
        for i, (sent, score) in enumerate(top_sentences, 1):
            summary += f"{i}. {sent}\n"

        summary += "\n## Ключевые термины\n\n"
        for term in terms[:8]:
            summary += f"- **{term.capitalize()}**\n"

        return {
            "success": True,
            "error": None,
            "summary": summary,
        }

    except Exception as e:
        return {
            "success": False,
            "error": f"Ошибка: {e}",
            "summary": None,
        }
