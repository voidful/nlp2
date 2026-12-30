from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from nlp2 import (read_csv, read_csv_chunk, read_dir_files_into_lines, read_files_into_lines,
                  split_lines_by_punc, write_csv)


class TestTextCsv(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.dest = self.root / "語料.csv"

    def test_no_model_dependencies(self):
        code = "import sys, nlp2; assert 'torch' not in sys.modules; print('ok')"
        self.assertEqual(subprocess.check_output([sys.executable, "-S", "-c", code],
                         cwd=Path(__file__).resolve().parents[2]).strip(), b"ok")

    def test_introductory_delimiters_preserve_numbers(self):
        text = ["龘同學，Hello。", "Meet me at 3 pm! Walk 3.5 km.", "7/8。A-B？"]
        sentences = split_lines_by_punc(text, max_len=None, separators="，。！？")
        write_csv(sentences, self.dest)
        self.assertEqual(read_csv(self.dest), [["龘同學"], ["Hello"], ["Meet me at 3 pm"],
                                               ["Walk 3.5 km."], ["7/8"], ["A-B"]])

    def test_file_sentences(self):
        src = self.root / "input.txt"
        src.write_text(" 龘同學，Hello。\n\nMeet me at 3 pm!\n", encoding="utf-8")
        (self.root / "subfolder").mkdir()
        lines = read_files_into_lines(src)
        self.assertEqual(read_dir_files_into_lines(self.root), lines)
        result = split_lines_by_punc(lines)
        self.assertEqual(result, ["龘同學", "Hello", "Meet me at 3 pm"])
        self.assertEqual(split_lines_by_punc("\n".join(lines)), result)
        self.assertEqual(split_lines_by_punc("長" * 60, max_len=None), ["長" * 60])
        write_csv(iter(result), self.dest)
        self.assertEqual(read_csv(self.dest), [[x] for x in result])

    def test_round_trip_chunks(self):
        rows = [["", "abc"], ["問", "答"], ['a,"b"|c'], ["\r\nx"], [""]]
        write_csv(rows, self.dest, delimiter="|")
        chunks = list(read_csv_chunk(self.dest, delimiter="|", chunksize=2))
        self.assertEqual(chunks, [rows[:2], rows[2:4], rows[4:]])
        self.assertEqual(read_csv(self.dest, delimiter="|"), rows)

    def test_empty_and_invalid_chunks(self):
        write_csv([], self.dest)
        self.assertEqual(list(read_csv_chunk(self.dest)), [])
        with self.assertRaises(ValueError):
            list(read_csv_chunk(self.dest, chunksize=0))

    def test_bom_before_a_quoted_field(self):
        self.dest.write_bytes('\ufeff"龘,同學",001\r\n他,\ufeff她\r\n'.encode('utf-8'))
        rows = [['龘,同學', '001'], ['他', '\ufeff她']]
        self.assertEqual(read_csv(self.dest), rows)
        self.assertEqual(list(read_csv_chunk(self.dest, chunksize=1)), [[r] for r in rows])

    def test_raw_leading_character_and_export_signature(self):
        rows = [['\ufeff保留', '測試']]
        write_csv(rows, self.dest)
        self.assertEqual(read_csv(self.dest, encoding='utf-8'), rows)
        self.assertEqual(list(read_csv_chunk(self.dest, encoding='utf-8')), [rows])
        write_csv(rows, self.dest, encoding='utf-8-sig')
        self.assertEqual(self.dest.read_bytes(), '\ufeff\ufeff保留,測試\r\n'.encode('utf-8'))
        self.assertEqual(read_csv(self.dest), rows)

    def test_infer_delimiter_from_logical_records(self):
        for sep in ',;\t|':
            with self.subTest(sep=sep):
                rows = [['前段\r\n後段' + sep + '2', 'NA'], ['00007', ''], ['"引號"', '  空白  ']]
                write_csv(rows, self.dest, delimiter=sep, encoding='utf-8-sig')
                self.assertEqual(read_csv(self.dest, None), rows)
                self.assertEqual(list(read_csv_chunk(self.dest, None, 2)), [rows[:2], rows[2:]])

    def test_infer_single_column_and_empty_input(self):
        for rows in [[], [['Two words']], [['只有一句話']], [['"中文"']], [['欄位;換行\n下一段']]]:
            with self.subTest(rows=rows):
                write_csv(rows, self.dest, encoding='utf-8-sig')
                self.assertEqual(read_csv(self.dest, None), rows)

    def test_infer_uses_multiple_records_and_preserves_long_fields(self):
        # A complete second record distinguishes separators in the header.
        rows = [['last,first', '說明'], ['plain', 'hello'], ['title', '含\n換行' * 5000]]
        write_csv(rows, self.dest, delimiter=';')
        self.assertEqual(read_csv(self.dest, None), rows)

    def test_explicit_uncommon_delimiter(self):
        rows = [['a', 'b,c'], ['d', 'e']]
        write_csv(rows, self.dest, delimiter='^')
        self.assertEqual(read_csv(self.dest, '^'), rows)

    def test_literal_separators(self):
        text = "李老師。U.S.A.！金額3.14元？A/B-123"
        self.assertEqual(split_lines_by_punc(text, separators="。！？"),
                         ["李老師", "U.S.A.", "金額3.14元", "A/B-123"])
        self.assertEqual(split_lines_by_punc(["abc]-|x", "3.14"], separators="]-|"),
                         ["abc", "x", "3.14"])
        self.assertEqual(split_lines_by_punc("3.14\nU.S.A.", separators=""), ["3.14", "U.S.A."])
        self.assertEqual(split_lines_by_punc("3.14"), ["3", "14"])
        with self.assertRaises(TypeError):
            split_lines_by_punc(text, separators=123)

    def test_json_round_trip(self):
        from nlp2 import read_json, write_json

        record = {"sent": '他說 "hi"', "id": "007"}
        path = self.root / "sample.json"
        self.assertEqual(write_json(record, path), path)
        self.assertEqual(read_json(path), record)
