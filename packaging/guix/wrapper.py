#!/usr/bin/env python3
"""Launch micro_file_server via Gunicorn when available, else run main().

Gunicorn's WSGIApplication parses sys.argv rather than constructor arguments
for the WSGI target, so this wrapper appends 'micro_file_server.__main__:app'
to sys.argv (preserving user CLI flags, defaulting to --bind 0.0.0.0:8080
when none are passed) and sets a usage template as prog.
"""

from pathlib import Path
import shutil
import sys


def _cert_pair() -> tuple[str, str] | None:
    for cert_dir in (Path("/usr/share/micro-file-server/.cert"), Path(".cert")):
        key, cert = cert_dir / "key.pem", cert_dir / "cert.pem"
        if key.is_file():
            return str(cert), str(key)
    return None


def main() -> int:
    pair = _cert_pair()

    if shutil.which("gunicorn"):
        from gunicorn.app.wsgiapp import WSGIApplication

        extra = sys.argv[1:] if len(sys.argv) > 1 else ["--bind", "0.0.0.0:8080"]
        tls = ["--keyfile", pair[1], "--certfile", pair[0]] if pair else []
        sys.argv = [sys.argv[0], *extra, *tls, "--log-level", "debug", "micro_file_server.__main__:app"]
        return WSGIApplication("%(prog)s [OPTIONS] [APP_MODULE]").run()

    from micro_file_server.__main__ import main as app_main

    if len(sys.argv) == 1 and pair:
        sys.argv = [sys.argv[0], "--cert", pair[0], "--key", pair[1]]
    return app_main()


if __name__ == "__main__":
    sys.exit(main())
