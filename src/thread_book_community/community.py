"""An in-memory demonstration of the interaction and permission rules."""
from dataclasses import dataclass, field
from itertools import count


@dataclass
class Community:
    follows: set[tuple[str, str]] = field(default_factory=set)
    likes: set[tuple[str, str]] = field(default_factory=set)
    comments: dict[int, tuple[str, str, str]] = field(default_factory=dict)
    _ids: object = field(default_factory=lambda: count(1), init=False, repr=False)

    def follow(self, user, target):
        if not user:
            raise PermissionError("Login required.")
        if not target or user == target:
            raise ValueError("Choose another user.")
        return self._toggle(self.follows, (user, target))

    def like(self, user, thread):
        if not user:
            raise PermissionError("Login required.")
        return self._toggle(self.likes, (user, thread))

    @staticmethod
    def _toggle(relation, item):
        if item in relation:
            relation.remove(item)
            return False
        relation.add(item)
        return True

    def add_comment(self, user, thread, text):
        if not user:
            raise PermissionError("Login required.")
        if not text.strip():
            raise ValueError("Comment is empty.")
        key = next(self._ids)
        self.comments[key] = (user, thread, text.strip())
        return key

    def remove_comment(self, user, key):
        if not user or self.comments[key][0] != user:
            raise PermissionError("Only the author can delete the comment.")
        del self.comments[key]
