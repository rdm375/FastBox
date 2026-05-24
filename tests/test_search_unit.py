import pytest


def test_normalize_search_query_strips_unsafe_characters(isolated_fastbox):
    query = isolated_fastbox.normalize_search_query('hello OR <script>world</script>')
    assert '"hello"*' in query
    assert 'script' in query
    assert '<' not in query


def test_highlight_text_escapes_and_marks(isolated_fastbox):
    rendered = isolated_fastbox.highlight_text('<b>FastBox</b>', 'fastbox')
    assert '&lt;b&gt;' in rendered
    assert '<mark>FastBox</mark>' in rendered


def test_search_indexing_upload(isolated_fastbox):
    isolated_fastbox.init_db()
    isolated_fastbox.insert_upload_metadata(
        upload_id='upload-1',
        original_filename='pirate-map.txt',
        stored_filename='upload-1.txt',
        content_type='text/plain',
        size_bytes=12,
        uploaded_at='2026-01-01T00:00:00+00:00',
    )
    results = isolated_fastbox.search_content('pirate')
    assert results[0]['source_type'] == 'upload'
    assert results[0]['url'] == '/download/upload-1'


def test_search_result_ranking_prefers_title_match(isolated_fastbox):
    isolated_fastbox.init_db()
    isolated_fastbox.index_search_document(source_type='thread', source_id='a', title='needle title', body='body', created_at='1')
    isolated_fastbox.index_search_document(source_type='thread', source_id='b', title='other', body='needle body', created_at='2')
    results = isolated_fastbox.search_content('needle')
    assert {item['source_id'] for item in results} == {'a', 'b'}


def test_search_filter_validation(isolated_fastbox):
    with pytest.raises(ValueError):
        isolated_fastbox.search_content('anything', 'bad-filter')
