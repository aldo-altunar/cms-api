import unittest

from app.activity.application.use_cases import GetMetrics, RecordActivity
from app.activity.domain.entities import ActivityEvent
from app.activity.infrastructure.repository_content_stats import RepositoryContentStats
from app.posts.domain.entities import Post, PostStatus
from app.sites.domain.entities import Site
from tests.fakes import InMemoryActivityRepository, InMemoryPostRepository, InMemorySiteRepository


class ActivityTests(unittest.TestCase):
    def setUp(self):
        self.repository = InMemoryActivityRepository()
        posts = InMemoryPostRepository([
            Post(title=str(i), status=status, category="c", author="a", excerpt="e", content="c")
            for i, status in enumerate([PostStatus.PUBLISHED, PostStatus.PUBLISHED, PostStatus.DRAFT])
        ])
        sites = InMemorySiteRepository([Site(name="s", template_key="product-landing")])
        self.metrics = GetMetrics(self.repository, RepositoryContentStats(posts, sites))

    def test_record_returns_stored_event(self):
        event = RecordActivity(self.repository).execute(ActivityEvent(site_id=1, target="/blog"))
        self.assertEqual((event.id, event.event_name, event.target), (1, "navigation_view", "/blog"))

    def test_record_port_adapter(self):
        RecordActivity(self.repository).record(3, "generate_static_site", "index.html")
        self.assertEqual(self.repository.items[0].site_id, 3)

    def test_metrics_report(self):
        record = RecordActivity(self.repository)
        for target in ["/blog", "/blog", "  ", "/"]:
            record.execute(ActivityEvent(target=target))
        record.execute(ActivityEvent(event_name="open_post", target="/blog/1"))
        record.execute(ActivityEvent(event_name="generate_static_site", target="index.html"))

        report = self.metrics.execute()
        self.assertEqual((report.total_posts, report.published_posts, report.draft_posts, report.total_sites), (3, 2, 1, 1))
        self.assertEqual((report.total_activities, report.navigation_views), (6, 5))
        self.assertEqual(report.top_pages, [("/", 2), ("/blog", 2), ("/blog/1", 1)])
        self.assertEqual(report.event_counts[0], ("navigation_view", 4))
        self.assertEqual([event.id for event in report.recent_activity], [6, 5, 4, 3, 2, 1])


if __name__ == "__main__":
    unittest.main()
