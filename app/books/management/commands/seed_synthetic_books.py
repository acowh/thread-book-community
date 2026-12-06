"""Seed fictional books and unit vectors without requesting any model."""
from datetime import date
import json
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from books.models import Book, Category


class Command(BaseCommand):
    help = "Create fictional books and offline embeddings in an empty demo database."

    def handle(self, *args, **options):
        path = Path(settings.BASE_DIR) / "books" / "embeddings.json"
        if path.exists() or Book.objects.exists():
            raise CommandError("Use a new local database without an existing embeddings file.")
        vectors = [(1, 0), (0.8, 0.6), (0.6, 0.8), (0, 1)]
        embeddings = {}
        with transaction.atomic():
            category = Category.objects.create(name="합성 도서")
            for index, vector in enumerate(vectors, 1):
                book = Book.objects.create(
                    category=category, title=f"합성 도서 {index}", subTitle="오프라인 예제",
                    description="실제 도서가 아닌 예제입니다.", isbn=f"synthetic-{index}",
                    cover="data:image/svg+xml,%3Csvg xmlns=%22http://www.w3.org/2000/svg%22 width=%22150%22 height=%22220%22/%3E", publisher="합성 출판사", pub_date=date(2026, 1, 1),
                    author="합성 작가", author_info="예제 데이터", author_photo="data:image/svg+xml,%3Csvg xmlns=%22http://www.w3.org/2000/svg%22 width=%22150%22 height=%22220%22/%3E",
                    customer_review_rank=0.0,
                )
                embeddings[str(book.pk)] = vector
            path.write_text(json.dumps(embeddings), encoding="utf-8")
        self.stdout.write(self.style.SUCCESS("Created 4 fictional books and local normalized vectors."))
