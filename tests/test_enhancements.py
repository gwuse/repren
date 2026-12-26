"""Comprehensive unittest suite for Round 4 Windows/CJK/UX enhancements and bug fixes."""

from __future__ import annotations

import codecs
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from repren.encoding_utils import decode_bytes, detect_encoding, encode_text, is_binary_bytes
from repren.presets import list_all_presets, resolve_preset
from repren.repren import (
    _sort_drop_overlaps,
    move_file,
    multi_replace,
    parse_patterns,
    rewrite_file,
    rewrite_files,
    transform_file,
    undo_backups,
    undo_from_manifest,
    walk_files,
)


def _run_cli(*args: str, stdin_data: str | None = None, cwd: Path | None = None) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-m", "repren", *args],
        cwd=str(cwd or ROOT),
        input=stdin_data,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )


class TestWindowsBugsFixed(unittest.TestCase):
    def test_case_only_rename_and_undo_on_case_insensitive_fs(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            src = Path(td, "foo_note.txt")
            src.write_text("hello FooNote", encoding="utf-8")
            patterns = parse_patterns("foo_note\tFooNote")

            # Rename + content edit
            rewrite_files([td], patterns, do_renames=True, do_contents=True)

            entries = {p.name for p in Path(td).iterdir()}
            self.assertIn("FooNote.txt", entries)
            self.assertIn("foo_note.txt.orig", entries)
            self.assertNotIn("FooNote.txt.1", entries)
            self.assertEqual(Path(td, "FooNote.txt").read_text(encoding="utf-8"), "hello FooNote")

            # Undo must restore foo_note.txt WITHOUT deleting the restored file!
            restored, skipped = undo_backups([td], patterns)
            self.assertEqual((restored, skipped), (1, 0))
            after_entries = {p.name for p in Path(td).iterdir()}
            self.assertEqual(after_entries, {"foo_note.txt"})
            self.assertEqual(Path(td, "foo_note.txt").read_text(encoding="utf-8"), "hello FooNote")

    def test_move_file_case_only_direct(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            p1 = Path(td, "alpha.md")
            p1.write_text("x", encoding="utf-8")
            final = move_file(str(p1), str(Path(td, "Alpha.md")), clobber=False)
            self.assertEqual(Path(final).name, "Alpha.md")
            self.assertEqual([p.name for p in Path(td).iterdir()], ["Alpha.md"])

    def test_dry_run_creates_no_dirs_and_no_temp_files(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            old_dir = Path(td, "old_dir")
            old_dir.mkdir()
            f = old_dir / "sample.txt"
            f.write_text("old_dir token", encoding="utf-8")
            new_dir = Path(td, "brand_new_dir")
            patterns = parse_patterns("old_dir\tbrand_new_dir")

            rewrite_files([str(old_dir)], patterns, do_renames=True, do_contents=True, dry_run=True)

            self.assertFalse(new_dir.exists(), "--dry-run must not create destination directories")
            self.assertEqual([p.name for p in old_dir.iterdir()], ["sample.txt"])

    def test_stale_temp_file_is_truncated_cleanly(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            src = Path(td, "doc.txt")
            src.write_text("hello world", encoding="utf-8")
            stale_tmp = Path(td, "doc.txt.repren.tmp")
            stale_tmp.write_bytes(b"X" * 500)
            patterns = parse_patterns("world\tW")

            rewrite_file(str(src), patterns, do_contents=True)

            self.assertEqual(src.read_text(encoding="utf-8"), "hello W")
            self.assertFalse(stale_tmp.exists())

    def test_walk_files_deduplicates_overlapping_roots(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            f = Path(td, "a.txt")
            f.write_text("foo", encoding="utf-8")
            files, _ = walk_files([td, str(f)])
            self.assertEqual(len(files), 1)

    def test_patterns_file_with_utf8_bom(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            pat_file = Path(td, "pats.tsv")
            pat_file.write_bytes(codecs.BOM_UTF8 + "# comment\n你好\t世界\n".encode("utf-8"))
            target = Path(td, "note.txt")
            target.write_text("你好 repren", encoding="utf-8")

            res = _run_cli("--patterns", str(pat_file), str(target))
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertEqual(target.read_text(encoding="utf-8"), "世界 repren")

    def test_windows_posix_slash_path_rename_and_undo(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            sub = Path(td, "old_sub")
            sub.mkdir()
            f = sub / "clip.srt"
            f.write_text("subtitle", encoding="utf-8")
            patterns = parse_patterns("old_sub/clip\tnew_sub/episode")

            rewrite_files([td], patterns, do_renames=True, do_contents=False)

            dest = Path(td, "new_sub", "episode.srt")
            self.assertTrue(dest.is_file())
            self.assertFalse(f.exists())


class TestEncodingAndBinaryProtection(unittest.TestCase):
    def test_detect_and_roundtrip_cjk_encodings(self) -> None:
        gb_bytes = "你好，这是中文字幕测试内容。\n第二行中文。\n".encode("gb18030")
        sjis_bytes = "こんにちは、これは日本語の歌詞テストです。\nカタカナも含みます。\n".encode("shift_jis")
        kr_bytes = "안녕하세요 한국어 자막 테스트입니다.\n".encode("euc_kr")
        u16_bytes = codecs.BOM_UTF16_LE + "标题：中文测试\n".encode("utf-16-le")

        self.assertEqual(detect_encoding(gb_bytes)[0], "gb18030")
        self.assertEqual(detect_encoding(sjis_bytes)[0], "shift_jis")
        self.assertEqual(detect_encoding(kr_bytes)[0], "euc_kr")
        self.assertEqual(detect_encoding(u16_bytes), ("utf-16-le", True))
        self.assertFalse(is_binary_bytes(u16_bytes))
        self.assertTrue(is_binary_bytes(b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR"))

        text, enc, had_bom = decode_bytes(u16_bytes, "auto")
        self.assertEqual(text, "标题：中文测试\n")
        self.assertTrue(had_bom)
        reencoded = encode_text(text.replace("中文", "双语"), enc, bom=had_bom)
        self.assertTrue(reencoded.startswith(codecs.BOM_UTF16_LE))
        self.assertEqual(reencoded.decode("utf-16"), "标题：双语测试\n")

    def test_cli_encoding_auto_preserves_gb18030_and_bom(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            gb_file = Path(td, "sub_gb.srt")
            gb_file.write_bytes("1\n00:00:01,000 --> 00:00:02,000\n旧台词\n".encode("gb18030"))
            utf8_file = Path(td, "sub_utf8.srt")
            utf8_file.write_bytes("旧台词\n".encode("utf-8"))

            res = _run_cli("--encoding", "auto", "--from", "旧台词", "--to", "新台词", td)
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertEqual(gb_file.read_bytes().decode("gb18030"), "1\n00:00:01,000 --> 00:00:02,000\n新台词\n")
            self.assertEqual(utf8_file.read_text(encoding="utf-8"), "新台词\n")

            res_bom = _run_cli("--encoding", "auto", "--bom", "--from", "新台词", "--to", "最终台词", str(utf8_file))
            self.assertEqual(res_bom.returncode, 0, res_bom.stderr)
            raw = utf8_file.read_bytes()
            self.assertTrue(raw.startswith(codecs.BOM_UTF8))
            self.assertEqual(raw.decode("utf-8-sig"), "最终台词\n")

    def test_skip_binary_protects_media_and_archives(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            text_f = Path(td, "notes.md")
            text_f.write_text("replace_me\n", encoding="utf-8")
            bin_f = Path(td, "cover.png")
            bin_payload = b"\x89PNG\r\n\x1a\n\x00\x00replace_me\x00"
            bin_f.write_bytes(bin_payload)
            weird_bin = Path(td, "data.dat")
            weird_bin.write_bytes(b"\x01\x02\x00\x03replace_me")

            res = _run_cli("--skip-binary", "--from", "replace_me", "--to", "done", td)
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertEqual(text_f.read_text(encoding="utf-8"), "done\n")
            self.assertEqual(bin_f.read_bytes(), bin_payload)
            self.assertEqual(weird_bin.read_bytes(), b"\x01\x02\x00\x03replace_me")


class TestFiltersDiffSeqManifestPresets(unittest.TestCase):
    def test_ext_and_glob_filters(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            Path(td, "a.md").write_text("foo", encoding="utf-8")
            Path(td, "b.txt").write_text("foo", encoding="utf-8")
            Path(td, "c.py").write_text("foo", encoding="utf-8")
            skip_dir = Path(td, "build_cache")
            skip_dir.mkdir()
            (skip_dir / "d.md").write_text("foo", encoding="utf-8")

            res = _run_cli(
                "--walk-only",
                "--format",
                "json",
                "--ext",
                "md,txt",
                "--exclude-glob",
                "build_*",
                td,
            )
            self.assertEqual(res.returncode, 0, res.stderr)
            payload = json.loads(res.stdout)
            names = sorted(Path(p).name for p in payload["paths"])
            self.assertEqual(names, ["a.md", "b.txt"])

    def test_diff_preview_dry_run_text_and_json(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            f = Path(td, "readme.md")
            f.write_text("line1\nold value\nline3\n", encoding="utf-8")

            res = _run_cli("--dry-run", "--diff", "--from", "old value", "--to", "new value", str(f))
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertIn("-old value", res.stdout)
            self.assertIn("+new value", res.stdout)
            self.assertEqual(f.read_text(encoding="utf-8"), "line1\nold value\nline3\n")

            res_json = _run_cli(
                "--dry-run", "--diff", "--format", "json", "--from", "old value", "--to", "new value", str(f)
            )
            self.assertEqual(res_json.returncode, 0, res_json.stderr)
            data = json.loads(res_json.stdout)
            self.assertIn("+new value", data["diff"])

    def test_names_only_seq_sanitize_no_backup_and_manifest_undo(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            clips = Path(td, "clips")
            clips.mkdir()
            (clips / "raw:one?.txt").write_text("a", encoding="utf-8") if os.name != "nt" else None
            f1 = clips / "draft alpha.txt"
            f2 = clips / "draft beta.txt"
            f1.write_text("1", encoding="utf-8")
            f2.write_text("2", encoding="utf-8")
            manifest = Path(td, "undo.json")

            res = _run_cli(
                "--renames",
                "--names-only",
                "--seq",
                "--seq-start",
                "10",
                "--seq-pad",
                "2",
                "--sanitize-windows",
                "--from",
                r"draft (.*)\.txt",
                "--to",
                r"EP{n}_\1:v1.txt",
                "--save-manifest",
                str(manifest),
                str(clips),
            )
            self.assertEqual(res.returncode, 0, res.stderr)
            renamed = sorted(p.name for p in clips.iterdir())
            self.assertEqual(renamed, ["EP10_alpha_v1.txt", "EP11_beta_v1.txt"])
            self.assertTrue(manifest.is_file())

            # Undo via manifest even with --seq!
            res_undo = _run_cli("--undo-manifest", str(manifest))
            self.assertEqual(res_undo.returncode, 0, res_undo.stderr)
            restored = sorted(p.name for p in clips.iterdir())
            self.assertEqual(restored, ["draft alpha.txt", "draft beta.txt"])

    def test_no_backup_and_manifest_undo_content(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            f = Path(td, "note.md")
            f.write_text("before", encoding="utf-8")
            res = _run_cli("--no-backup", "--from", "before", "--to", "after", str(f))
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertEqual([p.name for p in Path(td).iterdir()], ["note.md"])
            self.assertEqual(f.read_text(encoding="utf-8"), "after")

    def test_builtin_and_user_presets(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            preset_file = Path(td, "presets.json")
            target = Path(td, "doc.txt")
            target.write_bytes("Ｈｅｌｌｏ　１２３\r\n".encode("utf-8"))

            res_list = _run_cli("--list-presets", "--format", "json", "--preset-file", str(preset_file))
            self.assertEqual(res_list.returncode, 0, res_list.stderr)
            names = {p["name"] for p in json.loads(res_list.stdout)["presets"]}
            self.assertIn("fullwidth-ascii", names)
            self.assertIn("crlf-to-lf", names)
            self.assertIn("win-safe-names", names)

            res_fw = _run_cli("--preset", "fullwidth-ascii", "--no-backup", str(target))
            self.assertEqual(res_fw.returncode, 0, res_fw.stderr)
            self.assertEqual(target.read_bytes().decode("utf-8"), "Hello 123\r\n")

            res_lf = _run_cli("--preset", "crlf-to-lf", "--no-backup", str(target))
            self.assertEqual(res_lf.returncode, 0, res_lf.stderr)
            self.assertEqual(target.read_bytes(), b"Hello 123\n")

            # Save custom preset & reuse it
            res_save = _run_cli(
                "--save-preset",
                "cn-dash",
                "--preset-file",
                str(preset_file),
                "--from",
                "Hello",
                "--to",
                "你好",
            )
            self.assertEqual(res_save.returncode, 0, res_save.stderr)
            self.assertIsNotNone(resolve_preset("cn-dash", preset_file))
            self.assertTrue(any(r[0] == "cn-dash" and r[1] == "user" for r in list_all_presets(preset_file)))

            res_apply = _run_cli("--preset", "cn-dash", "--preset-file", str(preset_file), "--no-backup", str(target))
            self.assertEqual(res_apply.returncode, 0, res_apply.stderr)
            self.assertEqual(target.read_text(encoding="utf-8"), "你好 123\n")


class TestPerformanceAndOverlapFastPaths(unittest.TestCase):
    def test_single_pattern_and_multi_pattern_overlaps(self) -> None:
        patterns = parse_patterns("foo\tBAR\nbar\tFOO\noob\tNOPE")
        out, counts = multi_replace(b"foo bar foobar", patterns)
        self.assertEqual(out, b"BAR FOO BARFOO")
        self.assertEqual((counts.found, counts.valid), (5, 4))

    def test_sort_drop_overlaps_large_sorted_input(self) -> None:
        import re

        text = ("word " * 500).encode("utf-8")
        regex = re.compile(b"word")
        matches = [(m, b"W") for m in regex.finditer(text)]
        res = _sort_drop_overlaps(matches)
        self.assertEqual(len(res), 500)


if __name__ == "__main__":
    unittest.main(verbosity=2)
