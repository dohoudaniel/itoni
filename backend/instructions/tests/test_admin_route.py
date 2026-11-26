"""Django admin is not routed in production unless DJANGO_ADMIN_PATH names a path for it."""

from django.test import SimpleTestCase, TestCase, override_settings

from config.settings import admin_path
from config.urls import build_urlpatterns


class AdminOff:
    urlpatterns = build_urlpatterns("")


class AdminAtSecretPath:
    urlpatterns = build_urlpatterns("ops-7c1e")


class AdminPathSettingTests(SimpleTestCase):
    def test_production_default_is_off(self):
        self.assertEqual(admin_path(None, debug=False), "")

    def test_development_default_is_admin(self):
        self.assertEqual(admin_path(None, debug=True), "admin")

    def test_explicit_value_wins_and_slashes_are_trimmed(self):
        self.assertEqual(admin_path("/ops-7c1e/", debug=False), "ops-7c1e")
        self.assertEqual(admin_path("", debug=True), "")  # can be switched off in development too


class AdminRoutingTests(TestCase):
    @override_settings(ROOT_URLCONF=AdminOff)
    def test_admin_off_means_no_admin_url_at_all(self):
        for url in ("/admin/", "/admin/login/", "/admin"):
            self.assertEqual(self.client.get(url).status_code, 404, url)
        self.assertEqual(self.client.get("/api/auth/csrf/").status_code, 200)  # the API is unaffected

    @override_settings(ROOT_URLCONF=AdminAtSecretPath)
    def test_admin_only_at_the_configured_path(self):
        self.assertEqual(self.client.get("/admin/").status_code, 404)
        resp = self.client.get("/ops-7c1e/")
        self.assertEqual(resp.status_code, 302)
        self.assertTrue(resp["Location"].startswith("/ops-7c1e/login/"))
