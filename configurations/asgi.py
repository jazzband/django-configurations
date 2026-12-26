from functools import cache

from . import importer

importer.install()

import django  # noqa: E402
from django.core.asgi import get_asgi_application  # noqa: E402

django.setup(set_prefix=False)

_get_application = cache(get_asgi_application)


# this is just for the crazy ones
async def application(scope, receive, send):
    # Built at the first request. Building it on import would give everybody
    # else, who calls get_asgi_application(), a second one.
    return await _get_application()(scope, receive, send)
