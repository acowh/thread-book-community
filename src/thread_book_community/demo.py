from .catalog import Book, Catalog
from .community import Community


def synthetic_catalog():
    return Catalog([
        Book("a", "Synthetic reference book", "Fiction", (1, 0)),
        Book("b", "Synthetic related book", "Fiction", (2, 1)),
        Book("c", "Synthetic textbook", "Study", (0, 1)),
        Book("d", "Synthetic story", "Fiction", (1, 2)),
        Book("e", "Synthetic unrelated book", "Study", (-1, 1)),
    ])


if __name__ == "__main__":
    print("Recommendations:", [(item.title, round(score, 3)) for item, score in synthetic_catalog().recommend("a")])
    service = Community()
    key = service.add_comment("reader-1", "thread-1", "Synthetic comment")
    print("Liked:", service.like("reader-2", "thread-1"), "comment:", service.comments[key])
