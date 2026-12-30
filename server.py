from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
import os
os.chdir(Path(__file__).parent/'public')
class Handler(SimpleHTTPRequestHandler):
    def do_GET(self):
        if not Path(self.translate_path(self.path)).is_file() and not self.path.startswith('/assets/') and self.path!='/data.json':
            self.path='/index.html'
        return super().do_GET()
    def end_headers(self):
        self.send_header('Cache-Control','no-cache')
        super().end_headers()
print('Spacefarer restoration: http://localhost:5173',flush=True)
ThreadingHTTPServer(('127.0.0.1',5173),Handler).serve_forever()
