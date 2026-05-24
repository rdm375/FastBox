

def test_search_endpoint_empty_query(client):
    response = client.get('/search')
    assert response.status_code == 200
    assert 'Search FastBox' in response.text


def test_search_endpoint_finds_uploaded_filename(client):
    response = client.post('/upload', files={'file': ('phase-five-map.txt', b'treasure', 'text/plain')}, follow_redirects=False)
    assert response.status_code == 200
    search = client.get('/search?q=phase-five')
    assert search.status_code == 200
    assert '<mark>phase-five</mark>' in search.text or '<mark>phase</mark>' in search.text


def test_search_endpoint_finds_board_content(client):
    client.post('/thread', data={'title': 'Garden Plans', 'nickname': 'Anon', 'body': 'Plant moonflowers tonight'}, follow_redirects=False)
    response = client.get('/search?q=moonflowers&type=threads')
    assert response.status_code == 200
    assert 'Garden Plans' in response.text
    assert '<mark>moonflowers</mark>' in response.text


def test_search_endpoint_finds_chat_history(client, isolated_fastbox):
    isolated_fastbox.insert_chat_message(nickname='Searcher', message='The lantern is blue')
    response = client.get('/search?q=lantern&type=chat')
    assert response.status_code == 200
    assert '<mark>lantern</mark>' in response.text
    assert 'Searcher' in response.text


def test_search_invalid_filter_returns_400(client):
    response = client.get('/search?q=test&type=invalid')
    assert response.status_code == 400


def test_search_graceful_empty_results(client):
    response = client.get('/search?q=notfoundanywhere')
    assert response.status_code == 200
    assert 'No results found' in response.text
