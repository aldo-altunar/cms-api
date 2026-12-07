import unittest

from app.posts.application.use_cases import CreatePost, DeletePost, GetPost, ListPosts, UpdatePost
from app.posts.domain.entities import Post, PostStatus
from app.shared.domain.errors import NotFoundError
from tests.fakes import InMemoryPostRepository


def make_post(title: str, status: PostStatus = PostStatus.PUBLISHED) -> Post:
    return Post(title=title, status=status, category="Cat", author="A", excerpt="E", content="C")


class PostUseCaseTests(unittest.TestCase):
    def setUp(self):
        self.repository = InMemoryPostRepository([
            make_post("uno"),
            make_post("dos", PostStatus.DRAFT),
            make_post("tres"),
        ])

    def test_list_is_newest_first(self):
        titles = [post.title for post in ListPosts(self.repository).execute(include_drafts=True)]
        self.assertEqual(titles, ["tres", "dos", "uno"])

    def test_anonymous_list_hides_drafts(self):
        self.assertEqual([post.title for post in ListPosts(self.repository).execute()], ["tres", "uno"])
        self.assertEqual(ListPosts(self.repository).execute("draft"), [])

    def test_admin_list_filters_drafts(self):
        titles = [post.title for post in ListPosts(self.repository).execute("draft", include_drafts=True)]
        self.assertEqual(titles, ["dos"])

    def test_anonymous_get_draft_is_not_found(self):
        with self.assertRaises(NotFoundError) as ctx:
            GetPost(self.repository).execute(2)
        self.assertEqual(str(ctx.exception), "Publicacion no encontrada")
        self.assertEqual(GetPost(self.repository).execute(2, include_drafts=True).title, "dos")
        self.assertEqual(GetPost(self.repository).execute(1).title, "uno")

    def test_list_filters_by_status(self):
        titles = [post.title for post in ListPosts(self.repository).execute("published")]
        self.assertEqual(titles, ["tres", "uno"])

    def test_unknown_status_returns_nothing(self):
        self.assertEqual(ListPosts(self.repository).execute("archived"), [])

    def test_get_missing_raises_not_found(self):
        with self.assertRaises(NotFoundError) as ctx:
            GetPost(self.repository).execute(99)
        self.assertEqual(str(ctx.exception), "Publicacion no encontrada")

    def test_create_assigns_id(self):
        created = CreatePost(self.repository).execute(make_post("nuevo", PostStatus.DRAFT))
        self.assertEqual(created.id, 4)
        self.assertFalse(created.is_published)

    def test_update_replaces_content_and_keeps_identity(self):
        changes = make_post("editado", PostStatus.DRAFT)
        changes.tags = ["x"]
        updated = UpdatePost(self.repository).execute(1, changes)
        self.assertEqual((updated.id, updated.title, updated.status, updated.tags), (1, "editado", PostStatus.DRAFT, ["x"]))
        self.assertIsNotNone(updated.created_at)

    def test_update_missing_raises(self):
        with self.assertRaises(NotFoundError):
            UpdatePost(self.repository).execute(99, make_post("x"))

    def test_delete(self):
        DeletePost(self.repository).execute(2)
        self.assertIsNone(self.repository.get(2))
        with self.assertRaises(NotFoundError):
            DeletePost(self.repository).execute(2)


if __name__ == "__main__":
    unittest.main()
