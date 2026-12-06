import unittest
from thread_book_community.catalog import Book, Catalog, normalize
from thread_book_community.community import Community
from thread_book_community.demo import synthetic_catalog


class ThReadTests(unittest.TestCase):
    def test_top_three_exclude_current_and_use_cosine(self):
        results = synthetic_catalog().recommend("a")
        self.assertEqual([book.id for book, _ in results], ["b", "d", "c"])
        self.assertAlmostEqual(results[0][1], 2 / (5 ** 0.5))

    def test_category_and_invalid_embeddings(self):
        self.assertEqual([book.id for book in synthetic_catalog().by_category("Study")], ["c", "e"])
        with self.assertRaises(ValueError):
            normalize((0, 0))
        with self.assertRaises(ValueError):
            Catalog([Book("1", "A", "X", (1,)), Book("2", "B", "X", (1, 0))])

    def test_follow_like_and_permissions(self):
        service = Community()
        self.assertTrue(service.follow("one", "two"))
        self.assertFalse(service.follow("one", "two"))
        self.assertTrue(service.like("one", "thread"))
        self.assertFalse(service.like("one", "thread"))
        with self.assertRaises(ValueError):
            service.follow("one", "one")
        with self.assertRaises(PermissionError):
            service.like("", "thread")

    def test_only_author_can_remove_comments(self):
        service = Community()
        key = service.add_comment("author", "thread", "sample")
        with self.assertRaises(PermissionError):
            service.remove_comment("other", key)
        service.remove_comment("author", key)
        self.assertNotIn(key, service.comments)
