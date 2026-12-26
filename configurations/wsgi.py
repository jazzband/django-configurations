from functools import cache

from . import importer

importer.install()

import django  # noqa: E402
from django.core.wsgi import get_wsgi_application  # noqa: E402

django.setup(set_prefix=False)

_get_application = cache(get_wsgi_application)


# this is just for the crazy ones
def application(environ, start_response):
    # Built at the first request. Building it on import would give everybody
    # else, who calls get_wsgi_application(), a second one.
    return _get_application()(environ, start_response)
