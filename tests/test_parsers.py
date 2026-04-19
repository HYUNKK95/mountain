from textwrap import dedent

from wuxia_engine.prompts.parsers import parse_json_loose, parse_writer_output


def test_parse_writer_ok():
    text = dedent(
        """\
        📆 경광(京光) 3년 | 3월 21일 | 술시 | 흐림 | 산서 | ☞ 무소식
        ═══════════════════════════════════════
        계단을 올라선다. 낭인이 앉아 있다.
        "앉든가."
        ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        【 상태창 】
        ◈ 기본 정보
          이름: 무명 | 성별: 남 | 나이: 22
        ◈ 현재 자원
          생명력 100/100
        ◈ 성장 스탯
          근골 12
        ◈ 상태 & 무공
          상태이상: 없음
        ◈ 소지 & 경제
          소지금: 0
        ◈ 주요 인연
          없음
        ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        """
    )
    r = parse_writer_output(text)
    assert r.ok
    assert "계단을 올라선다" in r.narration
    assert "◈ 기본 정보" in r.status_box_text


def test_parse_writer_missing_section():
    text = (
        "📆 경광 3년 | 3.21 | 술시 | 흐림 | 산서 | ☞ 무소식\n"
        "═══\n본문\n━━━━━\n【 상태창 】\n◈ 기본 정보\n이름: 무명\n━━━━━\n"
    )
    r = parse_writer_output(text)
    assert not r.ok
    assert "◈ 현재 자원" in r.missing_sections


def test_parse_json_loose_codefence():
    raw = '```json\n{"a": 1, "b": [1,2]}\n```'
    d = parse_json_loose(raw)
    assert d == {"a": 1, "b": [1, 2]}


def test_parse_json_loose_prefix_suffix():
    raw = '여기 결과:\n{"x": 3}\n끝.'
    d = parse_json_loose(raw)
    assert d == {"x": 3}
