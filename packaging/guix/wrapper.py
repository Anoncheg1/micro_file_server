#!/usr/bin/env python3
"""Launch micro_file_server via Gunicorn when available, else run main().

Gunicorn's WSGIApplication parses sys.argv rather than constructor arguments
for the WSGI target, so this wrapper appends 'micro_file_server.__main__:app'
to sys.argv (preserving user CLI flags, or defaulting to --bind 0.0.0.0:8080
when no arguments are given) and sets a usage template as prog.
"""

import shutil
import sys


def main() -> int:
    if shutil.which("gunicorn"):
        from gunicorn.app.wsgiapp import WSGIApplication

        extra_args = sys.argv[1:] if len(sys.argv) > 1 else ["--bind", "0.0.0.0:8080"]
        sys.argv = [sys.argv[0], *extra_args, "micro_file_server.__main__:app"]
        app = WSGIApplication("%(prog)s [OPTIONS] [APP_MODULE]")
        return app.run()

    from micro_file_server.__main__ import main as app_main

    return app_main()


if __name__ == "__main__":
    sys.exit(main())
