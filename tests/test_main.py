from io import BytesIO

from flask.testing import FlaskClient
from flask import Response

import micro_file_server.__main__ as mfs
from micro_file_server.__main__ import app, OFile, create_argument_parser


def upload_via_http(client, location="/", filename="test.txt", content=b"test"):
    """Simulate an HTML multipart upload request."""
    return client.post(
        '/upload',
        data={
            'location': location,
            'file': (BytesIO(content), filename),
        },
        content_type='multipart/form-data',
    )


def test_main():
    app.testing = True
    with app.test_client() as client:
        client: FlaskClient
        r: Response = client.get('/')
        assert r.status_code == 200

        # r = client.get('/../')
        # assert r.status_code == 400


def test_nouploading_parser_disables_uploading(monkeypatch):
    monkeypatch.setenv("FLASK_UPLOADING_ENABLED", "true")
    args = create_argument_parser().parse_args(["--nouploading"])

    assert args.nouploading is True


def test_uploading_enabled_by_default(monkeypatch):
    monkeypatch.delenv("FLASK_UPLOADING_ENABLED", raising=False)
    args = create_argument_parser().parse_args([])

    assert args.nouploading is False


def test_template_renders_upload_form(monkeypatch):
    monkeypatch.setattr("micro_file_server.__main__.UPLOADING_ENABLED", True)

    app.testing = True
    with app.test_client() as client:
        response = client.get('/')

    assert response.status_code == 200
    assert b"Upload New File" in response.data
    assert b'<form action="/upload" method="post" enctype="multipart/form-data">' in response.data


def test_upload_cannot_escape_current_directory(monkeypatch):
    monkeypatch.setattr(mfs, "UPLOADING_ENABLED", True)

    app.testing = True
    with app.test_client() as client:
        response = upload_via_http(client, location="/../", filename="escape.txt", content=b"outside")

    assert response.status_code == 400
    assert b'Wrong save path' in response.data


def test_upload_saves_to_correct_directory(monkeypatch, tmp_path):
    upload_dir = tmp_path / "uploads"
    upload_dir.mkdir()
    monkeypatch.setattr(mfs, "UPLOADING_ENABLED", True)
    monkeypatch.setattr(mfs, "BASE_DIR", str(tmp_path))
    monkeypatch.setattr(mfs, "ALLOW_REWRITE", True)

    app.testing = True
    with app.test_client() as client:
        response = upload_via_http(
            client,
            location="/uploads",
            filename="message.txt",
            content=b"uploaded",
        )

    uploaded_file = upload_dir / "message.txt"
    assert response.status_code == 302
    assert response.headers["Location"] == "/uploads"
    assert uploaded_file.read_bytes() == b"uploaded"


def test_template_renders_disabled_message(monkeypatch):
    monkeypatch.setattr("micro_file_server.__main__.UPLOADING_ENABLED", False)

    app.testing = True
    with app.test_client() as client:
        response = client.get('/')

    assert response.status_code == 200
    assert b"Uploading disabled." in response.data
    assert b"Upload New File" not in response.data
