# -*- coding: utf-8 -*-
"""Denemelerin yerel sunucusu: python araclar/test/sunucu.py <kapı>. Yalnızca bu bilgisayardan erişilir.
python -m http.server aynı anda en çok 5 isteği bekletir; sayfa çok dosya isteyince bazıları düşüyor, deneme rastgele kalıyordu."""
import functools, pathlib, sys
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer


class Sunucu(ThreadingHTTPServer):
    request_queue_size = 128
    daemon_threads = True


class Dosya(SimpleHTTPRequestHandler):
    def log_message(self, *a): pass


Sunucu(('127.0.0.1', int(sys.argv[1])), functools.partial(Dosya, directory=str(pathlib.Path(__file__).resolve().parents[2]))).serve_forever()
