# one browser for tests and films: python can ask any page to draw itself
import asyncio, http.server, threading, functools, socketserver, os, re, sys
from playwright.async_api import async_playwright
W = '/home/claude/work/lamaa'
ARGS = ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--no-sandbox', '--force-color-profile=srgb']
class H(http.server.SimpleHTTPRequestHandler):
    extensions_map = {**http.server.SimpleHTTPRequestHandler.extensions_map, '.avif': 'image/avif', '.webp': 'image/webp', '.js': 'text/javascript', '.woff2': 'font/woff2'}
    def log_message(s, *a): pass
    def end_headers(s): s.send_header('Cache-Control', 'no-store'); super().end_headers()
class T(socketserver.ThreadingTCPServer): allow_reuse_address = True; daemon_threads = True
def serve(port, root=W): t = T(('127.0.0.1', port), functools.partial(H, directory=root)); threading.Thread(target=t.serve_forever, daemon=True).start(); return t
async def cdn(c): pass
def _s(root, port): return serve(port, root)
