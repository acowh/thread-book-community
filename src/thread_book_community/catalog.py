"""Local cosine ranking over synthetic, precomputed book vectors."""
from dataclasses import dataclass
from math import hypot, isfinite


@dataclass(frozen=True)
class Book:
    id: str
    title: str
    category: str
    vector: tuple[float, ...]


def normalize(vector):
    if not vector or not all(isfinite(x) for x in vector):
        raise ValueError("Embedding must contain finite numeric values.")
    size = hypot(*vector)
    if size == 0:
        raise ValueError("Embedding cannot be a zero vector.")
    return tuple(value / size for value in vector)


class Catalog:
    def __init__(self, books):
        self.books = {book.id: book for book in books}
        self.vectors = {book.id: normalize(book.vector) for book in self.books.values()}
        if len({len(vector) for vector in self.vectors.values()}) > 1:
            raise ValueError("Book vectors must have the same dimensions.")

    def recommend(self, book_id: str, limit: int = 3):
        """Rank locally without calling an embedding service on a request."""
        if limit < 0:
            raise ValueError("Limit must be non-negative.")
        query = self.vectors[book_id]
        scores = [(self.books[key], sum(x * y for x, y in zip(query, vector)))
                  for key, vector in self.vectors.items() if key != book_id]
        return sorted(scores, key=lambda item: -item[1])[:limit]

    def by_category(self, category):
        return [book for book in self.books.values() if book.category == category]
