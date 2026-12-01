#!/usr/bin/env python3
import shutil
import sys


def main() -> int:
    if shutil.which("gunicorn"):
        from gunicorn.app.wsgiapp import WSGIApplication

        app = WSGIApplication(
            "micro_file_server.__main__:app",
            sys.argv[1:],
        )
        return app.run()

    from micro_file_server.__main__ import main as app_main

    return app_main()


if __name__ == "__main__":
    sys.exit(main())
