from __future__ import annotations

import json
import re
from pathlib import Path

from backend.ml.types import Claim, EvidenceItem


TOKEN_RE = re.compile(r"[a-z0-9]+")


def tokenize(text: str) -> set[str]:
    stopwords = {"the", "and", "for", "with", "from", "that", "this", "will", "our", "its", "are"}
    return {token for token in TOKEN_RE.findall(text.lower()) if token not in stopwords}


class NewsRetriever:
    def __init__(self, jsonl_path: str | Path) -> None:
        self.jsonl_path = Path(jsonl_path)
        self.articles = self._load_articles()

    def _load_articles(self) -> list[dict[str, str]]:
        articles: list[dict[str, str]] = []
        if not self.jsonl_path.exists():
            return articles
        with self.jsonl_path.open(encoding="utf-8") as handle:
            for line in handle:
                if line.strip():
                    articles.append(json.loads(line))
        return articles

    def retrieve(self, claim: Claim, top_k: int = 2) -> list[EvidenceItem]:
        query_tokens = tokenize(f"{claim.company} {claim.text}")
        ranked: list[tuple[float, dict[str, str]]] = []
        for article in self.articles:
            if claim.company.lower() not in article.get("company", "").lower():
                continue
            article_text = f"{article.get('title', '')} {article.get('excerpt', '')}"
            article_tokens = tokenize(article_text)
            if not article_tokens:
                continue
            score = len(query_tokens & article_tokens) / len(query_tokens | article_tokens)
            ranked.append((score, article))
        ranked.sort(key=lambda item: item[0], reverse=True)
        return [
            EvidenceItem(
                source_type="news",
                source_name=article["title"],
                excerpt=article["excerpt"],
                url=article.get("url"),
                metadata={"published_at": article.get("published_at"), "retrieval_score": score},
            )
            for score, article in ranked[:top_k]
            if score > 0
        ]

