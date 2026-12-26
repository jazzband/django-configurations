import sys
from importlib import import_module
from unittest.mock import patch
from wsgiref.util import setup_testing_defaults

from asgiref.testing import ApplicationCommunicator
from django.test import SimpleTestCase


def fresh_import(name):
    sys.modules.pop(name, None)
    return import_module(name)


class WSGITests(SimpleTestCase):

    def get_status(self, application):
        environ, statuses = {}, []
        setup_testing_defaults(environ)
        response = application(environ, lambda status, headers: statuses.append(status))
        response.close()
        return statuses

    def test_get_wsgi_application(self):
        with patch('django.core.wsgi.WSGIHandler') as handler:
            wsgi = fresh_import('configurations.wsgi')
            handler.assert_not_called()
            wsgi.get_wsgi_application()
        handler.assert_called_once_with()

        self.assertEqual(self.get_status(wsgi.get_wsgi_application()), ['404 Not Found'])

    def test_application(self):
        wsgi = fresh_import('configurations.wsgi')
        with patch('django.core.wsgi.WSGIHandler',
                   wraps=import_module('django.core.wsgi').WSGIHandler) as handler:
            self.assertEqual(self.get_status(wsgi.application), ['404 Not Found'])
            self.assertEqual(self.get_status(wsgi.application), ['404 Not Found'])
        handler.assert_called_once_with()


class ASGITests(SimpleTestCase):

    async def get_status(self, application):
        communicator = ApplicationCommunicator(application, {
            'type': 'http', 'asgi': {'version': '3.0'}, 'http_version': '1.1',
            'method': 'GET', 'path': '/', 'query_string': b'', 'headers': [(b'host', b'localhost')],
        })
        await communicator.send_input({'type': 'http.request'})
        status = (await communicator.receive_output())['status']
        await communicator.receive_output()
        await communicator.wait()
        return status

    async def test_get_asgi_application(self):
        with patch('django.core.asgi.ASGIHandler') as handler:
            asgi = fresh_import('configurations.asgi')
            handler.assert_not_called()
            asgi.get_asgi_application()
        handler.assert_called_once_with()

        self.assertEqual(await self.get_status(asgi.get_asgi_application()), 404)

    async def test_application(self):
        asgi = fresh_import('configurations.asgi')
        with patch('django.core.asgi.ASGIHandler',
                   wraps=import_module('django.core.asgi').ASGIHandler) as handler:
            self.assertEqual(await self.get_status(asgi.application), 404)
            self.assertEqual(await self.get_status(asgi.application), 404)
        handler.assert_called_once_with()
