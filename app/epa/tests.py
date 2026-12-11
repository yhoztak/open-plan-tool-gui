from io import BytesIO
from wsgiref.util import setup_testing_defaults

from django.test import SimpleTestCase, tag


@tag("unittest")
class WsgiEntryPointTest(SimpleTestCase):
    """Pin the WSGI callable gunicorn serves (``gunicorn epa.wsgi:application``,
    see app/compose/production/app_postgres/start)."""

    def call_application(self, path, method="GET"):
        from epa.wsgi import application

        environ = {}
        setup_testing_defaults(environ)
        environ.update(
            {
                "PATH_INFO": path,
                "REQUEST_METHOD": method,
                "wsgi.input": BytesIO(b""),
                "wsgi.errors": BytesIO(),
            }
        )
        captured = {}

        def start_response(status, headers, exc_info=None):
            captured["status"] = status
            captured["headers"] = dict(headers)

        body = b"".join(application(environ, start_response))
        return captured["status"], captured["headers"], body

    def test_root_redirects_to_language_prefix(self):
        status, headers, _ = self.call_application("/")
        self.assertEqual(status, "302 Found")
        self.assertEqual(headers["Location"], "/en/")

    def test_unknown_path_returns_404(self):
        status, _, _ = self.call_application("/en/this-page-does-not-exist/")
        self.assertEqual(status, "404 Not Found")
