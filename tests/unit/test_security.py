import unittest

from fastapi import HTTPException, Request
from fastapi.security import HTTPAuthorizationCredentials
from pydantic import ValidationError

from app.activity.api.schemas import MAX_META_BYTES, ActivityCreate
from app.config import ConfigurationError, LOCAL_DEV_ORIGINS, load_settings
from app.shared.api.auth import INVALID_TOKEN, MISSING_TOKEN, require_admin, resolve_admin
from app.shared.api.rate_limit import SlidingWindowRateLimiter, client_ip

TOKEN = "token-de-prueba-suficientemente-largo"
PUBLIC = "https://api.example/api"
PROD = {"APP_ENV": "production", "CORS_ORIGINS": "https://a.example", "ADMIN_TOKEN": TOKEN, "PUBLIC_API_URL": PUBLIC}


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
                load_settings({**PROD, "CORS_ORIGINS": origins})

    def test_production_requires_long_token(self):
        for token in ("", "corto"):
            with self.subTest(token=token), self.assertRaises(ConfigurationError):
                load_settings({**PROD, "ADMIN_TOKEN": token})

    def test_production_settings(self):
        settings = load_settings(
            {**PROD, "APP_ENV": "Production", "CORS_ORIGINS": " https://a.example/ , https://b.example", "ADMIN_TOKEN": f" {TOKEN} ",
             "PUBLIC_API_URL": f"{PUBLIC}/"}
        )
        self.assertEqual(settings.cors_origins, ["https://a.example", "https://b.example"])
        self.assertEqual(settings.admin_token, TOKEN)
        self.assertEqual(settings.public_api_url, PUBLIC)
        self.assertTrue(settings.is_production)

    def test_production_requires_https_public_api_url(self):
        for url in ("", "http://api.example/api"):
            with self.subTest(url=url), self.assertRaises(ConfigurationError):
                load_settings({**PROD, "PUBLIC_API_URL": url})

    def test_development_derives_public_api_url(self):
        self.assertIsNone(load_settings({}).public_api_url)
        self.assertFalse(load_settings({}).is_production)


class RateLimiterTests(unittest.TestCase):
    def test_limits_per_client_and_window(self):
        now = [0.0]
        limiter = SlidingWindowRateLimiter(2, 60, clock=lambda: now[0])
        self.assertEqual([limiter.allow("a") for _ in range(3)], [True, True, False])
        self.assertTrue(limiter.allow("b"))
        now[0] = 61
        self.assertTrue(limiter.allow("a"))


def make_request(headers, client=("10.0.0.1", 1234)) -> Request:
    raw = [(name.lower().encode(), value.encode()) for name, value in headers.items()]
    return Request({"type": "http", "method": "POST", "path": "/", "headers": raw, "client": client})


class ClientIpTests(unittest.TestCase):
    def test_without_trusted_header_uses_connection(self):
        request = make_request({"X-Forwarded-For": "1.1.1.1"})
        self.assertEqual(client_ip(request, None), "10.0.0.1")

    def test_trusted_header_uses_last_value(self):
        request = make_request({"X-Forwarded-For": "9.9.9.9, 203.0.113.7"})
        self.assertEqual(client_ip(request, "X-Forwarded-For"), "203.0.113.7")

    def test_missing_trusted_header_falls_back(self):
        self.assertEqual(client_ip(make_request({}), "X-Forwarded-For"), "10.0.0.1")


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
