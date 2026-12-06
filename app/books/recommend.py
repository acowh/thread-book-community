import heapq
import json
from functools import lru_cache
from pathlib import Path

from django.conf import settings


@lru_cache(maxsize=1)
def _load_embeddings():
    """embeddings.json을 서버 실행 중 한 번만 읽어서 메모리에 보관"""
    path = Path(settings.BASE_DIR) / 'books' / 'embeddings.json'
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding='utf-8'))


def get_similar_book_ids(book_pk, top_n=3):
    """book_pk와 임베딩이 가장 비슷한 책의 pk를 유사도 높은 순으로 top_n개 반환"""
    embeddings = _load_embeddings()
    target = embeddings.get(str(book_pk))
    if target is None:
        return []

    scores = (
        (sum(a * b for a, b in zip(target, vec)), int(pk))
        for pk, vec in embeddings.items()
        if int(pk) != book_pk
    )
    return [pk for _, pk in heapq.nlargest(top_n, scores)]