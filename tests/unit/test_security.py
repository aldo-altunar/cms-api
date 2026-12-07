import unittest

from fastapi import HTTPException
from fastapi.security import HTTPAuthorizationCredentials
from pydantic import ValidationError

from app.activity.api.schemas import MAX_META_BYTES, ActivityCreate
from app.config import ConfigurationError, LOCAL_DEV_ORIGINS, load_settings
from app.shared.api.auth import INVALID_TOKEN, MISSING_TOKEN, require_admin, resolve_admin
from app.shared.api.rate_limit import SlidingWindowRateLimiter

TOKEN = "token-de-prueba-suficientemente-largo"


def bearer(value: str) -> HTTPAuthorizationCredentials:
    return HTTPAuthorizationCredentials(scheme="Bearer", credentials=value)


class AdminTokenTests(unittest.TestCase):
    def test_missing_token_is_anonymous(self):
        self.assertFalse(resolve_admin(None, TOKEN))

    def test_valid_token_is_admin(self):
        self.assertTrue(resolve_admin(bearer(TOKEN), TOKEN))

    def test_wrong_token_is_401(self):
        with self.assertRaises(HTTPException) as ctx:
            resolve_admin(bearer("otro"), TOKEN)
        self.assertEqual((ctx.exception.status_code, ctx.exception.detail), (401, INVALID_TOKEN))

    def test_unconfigured_server_rejects_any_token(self):
        with self.assertRaises(HTTPException) as ctx:
            resolve_admin(bearer(TOKEN), "")
        self.assertEqual(ctx.exception.status_code, 503)

    def test_require_admin_without_token_is_401(self):
        with self.assertRaises(HTTPException) as ctx:
            require_admin(False)
        self.assertEqual((ctx.exception.status_code, ctx.exception.detail), (401, MISSING_TOKEN))
        self.assertIsNone(require_admin(True))


class SettingsTests(unittest.TestCase):
    def test_development_defaults_to_local_origins(self):
        settings = load_settings({})
        self.assertEqual(settings.cors_origins, list(LOCAL_DEV_ORIGINS))
        self.assertEqual(settings.admin_token, "")

    def test_production_requires_explicit_origins(self):
        for origins in ("", "*", "https://a.example,*"):
            with self.subTest(origins=origins), self.assertRaises(ConfigurationError):
                load_settings({"APP_ENV": "production", "CORS_ORIGINS": origins, "ADMIN_TOKEN": TOKEN})

    def test_production_requires_long_token(self):
        for token in ("", "corto"):
            with self.subTest(token=token), self.assertRaises(ConfigurationError):
                load_settings({"APP_ENV": "production", "CORS_ORIGINS": "https://a.example", "ADMIN_TOKEN": token})

    def test_production_settings(self):
        settings = load_settings(
            {"APP_ENV": "Production", "CORS_ORIGINS": " https://a.example/ , https://b.example", "ADMIN_TOKEN": f" {TOKEN} "}
        )
        self.assertEqual(settings.cors_origins, ["https://a.example", "https://b.example"])
        self.assertEqual(settings.admin_token, TOKEN)


class RateLimiterTests(unittest.TestCase):
    def test_limits_per_client_and_window(self):
        now = [0.0]
        limiter = SlidingWindowRateLimiter(2, 60, clock=lambda: now[0])
        self.assertEqual([limiter.allow("a") for _ in range(3)], [True, True, False])
        self.assertTrue(limiter.allow("b"))
        now[0] = 61
        self.assertTrue(limiter.allow("a"))


class ActivitySchemaTests(unittest.TestCase):
    def test_meta_size_is_limited(self):
        ActivityCreate(meta={"referrer": "https://example.com/"})
        with self.assertRaises(ValidationError):
            ActivityCreate(meta={"x": "a" * MAX_META_BYTES})

    def test_target_length_is_limited(self):
        with self.assertRaises(ValidationError):
            ActivityCreate(target="/" * 256)


if __name__ == "__main__":
    unittest.main()
