"""masterup skill の入口契約を固定するテスト。"""

from __future__ import annotations

from pathlib import Path


def _repo_root() -> Path:
    return Path(__file__).resolve().parents[1]


def _read_masterup_skill() -> str:
    path = _repo_root() / ".claude" / "skills" / "masterup" / "SKILL.md"
    return path.read_text(encoding="utf-8")


def _slice_between(text: str, start_marker: str, end_marker: str) -> str:
    start_idx = text.find(start_marker)
    if start_idx == -1:
        raise AssertionError(f"{start_marker!r} が見つかりません")

    end_idx = text.find(end_marker, start_idx)
    if end_idx == -1:
        raise AssertionError(f"{end_marker!r} が見つかりません")

    return text[start_idx:end_idx]


def _download_completeness_block() -> str:
    return _slice_between(
        _read_masterup_skill(),
        "### Step 1.5: DL 完全性チェック（部分ダウンロード検知）",
        "### Step 2: WebFetch でプレイリスト情報を取得",
    )


def test_masterup_download_completeness_check_runs_before_webfetch_fallback() -> None:
    skill = _read_masterup_skill()

    step_1_5_idx = skill.find("### Step 1.5: DL 完全性チェック（部分ダウンロード検知）")
    step_2_idx = skill.find("### Step 2: WebFetch でプレイリスト情報を取得")

    assert step_1_5_idx != -1
    assert step_2_idx != -1
    assert step_1_5_idx < step_2_idx


def test_masterup_download_completeness_uses_existing_expected_count_contract() -> None:
    block = _download_completeness_block()

    assert "read_pattern_count" in block
    assert "expected_download_count" in block
    assert "count_audio_files" in block
    assert "workflow-state.json::planning.music.expected_file_count" in block
    assert "read_expected_file_count" in block
    assert "explicit_expected = read_expected_file_count(coll_dir)" in block
    assert "expected = expected_download_count(pattern_count, explicit_expected)" in block
    assert "通常は `pattern_count × 2`" in block
    assert "`expected_file_count` が保存されている場合は大きい方を使う" in block


def test_masterup_download_completeness_does_not_trust_music_downloaded_flag() -> None:
    block = _download_completeness_block()

    assert "`assets.music_downloaded` が `true` でも本チェックはスキップしない" in block
    assert "`assets.music_downloaded` が `true` であっても揃っているとはみなさない" in block
    assert "部分ダウンロード" in block


def test_masterup_download_completeness_documents_stop_and_continue_branches() -> None:
    block = _download_completeness_block()

    assert "**`actual == 0`**" in block
    assert "`/suno-helper` 未実行" in block
    assert "**`0 < actual < expected`**" in block
    assert "不足曲数（`expected - actual`）" in block
    assert "**`actual >= expected`**" in block
    assert "チェック OK として Step 2 へ進む" in block
    assert "期待曲数が算出不能なため本チェックをスキップ" in block
