from app.utils.chunking import chunk_text


def test_chunk_text_splits_long_text_with_overlap():
    words = [f"word{i}" for i in range(300)]
    text = " ".join(words)

    chunks = chunk_text(text, chunk_size_words=120, overlap_words=20)

    assert len(chunks) > 1
    first_chunk_words = chunks[0].split()
    second_chunk_words = chunks[1].split()
    assert first_chunk_words[-20:] == second_chunk_words[:20]


def test_chunk_text_returns_single_chunk_for_short_text():
    chunks = chunk_text("just a few words here")

    assert chunks == ["just a few words here"]


def test_chunk_text_returns_empty_list_for_empty_text():
    assert chunk_text("") == []


def test_chunk_text_rejects_overlap_not_smaller_than_chunk_size():
    try:
        chunk_text("some text", chunk_size_words=10, overlap_words=10)
        assert False, "expected ValueError"
    except ValueError:
        pass
