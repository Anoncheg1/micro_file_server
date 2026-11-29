from flask.testing import FlaskClient
from flask import Response

from micro_file_server.__main__ import app, OFile


def test_main():
    app.testing = True
    with app.test_client() as client:
        client: FlaskClient
        r: Response = client.get('/')
        assert r.status_code == 200

        r = client.get('/../')
        assert r.status_code == 400


def test_template_renders_upload_form(monkeypatch):
    monkeypatch.setattr("micro_file_server.__main__.UPLOADING_ENABLED", True)

    app.testing = True
    with app.test_client() as client:
        response = client.get('/')

    assert response.status_code == 200
    assert b"Upload New File" in response.data
    assert b'<form action="/upload" method="post" enctype="multipart/form-data">' in response.data


def test_template_renders_disabled_message(monkeypatch):
    monkeypatch.setattr("micro_file_server.__main__.UPLOADING_ENABLED", False)

    app.testing = True
    with app.test_client() as client:
        response = client.get('/')

    assert response.status_code == 200
    assert b"Uploading disabled." in response.data
    assert b"Upload New File" not in response.data
