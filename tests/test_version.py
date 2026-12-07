def test_version_prefers_render_commit(client, monkeypatch):
    monkeypatch.setenv("RENDER_GIT_COMMIT", "render123456789")
    monkeypatch.setenv("GIT_SHA", "docker987654321")

    response = client.get("/version")

    assert response.status_code == 200
    assert response.get_json() == {
        "app": "QuizHub",
        "version": "render1",
    }


def test_version_uses_git_sha_when_render_commit_is_missing(client, monkeypatch):
    monkeypatch.delenv("RENDER_GIT_COMMIT", raising=False)
    monkeypatch.setenv("GIT_SHA", "abcdef1234567")

    response = client.get("/version")

    assert response.status_code == 200
    assert response.get_json() == {
        "app": "QuizHub",
        "version": "abcdef1",
    }


def test_version_is_unknown_when_no_revision_is_set(client, monkeypatch):
    monkeypatch.delenv("RENDER_GIT_COMMIT", raising=False)
    monkeypatch.delenv("GIT_SHA", raising=False)

    response = client.get("/version")

    assert response.status_code == 200
    assert response.get_json() == {
        "app": "QuizHub",
        "version": "unknown",
    }