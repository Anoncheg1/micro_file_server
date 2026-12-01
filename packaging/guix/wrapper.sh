#!/usr/bin/env bash
# Launch micro_file_server via Gunicorn when available, else run main().
# Gunicorn reads CLI arguments directly, so extra flags, TLS options, and
# --log-level debug are placed before micro_file_server.__main__:app.

set -euo pipefail

cert_dir=""
for dir in /usr/share/micro-file-server/.cert .cert; do
	if [[ -f "${dir}/key.pem" ]]; then
		cert_dir="${dir}"
		break
	fi
done

if command -v gunicorn >/dev/null 2>&1; then
	args=()
	if [[ $# -eq 0 ]]; then
		args+=(--bind 0.0.0.0:8080)
	else
		args+=("$@")
	fi

	if [[ -n "${cert_dir}" ]]; then
		args+=(--keyfile "${cert_dir}/key.pem" --certfile "${cert_dir}/cert.pem")
	fi

	args+=(--log-level debug)
	exec gunicorn "${args[@]}" micro_file_server.__main__:app
fi

if [[ $# -eq 0 && -n "${cert_dir}" ]]; then
	set -- --cert "${cert_dir}/cert.pem" --key "${cert_dir}/key.pem"
fi

exec python3 -m micro_file_server.__main__ "$@"
