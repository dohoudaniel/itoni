"""API reference: the OpenAPI spec and a read-only Scalar page that renders it.

Public when ITONI_API_DOCS_PUBLIC is true (production, for the submission); otherwise logged-in
staff only, and 404 for everyone else so the endpoint does not advertise itself.
"""

from django.conf import settings
from django.http import HttpResponse, JsonResponse

from instructions.api.http import api_view, json_error
from instructions.api.openapi import build_spec

# Pinned and integrity-checked: a changed file on the CDN is refused by the browser.
SCALAR_URL = "https://cdn.jsdelivr.net/npm/@scalar/api-reference@1.73.1/dist/browser/standalone.js"
SCALAR_SRI = "sha384-kYDGzV91Jnn3TbHINV3nt54riK2uMJDfN5Al8dAkz4FssELTBWbD8rgw32sTKfOi"

PAGE = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Ìtọ́ni API</title>
  <link rel="icon" type="image/svg+xml" href="/favicon.svg" />
  <style>
    body {{ margin: 0; background: #f5f6fb; color: #1b1f3b; font: 15px/1.5 system-ui, sans-serif; }}
    @media (prefers-color-scheme: dark) {{ body {{ background: #17181c; color: #e7e8ee; }} }}
    .loading {{ display: grid; place-items: center; min-height: 100vh; padding: 16px; text-align: center; }}
    .loading a {{ color: inherit; }}
    .light-mode, .dark-mode {{ --scalar-color-accent: #2b3a9f; }}
    .dark-mode {{ --scalar-color-accent: #a5b0ff; }}
  </style>
</head>
<body>
  <!-- Scalar's bundle is about 4 MB: say something while it downloads instead of a blank page. -->
  <div id="app"><p class="loading" id="docs-status" role="status">Loading the API reference&hellip;</p></div>
  <script defer src="{SCALAR_URL}" integrity="{SCALAR_SRI}" crossorigin="anonymous"
    onerror="document.getElementById('docs-status').innerHTML='The API reference could not load. The raw spec is at &lt;a href=&quot;/api/openapi.json&quot;&gt;/api/openapi.json&lt;/a&gt;.'"></script>
  <script>
    // Deferred scripts run before DOMContentLoaded, so Scalar exists here (unless it failed to load).
    document.addEventListener("DOMContentLoaded", () => {{
    if (!window.Scalar) return;
    // Read-only: no "send request" button, so nobody can spend NKENNEAi tokens from the docs.
    Scalar.createApiReference("#app", {{
      url: "/api/openapi.json",
      hideTestRequestButton: true,
      hideClientButton: true,
      // Scalar's own extras (AI chat, MCP generator, dev toolbar) are not part of Ìtọ́ni.
      agent: {{ disabled: true }},
      mcp: {{ disabled: true }},
      showDeveloperTools: "never",
      withDefaultFonts: true,
      metaData: {{ title: "Ìtọ́ni API" }},
    }});
    }});
  </script>
</body>
</html>
"""


def _allowed(request) -> bool:
    return settings.ITONI["API_DOCS_PUBLIC"] or (request.user.is_authenticated and request.user.is_staff)


@api_view("GET", staff=False)
def page(request):
    if not _allowed(request):
        return json_error("Not found.", 404)
    return HttpResponse(PAGE, content_type="text/html; charset=utf-8")


@api_view("GET", staff=False)
def spec(request):
    if not _allowed(request):
        return json_error("Not found.", 404)
    return JsonResponse(build_spec(), json_dumps_params={"ensure_ascii": False})
