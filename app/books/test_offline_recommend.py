import tempfile
from pathlib import Path
import json
from django.core.management import call_command
from django.test import TestCase, override_settings
from .models import Book
from .recommend import _load_embeddings, get_similar_book_ids


class SyntheticRankingTests(TestCase):
    def test_precomputed_vectors_rank_and_exclude_target(self):
        with tempfile.TemporaryDirectory() as folder, override_settings(BASE_DIR=Path(folder)):
            path = Path(folder) / "books" / "embeddings.json"
            path.parent.mkdir()
            path.write_text(json.dumps({"1": [1, 0], "2": [0.8, 0.6], "3": [0, 1], "4": [-1, 0]}))
            _load_embeddings.cache_clear()
            try:
                self.assertEqual(get_similar_book_ids(1), [2, 3, 4])
                self.assertEqual(get_similar_book_ids(999), [])
            finally:
                _load_embeddings.cache_clear()

    def test_seeded_books_render_in_the_catalog(self):
        with tempfile.TemporaryDirectory() as folder, override_settings(BASE_DIR=Path(folder)):
            (Path(folder) / "books").mkdir()
            call_command("seed_synthetic_books", verbosity=0)
            self.assertEqual(Book.objects.count(), 4)
            response = self.client.get("/books/")
            self.assertContains(response, "합성 도서 1")
            self.assertTrue((Path(folder) / "books" / "embeddings.json").is_file())
