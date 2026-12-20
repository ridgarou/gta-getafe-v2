"""Regresión de la apertura directa de la entrega técnica en Chromium."""

import unittest

from Viewer.test.offline import local_resource


class OfflineResourceTests(unittest.TestCase):
    def test_document_and_its_own_object_urls(self):
        token = "914a2595-d075-4614-b12b-e031c246caa4"
        file = "file:///C:/Visita/Getafe-Centro.html"
        loop = "http://localhost:4174/Getafe-Centro.html"
        for document, origin in [(file, "null"), (loop, "http://localhost:4174")]:
            with self.subTest(document=document):
                self.assertTrue(local_resource(document, document))
                self.assertTrue(local_resource(document, f"blob:{origin}/{token}"))
                for url in (
                    "file:///C:/Visita/otro.html",
                    "file:///etc/hosts",
                    "http://localhost:4174/scene.glb",
                    "https://example.test/a.png",
                    "ws://localhost:4174",
                    "data:text/html,unknown",
                    f"blob:{origin}/{token}?x",
                    f"blob:{origin}/other",
                    f"blob:https://example.test/{token}",
                    f"blob:http://localhost:41740/{token}",
                    document + "?other",
                ):
                    self.assertFalse(local_resource(document, url), url)
        self.assertFalse(local_resource(file, f"blob:http://localhost:4174/{token}"))
        self.assertFalse(local_resource(loop, f"blob:null/{token}"))
