import unittest

from app.landing.application.use_cases import GetLandingConfig, SaveLandingConfig
from app.landing.domain.defaults import DEFAULT_LANDING_CONFIG
from tests.fakes import InMemoryLandingRepository


class LandingTests(unittest.TestCase):
    def test_defaults_when_nothing_stored(self):
        config = GetLandingConfig(InMemoryLandingRepository()).execute()
        self.assertTrue(config.is_default)
        self.assertEqual(config.values, DEFAULT_LANDING_CONFIG)
        config.values["heroTitle"] = "mutado"
        self.assertNotEqual(DEFAULT_LANDING_CONFIG["heroTitle"], "mutado")

    def test_save_then_get(self):
        repository = InMemoryLandingRepository()
        saved = SaveLandingConfig(repository).execute({"heroTitle": "Hola"})
        self.assertEqual(saved.values, {"heroTitle": "Hola"})
        config = GetLandingConfig(repository).execute()
        self.assertFalse(config.is_default)
        self.assertEqual(config.values, {"heroTitle": "Hola"})


if __name__ == "__main__":
    unittest.main()
