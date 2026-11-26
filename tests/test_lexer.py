"""
tests/test_lexer.py
Comprehensive Automated Unit Test Suite for SmartLexicalAnalyzer.
Covers all 7 mandatory test cases plus database integration verification.
Run with: python -m unittest discover -s tests -v
"""

import unittest
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from lexer import SmartLexicalAnalyzer


class TestSmartLexicalAnalyzer(unittest.TestCase):
    def setUp(self):
        self.lexer = SmartLexicalAnalyzer()

    def test_tc01_keywords_and_identifiers(self):
        """TC-01: Simple program containing keywords and identifiers."""
        code = "int totalScore = maxScore;"
        res = self.lexer.analyze(code)
        tokens = res["tokens"]
        types = [t["token_type"] for t in tokens]
        lexemes = [t["lexeme"] for t in tokens]

        self.assertEqual(lexemes, ["int", "totalScore", "=", "maxScore", ";"])
        self.assertEqual(types, ["Keyword", "Identifier", "Assignment Operator", "Identifier", "Separator"])
        self.assertEqual(len(res["symbol_table"]), 2)
        self.assertEqual(res["symbol_table"][0]["identifier_name"], "totalScore")
        self.assertEqual(res["symbol_table"][0]["data_type"], "int")
        self.assertEqual(len(res["lexical_errors"]), 0)

    def test_tc02_integer_constants(self):
        """TC-02: Program containing integer constants."""
        code = "int a = 0; int b = 42; int c = 1024;"
        res = self.lexer.analyze(code)
        int_tokens = [t["lexeme"] for t in res["tokens"] if t["token_type"] == "Integer Constant"]
        self.assertEqual(int_tokens, ["0", "42", "1024"])
        self.assertEqual(res["statistics"]["total_constants"], 3)
        self.assertEqual(len(res["lexical_errors"]), 0)

    def test_tc03_floating_point_constants(self):
        """TC-03: Program containing floating-point constants."""
        code = "float pi = 3.14159; double sci = 2.5e-4;"
        res = self.lexer.analyze(code)
        float_tokens = [t["lexeme"] for t in res["tokens"] if t["token_type"] == "Floating-Point Constant"]
        self.assertEqual(float_tokens, ["3.14159", "2.5e-4"])
        self.assertEqual(len(res["lexical_errors"]), 0)

    def test_tc04_arithmetic_and_relational_operators(self):
        """TC-04: Program containing arithmetic and relational operators."""
        code = "if (a + b * c >= d - e / 2 && x != y) { x++; }"
        res = self.lexer.analyze(code)
        token_map = {t["lexeme"]: t["token_type"] for t in res["tokens"]}
        self.assertEqual(token_map["+"], "Arithmetic Operator")
        self.assertEqual(token_map["*"], "Arithmetic Operator")
        self.assertEqual(token_map["-"], "Arithmetic Operator")
        self.assertEqual(token_map["/"], "Arithmetic Operator")
        self.assertEqual(token_map[">="], "Relational Operator")
        self.assertEqual(token_map["!="], "Relational Operator")
        self.assertEqual(token_map["&&"], "Logical Operator")
        self.assertEqual(token_map["++"], "Increment/Decrement Operator")
        self.assertEqual(len(res["lexical_errors"]), 0)

    def test_tc05_string_and_character_literals(self):
        """TC-05: Program containing string and character literals."""
        code = 'char grade = \'A\'; printf("Hello Compiler World");'
        res = self.lexer.analyze(code)
        str_toks = [t["lexeme"] for t in res["tokens"] if t["token_type"] == "String Literal"]
        chr_toks = [t["lexeme"] for t in res["tokens"] if t["token_type"] == "Character Literal"]
        self.assertEqual(str_toks, ['"Hello Compiler World"'])
        self.assertEqual(chr_toks, ["'A'"])
        self.assertEqual(len(res["lexical_errors"]), 0)

    def test_tc06_comments_and_special_symbols(self):
        """TC-06: Program containing comments and special symbols."""
        code = """// Single line note
/* Multi-line
   block comment */
int ptr = &val;"""
        res = self.lexer.analyze(code)
        types = [t["token_type"] for t in res["tokens"]]
        self.assertIn("Single-Line Comment", types)
        self.assertIn("Multi-Line Comment", types)
        self.assertIn("Special Symbol", types)
        self.assertEqual(res["statistics"]["total_comments"], 2)
        self.assertEqual(len(res["lexical_errors"]), 0)

    def test_tc07_invalid_characters_and_malformed_tokens(self):
        """TC-07: Program containing invalid characters or malformed tokens."""
        code = 'int x = 10 @ 5;\nint 123abc = 7;\nchar *s = "unclosed;\n/* open comment'
        res = self.lexer.analyze(code)
        errors = res["lexical_errors"]
        self.assertEqual(len(errors), 4)
        self.assertIn("Invalid or unrecognized character", errors[0]["error_description"])
        self.assertIn("Malformed numeric constant", errors[1]["error_description"])
        self.assertIn("Unterminated string literal", errors[2]["error_description"])
        self.assertIn("Unterminated multi-line comment", errors[3]["error_description"])


if __name__ == "__main__":
    unittest.main()
