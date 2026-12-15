from __future__ import annotations

import asyncio
from contextlib import redirect_stdout
from dataclasses import replace
import io
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from agents import session, tools, ui


class PlatformCompatibilityTests(unittest.TestCase):
    def test_windows_versions_compare_path_and_descriptor_metadata(self):
        for birthtime in ({}, {"st_birthtime_ns": 100}):
            path_stat = SimpleNamespace(st_dev=1, st_ino=2, st_size=3,
                                        st_mtime_ns=200, st_ctime_ns=100, **birthtime)
            descriptor_stat = SimpleNamespace(**{**vars(path_stat), "st_ctime_ns": 300})
            with self.subTest(birthtime=birthtime), patch.object(tools, "os", SimpleNamespace(name="nt")):
                observed = tools.FileVersion.from_stat(path_stat)
                self.assertEqual(observed, tools.FileVersion.from_stat(descriptor_stat))
                self.assertNotEqual(observed, replace(observed, modified_ns=201))
                self.assertNotEqual(observed, replace(observed, inode=4))

    def test_posix_versions_keep_metadata_change_detection(self):
        before = SimpleNamespace(st_dev=1, st_ino=2, st_size=3,
                                 st_mtime_ns=200, st_ctime_ns=100)
        after = SimpleNamespace(**{**vars(before), "st_ctime_ns": 300})
        with patch.object(tools, "os", SimpleNamespace(name="posix")):
            self.assertNotEqual(tools.FileVersion.from_stat(before), tools.FileVersion.from_stat(after))

    def test_terminal_output_survives_a_legacy_encoding(self):
        buffer = io.BytesIO()
        with io.TextIOWrapper(buffer, encoding="cp1252") as stream:
            with redirect_stdout(stream):
                ui.print_assistant_text("中文回复")
                ui._safe_stdout_write("⠋ 正在执行")
                ui.print_tool_call("write_file", {"file_path": "中文.txt", "content": "内容"})
            stream.flush()
            output = buffer.getvalue().decode("cp1252")
        self.assertIn("write_file", output)
        self.assertIn(r"\u4e2d", output)

    def test_terminal_output_preserves_unicode_in_utf8_and_redirects(self):
        stream = io.StringIO()
        with redirect_stdout(stream):
            ui.print_assistant_text("中文回复")
            ui.print_tool_call("write_file", {"file_path": "中文.txt", "content": "内容"})
        self.assertIn("中文回复", stream.getvalue())
        self.assertIn("中文.txt", stream.getvalue())

    def test_sessions_are_loaded_as_utf8_in_a_legacy_locale(self):
        original_read = Path.read_text

        def legacy_read(path, encoding=None, errors=None):
            return original_read(path, encoding=encoding or "cp1252", errors=errors)

        with tempfile.TemporaryDirectory() as directory, \
                patch.object(session, "SESSION_DIR", Path(directory)):
            data = {"metadata": {"id": "unicode", "cwd": directory, "title": "中文会话"},
                    "openaiMessages": [{"role": "user", "content": "保留中文"}]}
            session.save_session("unicode", data)
            with patch.object(Path, "read_text", legacy_read):
                loaded = session.load_session("unicode")
                self.assertIsNotNone(loaded)
                self.assertEqual(loaded["metadata"]["title"], "中文会话")
                self.assertEqual(loaded["openaiMessages"], data["openaiMessages"])
                self.assertEqual(session.list_sessions()[0]["title"], "中文会话")

    def test_edits_preserve_utf8_content_in_a_legacy_locale(self):
        original_read = Path.read_text

        def legacy_read(path, encoding=None, errors=None):
            return original_read(path, encoding=encoding or "cp1252", errors=errors)

        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "unicode.txt"
            path.write_text('title = “中文”\n', encoding="utf-8")
            state = {}
            asyncio.run(tools.execute_tool("read_file", {"file_path": str(path)}, state))
            with patch.object(Path, "read_text", legacy_read):
                result = asyncio.run(tools.execute_tool("edit_file", {
                    "file_path": str(path), "old_string": '"中文"', "new_string": '"保留中文"',
                }, state))
            self.assertTrue(result.startswith("Successfully"), result)
            self.assertEqual(path.read_text(encoding="utf-8"), 'title = "保留中文"\n')


if __name__ == "__main__":
    unittest.main()
