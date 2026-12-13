"""Preview the public page routes locally."""
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

class Preview(SimpleHTTPRequestHandler):
    def send_head(self):
        parts = urlsplit(self.path)
        path = parts.path
        slug = path.rstrip('/').removesuffix('.html').lstrip('/')
        if '/' not in slug and Path(slug+'.html').is_file():
            canonical = '/' if slug=='index' else '/'+slug
            if canonical != path:
                self.send_response(308)
                self.send_header('Location', canonical+('?' + parts.query if parts.query else ''))
                self.end_headers()
                return
            self.path = '/'+slug+'.html'
        return super().send_head()


if __name__ == '__main__':
    ThreadingHTTPServer(('127.0.0.1',8000),Preview).serve_forever()
