import json
import math
import os
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand
from dotenv import load_dotenv
from openai import OpenAI

from books.models import Book

BATCH_SIZE = 100
DIMENSIONS = 256


class Command(BaseCommand):
    help = '도서 임베딩을 계산해 books/embeddings.json 으로 저장합니다.'

    def handle(self, *args, **options):
        load_dotenv()
        client = OpenAI(base_url=os.getenv('GMS_URL'), api_key=os.getenv('GMS_KEY'))

        books = list(Book.objects.all())
        result = {}

        for i in range(0, len(books), BATCH_SIZE):
            chunk = books[i:i + BATCH_SIZE]
            texts = [
                f'{b.title}\n{b.subTitle}\n{b.description}'[:1000]
                for b in chunk
            ]

            res = client.embeddings.create(
                model='text-embedding-3-small',
                input=texts,
                dimensions=DIMENSIONS,
            )

            for book, item in zip(chunk, sorted(res.data, key=lambda d: d.index)):
                vec = item.embedding
                norm = math.sqrt(sum(x * x for x in vec)) or 1
                # 길이를 1로 맞춰두면, 나중에 내적만 해도 코사인 유사도가 돼요
                result[str(book.pk)] = [round(x / norm, 5) for x in vec]

            self.stdout.write(f'{min(i + BATCH_SIZE, len(books))} / {len(books)}')

        path = Path(settings.BASE_DIR) / 'books' / 'embeddings.json'
        path.write_text(json.dumps(result), encoding='utf-8')
        self.stdout.write(self.style.SUCCESS(f'저장 완료: {path}'))