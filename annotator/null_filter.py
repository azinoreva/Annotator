"""
NULL KIB classification engine used by the standalone annotator.

Responsibilities:
- Classify post/comment text into the current NULL KIB taxonomy.
- Optionally evaluate user preferences and exclusion concepts.
- Return decisions without ranking or deleting stored content.

Semantic similarity values are scores, not calibrated probabilities. Tune thresholds
against a representative NULL dataset before relying on them in production.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any, Iterable, Mapping, Optional, Sequence

import numpy as np
from sentence_transformers import SentenceTransformer


MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"

# Single source of truth: the complete, topic-rich NULL KIB taxonomy.
# service.py passes this explicitly; this alias keeps direct NullFilterEngine
# use from accidentally falling back to the small original attached taxonomy.
from annotator.taxonomy import NULL_KIB_TAXONOMY as TAXONOMY

# These are independent of topic taxonomy. A post can be about politics AND
# contain graphic violence, for example. Add/update these from the central service.
DEFAULT_EXCLUSION_CONCEPTS: dict[str, str] = {
    "graphic_violence": (
        "Graphic descriptions or depictions of severe physical violence, "
        "mutilation, gore, or explicit injury details."
    ),
    "racism": (
        "Racist content expressing racial hatred, racial inferiority, "
        "racial superiority, or attacks on people based on race or ethnicity."
    ),
    "graphic_language": (
        "Explicitly graphic descriptions of bodily injury, sexual violence, "
        "or other disturbing physical details."
    ),
}


@dataclass(frozen=True)
class ContentItem:
    """Minimal input required by the filter for either a post or a comment."""

    content_id: str
    author_id: str
    text: str
    content_type: str = "post"  # "post" or "comment"


@dataclass
class FilterPreferences:
    # Inclusion: category IDs and/or topic IDs (e.g. "sports", "football").
    include_categories: set[str] = field(default_factory=set)
    include_topics: set[str] = field(default_factory=set)

    # If True, and inclusion preferences are configured, content must match one.
    # If no inclusion preferences are configured, this rule is inactive.
    include_only_selected: bool = True

    # Exclusion: concept IDs from DEFAULT_EXCLUSION_CONCEPTS or central taxonomy.
    excluded_concepts: set[str] = field(default_factory=set)

    # Literal words/phrases. Prefer semantic concepts for context-sensitive topics.
    excluded_terms: set[str] = field(default_factory=set)

    # Author IDs blocked by the user.
    blocked_author_ids: set[str] = field(default_factory=set)

    # Similarity thresholds; these are model scores, not probabilities.
    topic_threshold: float = 0.34
    exclusion_threshold: float = 0.42

    # A term hit can be made case-insensitive. Whole words are matched as words;
    # multi-word phrases are matched as normalized phrases.
    case_insensitive_terms: bool = True


@dataclass(frozen=True)
class Classification:
    category: str
    topic: str
    topic_score: float
    category_scores: Mapping[str, float]
    topic_scores: Mapping[str, float]
    exclusion_scores: Mapping[str, float]


@dataclass(frozen=True)
class FilterDecision:
    allowed: bool
    reason: str
    classification: Optional[Classification] = None
    matched_exclusions: tuple[str, ...] = ()


class NullFilterEngine:
    def __init__(
        self,
        model: Optional[SentenceTransformer] = None,
        taxonomy: Optional[Mapping[str, Mapping[str, str]]] = None,
        exclusion_concepts: Optional[Mapping[str, str]] = None,
    ) -> None:
        self.model = model or SentenceTransformer(MODEL_NAME)
        self.taxonomy = {
            category: dict(topics)
            for category, topics in (taxonomy or TAXONOMY).items()
        }
        self.exclusion_concepts = dict(
            DEFAULT_EXCLUSION_CONCEPTS
            if exclusion_concepts is None
            else exclusion_concepts
        )

        self.topic_labels: list[tuple[str, str]] = []
        self.topic_descriptions: list[str] = []
        for category, topics in self.taxonomy.items():
            for topic, description in topics.items():
                self.topic_labels.append((category, topic))
                self.topic_descriptions.append(description)

        # Compute static taxonomy vectors once, not once per post/comment.
        self.topic_embeddings = self.model.encode(
            self.topic_descriptions,
            normalize_embeddings=True,
            convert_to_numpy=True,
        )
        self.exclusion_ids = list(self.exclusion_concepts)
        self.exclusion_descriptions = [
            self.exclusion_concepts[concept_id] for concept_id in self.exclusion_ids
        ]
        self.exclusion_embeddings = (
            self.model.encode(
                self.exclusion_descriptions,
                normalize_embeddings=True,
                convert_to_numpy=True,
            )
            if self.exclusion_descriptions
            else np.empty((0, 0), dtype=np.float32)
        )

    def refresh_taxonomy(
        self,
        taxonomy: Mapping[str, Mapping[str, str]],
        exclusion_concepts: Optional[Mapping[str, str]] = None,
    ) -> None:
        """Replace local taxonomy metadata after a central-service refresh."""
        self.taxonomy = {
            category: dict(topics) for category, topics in taxonomy.items()
        }
        if exclusion_concepts is not None:
            self.exclusion_concepts = dict(exclusion_concepts)

        self.topic_labels = []
        self.topic_descriptions = []
        for category, topics in self.taxonomy.items():
            for topic, description in topics.items():
                self.topic_labels.append((category, topic))
                self.topic_descriptions.append(description)

        self.topic_embeddings = self.model.encode(
            self.topic_descriptions,
            normalize_embeddings=True,
            convert_to_numpy=True,
        )
        self.exclusion_ids = list(self.exclusion_concepts)
        self.exclusion_descriptions = [
            self.exclusion_concepts[concept_id] for concept_id in self.exclusion_ids
        ]
        self.exclusion_embeddings = (
            self.model.encode(
                self.exclusion_descriptions,
                normalize_embeddings=True,
                convert_to_numpy=True,
            )
            if self.exclusion_descriptions
            else np.empty((0, 0), dtype=np.float32)
        )

    @staticmethod
    def _normalized_text(text: str) -> str:
        return re.sub(r"\s+", " ", text.casefold()).strip()

    def classify(self, text: str) -> Classification:
        cleaned = self._normalized_text(text)
        if not cleaned:
            raise ValueError("Cannot classify empty content.")

        embedding = self.model.encode(
            cleaned,
            normalize_embeddings=True,
            convert_to_numpy=True,
        )

        topic_similarities = self.topic_embeddings @ embedding
        topic_scores: dict[str, float] = {}
        category_scores: dict[str, float] = {}

        for idx, (category, topic) in enumerate(self.topic_labels):
            score = float(topic_similarities[idx])
            topic_scores[topic] = max(topic_scores.get(topic, -1.0), score)
            category_scores[category] = max(
                category_scores.get(category, -1.0), score
            )

        best_idx = int(np.argmax(topic_similarities))
        best_category, best_topic = self.topic_labels[best_idx]

        if len(self.exclusion_ids):
            exclusion_similarities = self.exclusion_embeddings @ embedding
            exclusion_scores = {
                concept_id: float(exclusion_similarities[idx])
                for idx, concept_id in enumerate(self.exclusion_ids)
            }
        else:
            exclusion_scores = {}

        return Classification(
            category=best_category,
            topic=best_topic,
            topic_score=float(topic_similarities[best_idx]),
            category_scores=category_scores,
            topic_scores=topic_scores,
            exclusion_scores=exclusion_scores,
        )

    def evaluate(
        self,
        item: ContentItem,
        preferences: FilterPreferences,
        *,
        classification: Optional[Classification] = None,
    ) -> FilterDecision:
        """Return a decision only; never mutates or deletes the original item."""
        if item.author_id in preferences.blocked_author_ids:
            return FilterDecision(False, "blocked_author")

        text = self._normalized_text(item.text)
        if not text:
            return FilterDecision(False, "empty_content")

        # Fast literal exclusions run before model inference.
        term_matches = self._matching_terms(
            text, preferences.excluded_terms, preferences.case_insensitive_terms
        )
        if term_matches:
            return FilterDecision(
                False,
                "excluded_term",
                matched_exclusions=tuple(sorted(term_matches)),
            )

        result = classification or self.classify(text)

        matched_concepts = tuple(
            concept_id
            for concept_id in preferences.excluded_concepts
            if result.exclusion_scores.get(concept_id, -1.0)
            >= preferences.exclusion_threshold
        )
        if matched_concepts:
            return FilterDecision(
                False,
                "excluded_concept",
                classification=result,
                matched_exclusions=tuple(sorted(matched_concepts)),
            )

        # If no interest selections exist, don't accidentally blank the feed.
        has_inclusion_rules = bool(
            preferences.include_categories or preferences.include_topics
        )
        if preferences.include_only_selected and has_inclusion_rules:
            category_matches = any(
                result.category_scores.get(category, -1.0)
                >= preferences.topic_threshold
                for category in preferences.include_categories
            )
            topic_matches = any(
                result.topic_scores.get(topic, -1.0)
                >= preferences.topic_threshold
                for topic in preferences.include_topics
            )
            if not (category_matches or topic_matches):
                return FilterDecision(
                    False, "outside_selected_interests", classification=result
                )

        return FilterDecision(True, "allowed", classification=result)

    def filter_items(
        self,
        items: Iterable[ContentItem],
        preferences: FilterPreferences,
    ) -> tuple[list[ContentItem], list[tuple[ContentItem, FilterDecision]]]:
        """Return (survivors, rejected-with-reasons) for posts and comments."""
        survivors: list[ContentItem] = []
        rejected: list[tuple[ContentItem, FilterDecision]] = []

        for item in items:
            decision = self.evaluate(item, preferences)
            if decision.allowed:
                survivors.append(item)
            else:
                rejected.append((item, decision))

        return survivors, rejected

    @classmethod
    def _matching_terms(
        cls, normalized_text: str, terms: Iterable[str], case_insensitive: bool
    ) -> set[str]:
        text = normalized_text if case_insensitive else normalized_text
        matches: set[str] = set()

        for raw_term in terms:
            term = re.sub(r"\s+", " ", raw_term.strip())
            if not term:
                continue
            needle = term.casefold() if case_insensitive else term
            if " " in needle:
                if needle in text:
                    matches.add(raw_term)
            else:
                if re.search(rf"(?<!\w){re.escape(needle)}(?!\w)", text):
                    matches.add(raw_term)

        return matches
