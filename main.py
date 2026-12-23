from pathlib import Path
from wsgiref.simple_server import make_server
import sys

from parser import parsefle


HTML_DIR = Path(__file__).resolve().parent / "html"
STATIC_TYPES = {
    ".css": "text/css; charset=utf-8",
    ".svg": "image/svg+xml",
    ".js": "text/javascript; charset=utf-8",
}
HTML_TYPE = "text/html; charset=utf-8"


def getpage(filename, path=None):
    return parsefle(HTML_DIR / filename)


def page(filename, title, active):
    return (
        getpage(filename)
        .replace("{titlesign}", title)
        .replace("{homeactive}", "active" if active == "home" else "")
        .replace("{courseactive}", "active" if active == "course" else "")
    )


def homepage():
    return page("index.xml", "Home", "home")


def course():
    return page("course.xml", "Python", "course")


def static_file(path):
    # Support root-level assets and keep the original /xml/ CSS URL working.
    filename = path.removeprefix("/xml/") if path.startswith("/xml/") else path[1:]
    if not filename or "/" in filename or "\\" in filename or filename.startswith("."):
        return None

    file = (HTML_DIR / filename).resolve()
    content_type = STATIC_TYPES.get(file.suffix.lower())
    if file.parent != HTML_DIR.resolve() or not content_type:
        return None

    try:
        return file.read_bytes(), content_type
    except (FileNotFoundError, IsADirectoryError):
        return None


def server(environ, start_response):
    path = environ["PATH_INFO"]
    method = environ["REQUEST_METHOD"]
    status = "404 Not Found"
    body = b"<h1>404 - Page Not Found</h1>"
    content_type = HTML_TYPE
    extra_headers = []

    if method not in ("GET", "HEAD"):
        status = "405 Method Not Allowed"
        body = b"<h1>405 - Method Not Allowed</h1>"
        extra_headers.append(("Allow", "GET, HEAD"))
    elif path in ("/", "/index.html"):
        status = "200 OK"
        body = homepage().encode("utf-8")
    elif path in ("/course", "/course/", "/course/python", "/course/python/"):
        status = "200 OK"
        body = course().encode("utf-8")
    else:
        static = static_file(path)
        if static is not None:
            body, content_type = static
            status = "200 OK"

    headers = [
        ("Content-Type", content_type),
        ("Content-Length", str(len(body))),
    ] + extra_headers
    start_response(status, headers)
    return [b"" if method == "HEAD" else body]


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
    print("Starting server...")
    # The reference server is for local development, not public hosting.
    with make_server("127.0.0.1", port, server) as httpd:
        print(f"Serving on port {port}...")
        httpd.serve_forever()
