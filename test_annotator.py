"""Offline checks for the standalone annotator."""

import asyncio
import json
import os
import unittest

os.environ.setdefault("DATABASE_URL", "postgresql+asyncpg://user:password@localhost:5432/null")

from annotator.constants import DONE_CHANNEL
from annotator.null_filter import Classification
from annotator.service import (
    INSERT_CATEGORY_SQL,
    UPDATE_ANNOTATION_SQL,
    annotate_update,
)
from annotator.taxonomy import NULL_EXCLUSION_CONCEPTS, NULL_KIB_TAXONOMY
from app_models import Annotations, Categories, ContentContext, FlagsEnum


class FakeTransaction:
    async def __aenter__(self):
        return self

    async def __aexit__(self, exc_type, exc, tb):
        return False


class FakeConnection:
    def __init__(self, row):
        self.row = row
        self.executed = []

    async def fetchrow(self, _query, _update_id):
        return self.row

    async def fetchval(self, query, annotations_json, _update_id):
        self.executed.append((query, (annotations_json,)))
        return self.row["update_id"]

    async def execute(self, query, *args):
        self.executed.append((query, args))

    def transaction(self):
        return FakeTransaction()


class FakeEngine:
    def classify(self, _text):
        return Classification(
            category="politics",
            topic="politics_elections",
            topic_score=0.8,
            category_scores={"politics": 0.8},
            topic_scores={"politics_elections": 0.8},
            exclusion_scores={"violence_gore": 0.75, "hate_racism": 0.2},
        )


class TestStandaloneAnnotator(unittest.TestCase):
    def test_taxonomy_matches_categories(self):
        self.assertEqual(set(NULL_KIB_TAXONOMY), {c.value for c in Categories})
        self.assertTrue(all(len(topics) >= 4 for topics in NULL_KIB_TAXONOMY.values()))

    def test_exclusion_concepts_use_flags_enum(self):
        self.assertEqual(
            set(NULL_EXCLUSION_CONCEPTS),
            {flag.name.lower() for flag in FlagsEnum},
        )

    def test_annotation_contract(self):
        conn = FakeConnection(
            {
                "update_id": "update-1",
                "user_id": "user-1",
                "text": "Election news",
                "annotated": False,
            }
        )

        changed = asyncio.run(annotate_update(conn, "update-1", FakeEngine()))
        self.assertTrue(changed)

        annotations_json = next(
            args[0]
            for query, args in conn.executed
            if query is UPDATE_ANNOTATION_SQL
        )
        annotations = json.loads(annotations_json)
        self.assertEqual(len(annotations), 1)

        parsed = Annotations.model_validate(annotations[0])
        self.assertEqual(parsed.category.value, "politics")
        self.assertEqual(parsed.safety.name, FlagsEnum.VIOLENCE_GORE)
        self.assertEqual(parsed.safety.intensity_percent, 75)
        self.assertEqual(parsed.safety.context, ContentContext.UNCLEAR)

        self.assertIn("ON CONFLICT DO NOTHING", INSERT_CATEGORY_SQL)
        self.assertTrue(
            any(
                isinstance(args, tuple)
                and len(args) == 2
                and args[0] == DONE_CHANNEL
                for _query, args in conn.executed
            )
        )


if __name__ == "__main__":
    unittest.main()
