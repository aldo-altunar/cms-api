import json
import unittest
from dataclasses import asdict
from pathlib import Path

from app.sites.domain.entities import Site, SiteSection, StaticBundle
from app.sites.infrastructure.rendering.html_renderer import HtmlSiteRenderer

FIXTURES = Path(__file__).resolve().parent.parent / "fixtures" / "rendered"
API = "http://test.local/api"


def site_from_case(data: dict, site_id=None) -> Site:
    return Site(
        id=site_id,
        name=data["name"],
        template_key=data["blog_key"],
        style_label=data["style_label"],
        description=data["description"],
        status=data["status"],
        hero_title=data["hero_title"],
        hero_subtitle=data["hero_subtitle"],
        cta_label=data["cta_label"],
        cta_url=data["cta_url"],
        theme_mode=data["theme_mode"],
        accent_color=data["accent_color"],
        theme_settings=dict(data["theme_settings"]),
        media_url=data["media_url"],
        media_type=data["media_type"],
        sections=[SiteSection(item.get("tag"), item.get("title"), item.get("body")) for item in data["sections"]],
        custom_html=data["custom_html"],
    )


class GoldenRendererTests(unittest.TestCase):
    """The renderer must stay byte-identical to the HTML produced before the hexagonal refactor."""

    def setUp(self):
        self.renderer = HtmlSiteRenderer()
        self.cases = json.loads((FIXTURES / "cases.json").read_text(encoding="utf-8"))

    def test_all_cases_match_golden_files(self):
        self.assertEqual(len(self.cases), 12)
        for name, data in self.cases.items():
            for track, site_id, suffix in ((False, None, "preview"), (True, 42, "tracked")):
                with self.subTest(case=name, mode=suffix):
                    expected = (FIXTURES / f"{name}.{suffix}.html").read_text(encoding="utf-8")
                    rendered = self.renderer.render(site_from_case(data, site_id), API, track_activity=track)
                    self.assertEqual(rendered, expected)

    def test_bundle_matches_golden(self):
        expected = json.loads((FIXTURES / "bundle.json").read_text(encoding="utf-8"))
        site = site_from_case(self.cases["landing-defaults"], 7)
        bundle = StaticBundle(
            site_id=site.id,
            site_name=site.name,
            template_key=site.template_key,
            index_html=self.renderer.render(site, API),
        )
        self.assertEqual(asdict(bundle), expected)


if __name__ == "__main__":
    unittest.main()
