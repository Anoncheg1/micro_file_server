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

        r = client.get('/../')
        assert r.status_code == 400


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


def test_dot_names_are_visible_by_default(monkeypatch, tmp_path):
    (tmp_path / ".secret.txt").write_text("hidden")
    (tmp_path / ".private").mkdir()
    (tmp_path / "visible.txt").write_text("visible")

    monkeypatch.setattr(mfs, "BASE_DIR", str(tmp_path))
    monkeypatch.setattr(mfs, "HIDE_HIDDEN", False)

    app.testing = True
    with app.test_client() as client:
        response = client.get('/')

    assert response.status_code == 200
    assert b".secret.txt" in response.data
    assert b".private" in response.data
    assert b"visible.txt" in response.data


def test_dot_names_are_hidden_when_configured(monkeypatch, tmp_path):
    (tmp_path / ".secret.txt").write_text("hidden")
    monkeypatch.setattr(mfs, "BASE_DIR", str(tmp_path))
    monkeypatch.setattr(mfs, "HIDE_HIDDEN", True)

    app.testing = True
    with app.test_client() as client:
        response = client.get('/')

    assert response.status_code == 200
    assert b".secret.txt" not in response.data


def test_allow_rewrite_controls_existing_upload(monkeypatch, tmp_path):
    existing = tmp_path / "existing.txt"
    existing.write_text("old")
    monkeypatch.setattr(mfs, "UPLOADING_ENABLED", True)
    monkeypatch.setattr(mfs, "BASE_DIR", str(tmp_path))
    monkeypatch.setattr(mfs, "ALLOW_REWRITE", False)

    app.testing = True
    with app.test_client() as client:
        response = upload_via_http(client, filename="existing.txt", content=b"new")

    assert response.status_code == 400
    assert b"File already exist" in response.data
    assert existing.read_text() == "old"


def test_environment_default_and_boolean_values(monkeypatch):
    monkeypatch.delenv("FLASK_HIDE_HIDDEN", raising=False)
    monkeypatch.delenv("FLASK_ALLOW_REWRITE", raising=False)
    assert mfs.env_bool("FLASK_HIDE_HIDDEN", False) is False
    assert mfs.env_bool("FLASK_ALLOW_REWRITE", True) is True

    monkeypatch.setenv("FLASK_HIDE_HIDDEN", "true")
    monkeypatch.setenv("FLASK_ALLOW_REWRITE", "false")
    assert mfs.env_bool("FLASK_HIDE_HIDDEN", False) is True
    assert mfs.env_bool("FLASK_ALLOW_REWRITE", True) is False


def test_dot_names_can_be_uploaded_and_listed(monkeypatch, tmp_path):
    private_dir = tmp_path / ".private"
    private_dir.mkdir()
    monkeypatch.setattr(mfs, "UPLOADING_ENABLED", True)
    monkeypatch.setattr(mfs, "BASE_DIR", str(tmp_path))
    monkeypatch.setattr(mfs, "HIDE_HIDDEN", False)
    monkeypatch.setattr(mfs, "ALLOW_REWRITE", True)

    app.testing = True
    with app.test_client() as client:
        response = upload_via_http(
            client,
            location="/.private",
            filename=".secret.txt",
            content=b"dot file",
        )
        listing = client.get('/')
        directory_listing = client.get('/.private')

    assert response.status_code == 302
    assert (private_dir / ".secret.txt").read_bytes() == b"dot file"
    assert b".private" in listing.data
    assert b".secret.txt" in directory_listing.data


def test_template_renders_disabled_message(monkeypatch):
    monkeypatch.setattr("micro_file_server.__main__.UPLOADING_ENABLED", False)

    app.testing = True
    with app.test_client() as client:
        response = client.get('/')

    assert response.status_code == 200
    assert b"Uploading disabled." in response.data
    assert b"Upload New File" not in response.data
