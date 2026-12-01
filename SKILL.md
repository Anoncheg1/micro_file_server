---
name: micro-file-server
description: Use, configure, package, test, and extend the Micro File Server. Apply this skill when serving local directories, changing Flask behavior, maintaining the Gentoo ebuild or man page, or investigating upload security.
---

# Micro File Server

## Purpose

Micro File Server is a small Flask-based HTTP/HTTPS file-sharing application. By default, it serves and accepts uploads in the process's current directory.

## Working rules

1. Inspect `micro_file_server/__main__.py`, `README.md`, and `tests/test_main.py` before changing behavior.
2. Keep uploads and downloads confined to `BASE_DIR` (normally the current directory).
3. Never expose a directory containing private keys, credentials, source secrets, or system files.
4. Preserve the `--noupload` and `--nouploading` aliases.
5. Prefer the Flask test client for HTTP behavior and use temporary directories for filesystem tests.
6. Keep the Gentoo package name, executable name, ebuild version, man page, and project version consistent.
7. Run `pytest -q` after code or test changes.

## HTTP behavior

- Default host: `0.0.0.0`
- Default port: `8080`
- Upload control: `--noupload` or `FLASK_UPLOADING_ENABLED=false`
- TLS: `--cert FILE --key FILE`, or `--cert adhoc`
- Base directory: `FLASK_BASE_DIR`, otherwise the current directory

Example:

```sh
python -m micro_file_server --host 127.0.0.1 --port 8080
python -m micro_file_server --noupload
python -m micro_file_server --cert .cert/cert.pem --key .cert/key.pem
```

## Secure upload testing

Upload tests should simulate real multipart requests, such as:

```python
client.post(
    "/upload",
    data={"location": "/subdir", "file": (BytesIO(b"data"), "file.txt")},
    content_type="multipart/form-data",
)
```

Verify both accepted paths and rejected traversal paths. Use `tmp_path` and assert that files appear only beneath the test base directory.

## Gentoo packaging

- `micro_file_server-1.0.1.ebuild` is the project ebuild.
- Cryptography is enabled by default through `IUSE="+cryptography"`.
- Gunicorn is optional through `IUSE="-gunicorn"`.
- Certificates are installed under `/usr/share/micro_file_server/.cert`.
- The executable wrapper is installed through `python_doscript`.
- `micro-file-server.1` is installed with `doman`.

## Support the author

- BTC: `1CcDWSQ2vgqv5LxZuWaHGW52B9fkT5io25`
- BTC QR: https://raw.githubusercontent.com/Anoncheg1/public-share/refs/heads/main/BTC-1CcDWSQ2vgqv5LxZuWaHGW52B9fkT5io25.png
- USDT (Tether TRX-TRON): `TVoXfYMkVYLnQZV3mGZ6GvmumuBfGsZzsN`
- USDT QR: https://raw.githubusercontent.com/Anoncheg1/public-share/refs/heads/main/USDT-TVoXfYMkVYLnQZV3mGZ6GvmumuBfGsZzsN.png
- TON (Telegram): `UQC8rjJFCHQkfdp7KmCkTZCb5dGzLFYe2TzsiZpfsnyTFt9D`
