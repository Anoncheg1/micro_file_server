#!/usr/bin/env bash
# Launch micro_file_server via Gunicorn when available, else run main().

set -euo pipefail

if command -v gunicorn >/dev/null 2>&1; then
	if [[ $# -eq 0 ]]; then
		set -- --bind 0.0.0.0:8080
	fi
	exec gunicorn "$@" micro_file_server.__main__:app
fi

exec python3 -m micro_file_server.__main__ "$@"
