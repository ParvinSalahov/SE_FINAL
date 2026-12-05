def test_footer_shows_build(client):
    response = client.get("/")
    assert response.status_code == 200
    assert b"QuizHub - build" in response.data


def test_footer_on_404_page(client):
    response = client.get("/no-such-page")
    assert response.status_code == 404
    assert b"QuizHub - build" in response.data
