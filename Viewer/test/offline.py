"""Solicitudes del HTML autónomo. Los PNG embebidos se decodifican con URL de objeto."""

import re
from urllib.parse import urlsplit

OBJECT_ID = re.compile(r"[a-f0-9]{8}(?:-[a-f0-9]{4}){3}-[a-f0-9]{12}")


def local_resource(document, url):
    if url == document:
        return True
    location = urlsplit(document)
    if location.scheme == "file":
        origin = "null"
    elif location.scheme == "http" and location.netloc == "localhost:4174":
        origin = "http://localhost:4174"
    else:
        return False
    prefix = f"blob:{origin}/"
    return url.startswith(prefix) and OBJECT_ID.fullmatch(url[len(prefix) :]) is not None
