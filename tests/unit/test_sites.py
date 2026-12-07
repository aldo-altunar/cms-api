import unittest

from app.shared.domain.errors import DomainValidationError, NotFoundError
from app.sites.application.use_cases import (
    BuildStaticBundle,
    CreateSite,
    DeleteSite,
    GenerateSiteHtml,
    ListSites,
    ListTemplates,
    PreviewSite,
    RenderSiteIndex,
    UpdateSite,
)
from app.sites.domain.entities import Site
from app.sites.domain.template_catalog import TEMPLATE_CATALOG, UnknownTemplateError, get_template
from tests.fakes import InMemorySiteRepository, RecordingActivity, RecordingRenderer

API = "http://test.local/api"


def make_site(name: str, template_key: str = "product-landing", status: str = "active") -> Site:
    return Site(name=name, template_key=template_key, status=status)


class TemplateCatalogTests(unittest.TestCase):
    def test_catalog_keys(self):
        keys = [item["key"] for item in ListTemplates().execute()]
        self.assertEqual(keys, ["product-landing", "editorial-microsite", "portfolio-projects"])

    def test_list_returns_copy(self):
        ListTemplates().execute()[0]["name"] = "changed"
        self.assertEqual(TEMPLATE_CATALOG[0]["name"], "Landing de producto")

    def test_legacy_keys_map_to_default(self):
        self.assertEqual(get_template("static-site")["key"], "product-landing")
        self.assertEqual(get_template("")["key"], "product-landing")

    def test_unknown_key_is_validation_error(self):
        with self.assertRaises(DomainValidationError) as ctx:
            get_template("nope")
        self.assertEqual(str(ctx.exception), "Plantilla estática desconocida: nope")


class SiteUseCaseTests(unittest.TestCase):
    def setUp(self):
        self.repository = InMemorySiteRepository([make_site("a"), make_site("b", status="draft")])
        self.renderer = RecordingRenderer()
        self.activity = RecordingActivity()

    def test_list_filters_unless_all(self):
        use_case = ListSites(self.repository)
        self.assertEqual([site.name for site in use_case.execute()], ["a", "b"])
        self.assertEqual([site.name for site in use_case.execute("all")], ["a", "b"])
        self.assertEqual([site.name for site in use_case.execute("draft")], ["b"])

    def test_preview_does_not_track_or_persist(self):
        html_doc = PreviewSite(self.renderer).execute(make_site("p"), API)
        self.assertIn("False", html_doc)
        self.assertEqual(self.renderer.calls, [(None, API, False)])
        self.assertEqual(self.repository.count(), 2)

    def test_preview_rejects_unknown_template(self):
        with self.assertRaises(UnknownTemplateError):
            PreviewSite(self.renderer).execute(make_site("p", "nope"), API)

    def test_create_renders_before_persisting(self):
        created = CreateSite(self.repository, self.renderer).execute(make_site("c"), API)
        self.assertEqual(created.id, 3)
        self.assertEqual(created.generated_html, "<html>c|None|True</html>")

    def test_update_checks_existence_before_template(self):
        with self.assertRaises(NotFoundError):
            UpdateSite(self.repository, self.renderer).execute(99, make_site("x", "nope"), API)
        with self.assertRaises(UnknownTemplateError):
            UpdateSite(self.repository, self.renderer).execute(1, make_site("x", "nope"), API)

    def test_update_replaces_fields_and_rerenders(self):
        updated = UpdateSite(self.repository, self.renderer).execute(1, make_site("nuevo", "portfolio-projects"), API)
        self.assertEqual((updated.id, updated.name, updated.template_key), (1, "nuevo", "portfolio-projects"))
        self.assertEqual(updated.generated_html, "<html>nuevo|1|True</html>")

    def test_delete(self):
        DeleteSite(self.repository).execute(1)
        with self.assertRaises(NotFoundError) as ctx:
            DeleteSite(self.repository).execute(1)
        self.assertEqual(str(ctx.exception), "Plantilla/sitio no encontrado")

    def test_generate_records_activity(self):
        site = GenerateSiteHtml(self.repository, self.renderer, self.activity).execute(1, API)
        self.assertEqual(site.generated_html, "<html>a|1|True</html>")
        self.assertEqual(self.activity.events, [(1, "generate_static_site", "index.html")])

    def test_bundle_persists_html_and_records_activity(self):
        bundle = BuildStaticBundle(self.repository, self.renderer, self.activity).execute(2, API)
        self.assertEqual((bundle.site_id, bundle.site_name, bundle.pages_count, bundle.post_pages), (2, "b", 1, []))
        self.assertEqual(self.repository.get(2).generated_html, bundle.index_html)
        self.assertEqual(self.activity.events, [(2, "build_static_bundle", "site#2")])

    def test_index_records_navigation(self):
        RenderSiteIndex(self.repository, self.renderer, self.activity).execute(1, API)
        self.assertEqual(self.activity.events, [(1, "navigation_view", "/sites/1/index.html")])
        with self.assertRaises(NotFoundError):
            RenderSiteIndex(self.repository, self.renderer, self.activity).execute(99, API)

    def test_public_index_hides_archived_sites(self):
        archived = self.repository.add(make_site("archivado", status="archived"))
        use_case = RenderSiteIndex(self.repository, self.renderer, self.activity)
        with self.assertRaises(NotFoundError):
            use_case.execute(archived.id, API, public_only=True)
        self.assertEqual(self.activity.events, [])
        use_case.execute(1, API, public_only=True)
        use_case.execute(archived.id, API)


if __name__ == "__main__":
    unittest.main()
