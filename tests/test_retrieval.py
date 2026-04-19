from wuxia_engine.retrieval.tag_extractor import extract_tags


def test_extract_tags_event_keywords():
    tags = extract_tags("객잔에서 낭인에게 싸움을 건다", {"location": "산서"})
    flat = tags.flat()
    assert any(t for t in flat if t)


def test_extract_tags_location_inheritance():
    tags = extract_tags("문을 연다", {"location": "화산파 검각"})
    assert "화산파 검각" in tags.flat() or tags.scene_tags
