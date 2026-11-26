"""
lexer.py
Core Lexical Analyzer (Scanner) Engine for a C-like Programming Language.
Implements maximal-munch regular expression tokenization, line/column tracking,
symbol table construction with type & scope inference, lexical error recovery,
and summary statistics calculation.
"""

import re
from dataclasses import dataclass, asdict
from typing import List, Dict, Any, Optional


# C-like Reserved Keywords
C_KEYWORDS = {
    "auto", "break", "case", "char", "const", "continue", "default", "do",
    "double", "else", "enum", "extern", "float", "for", "goto", "if",
    "int", "long", "register", "return", "short", "signed", "sizeof", "static",
    "struct", "switch", "typedef", "union", "unsigned", "void", "volatile", "while",
    "bool", "true", "false", "main", "printf", "scanf", "include", "define"
}

# Data type keywords for symbol table type inference
TYPE_KEYWORDS = {
    "int", "float", "double", "char", "void", "long", "short", "bool", "unsigned", "signed"
}


@dataclass
class Token:
    token_number: int
    lexeme: str
    token_type: str
    line_number: int
    column_number: int

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class SymbolEntry:
    symbol_number: int
    identifier_name: str
    data_type: str
    first_occurrence: int
    occurrence_count: int
    scope: str

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class LexicalError:
    error_number: int
    error_description: str
    line_number: int
    column_number: int

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


class SmartLexicalAnalyzer:
    """
    Deterministic Maximal-Munch Lexical Analyzer for C-like Source Code.
    Tokenizes input into 15 distinct categories, builds a deduplicated symbol table,
    detects lexical errors without crashing, and computes comprehensive metrics.
    """

    # Ordered token specification: longest/highest-priority patterns appear first
    TOKEN_SPECIFICATION = [
        # 1. Unterminated Multi-line Comment (error pattern before valid multi-line comment)
        ("UNTERMINATED_COMMENT", r"/\*(?:(?!\*/)[\s\S])*\Z"),
        # 2. Multi-line Comment
        ("MULTI_LINE_COMMENT", r"/\*[\s\S]*?\*/"),
        # 3. Single-line Comment
        ("SINGLE_LINE_COMMENT", r"//[^\n]*"),
        # 4. Preprocessor Directive (treated as special symbol/directive or tokenized cleanly)
        ("PREPROCESSOR", r"#[a-zA-Z_][a-zA-Z0-9_]*"),
        # 5. String Literal (valid closed double-quoted string)
        ("STRING_LITERAL", r'"(?:\\.|[^"\\\n])*"'),
        # 6. Unterminated String Literal
        ("UNTERMINATED_STRING", r'"(?:\\.|[^"\\\n])*'),
        # 7. Character Literal (single character or escape sequence inside single quotes)
        ("CHARACTER_LITERAL", r"'(?:\\[ntr0\\'\"]|[^'\\\n])'"),
        # 8. Invalid / Unterminated Character Literal
        ("INVALID_CHAR_LITERAL", r"'[^'\n]*'?"),
        # 9. Malformed Numeric Constant (e.g., 123abc or 12.34.56)
        ("MALFORMED_NUMBER", r"\d+(?:\.\d+){2,}[a-zA-Z0-9_]*|\d+[a-zA-Z_][a-zA-Z0-9_]*"),
        # 10. Floating-Point Constant
        ("FLOATING_POINT_CONSTANT", r"\d+\.\d+(?:[eE][+-]?\d+)?|\.\d+(?:[eE][+-]?\d+)?"),
        # 11. Integer Constant
        ("INTEGER_CONSTANT", r"\d+"),
        # 12. Identifier or Keyword (resolved dynamically against C_KEYWORDS)
        ("ID_OR_KEYWORD", r"[a-zA-Z_][a-zA-Z0-9_]*"),
        # 13. Increment and Decrement Operators (must precede + and -)
        ("INC_DEC_OPERATOR", r"\+\+|--"),
        # 14. Relational Operators (multi-character before single-character < and >)
        ("RELATIONAL_OPERATOR", r"==|!=|<=|>="),
        # 15. Logical Operators (&&, ||, !)
        ("LOGICAL_OPERATOR", r"&&|\|\|"),
        # 16. Compound Assignment Operators (must precede = and arithmetic operators)
        ("ASSIGNMENT_OPERATOR", r"\+=|-=|\*=|/=|%="),
        # 17. Arithmetic Operators
        ("ARITHMETIC_OPERATOR", r"[+\-*/%]"),
        # 18. Remaining Single-Character Relational Operators
        ("RELATIONAL_SINGLE", r"[<>]"),
        # 19. Simple Assignment Operator
        ("ASSIGNMENT_SINGLE", r"="),
        # 20. Logical NOT Operator
        ("LOGICAL_SINGLE", r"!"),
        # 21. Separators (delimiters)
        ("SEPARATOR", r"[;,(){}\[\]]"),
        # 22. Special Symbols
        ("SPECIAL_SYMBOL", r"[:?.&|^~]"),
        # 23. Newline (tracked for line/column numbers, not emitted as token)
        ("NEWLINE", r"\n"),
        # 24. Whitespace (spaces, tabs, carriage returns)
        ("WHITESPACE", r"[ \t\r]+"),
        # 25. Catch-all Invalid Character
        ("MISMATCH", r"."),
    ]

    def __init__(self) -> None:
        parts = [f"(?P<{name}>{pattern})" for name, pattern in self.TOKEN_SPECIFICATION]
        self.master_regex = re.compile("|".join(parts))

    def analyze(self, source_code: str) -> Dict[str, Any]:
        """
        Perform complete lexical analysis on the supplied C-like source code.
        Returns a structured dictionary containing tokens, symbol_table,
        lexical_errors, and statistics.
        """
        if source_code is None:
            source_code = ""

        tokens: List[Token] = []
        lexical_errors: List[LexicalError] = []
        symbol_map: Dict[str, SymbolEntry] = {}

        line_num = 1
        line_start_idx = 0
        token_counter = 0
        error_counter = 0
        symbol_counter = 0

        # State tracking for symbol table type & scope inference
        current_declared_type: Optional[str] = None
        brace_depth = 0
        current_function_scope = "global"
        last_identifier: Optional[str] = None

        for match in self.master_regex.finditer(source_code):
            kind = match.lastgroup
            lexeme = match.group()
            start_pos = match.start()
            col_num = (start_pos - line_start_idx) + 1

            if kind == "NEWLINE":
                line_num += 1
                line_start_idx = match.end()
                continue

            if kind == "WHITESPACE":
                continue

            # Error Categories
            if kind == "UNTERMINATED_COMMENT":
                error_counter += 1
                lexical_errors.append(
                    LexicalError(
                        error_number=error_counter,
                        error_description="Unterminated multi-line comment (missing closing '*/')",
                        line_number=line_num,
                        column_number=col_num,
                    )
                )
                line_num += lexeme.count("\n")
                if "\n" in lexeme:
                    line_start_idx = match.start() + lexeme.rfind("\n") + 1
                continue

            if kind == "UNTERMINATED_STRING":
                error_counter += 1
                lexical_errors.append(
                    LexicalError(
                        error_number=error_counter,
                        error_description=f"Unterminated string literal: {lexeme}",
                        line_number=line_num,
                        column_number=col_num,
                    )
                )
                continue

            if kind == "INVALID_CHAR_LITERAL":
                error_counter += 1
                desc = (
                    f"Unterminated character literal: {lexeme}"
                    if not lexeme.endswith("'") or len(lexeme) == 1
                    else f"Invalid or multi-character literal: {lexeme}"
                )
                lexical_errors.append(
                    LexicalError(
                        error_number=error_counter,
                        error_description=desc,
                        line_number=line_num,
                        column_number=col_num,
                    )
                )
                continue

            if kind == "MALFORMED_NUMBER":
                error_counter += 1
                lexical_errors.append(
                    LexicalError(
                        error_number=error_counter,
                        error_description=f"Malformed numeric constant or invalid identifier starting with digit: '{lexeme}'",
                        line_number=line_num,
                        column_number=col_num,
                    )
                )
                continue

            if kind == "MISMATCH":
                error_counter += 1
                lexical_errors.append(
                    LexicalError(
                        error_number=error_counter,
                        error_description=f"Invalid or unrecognized character: '{lexeme}' (ASCII {ord(lexeme)})",
                        line_number=line_num,
                        column_number=col_num,
                    )
                )
                continue

            # Valid Token Mapping
            token_type = self._normalize_token_type(kind, lexeme)
            token_counter += 1
            tokens.append(
                Token(
                    token_number=token_counter,
                    lexeme=lexeme,
                    token_type=token_type,
                    line_number=line_num,
                    column_number=col_num,
                )
            )

            # Scope and Type Tracking for Symbol Table
            if token_type == "Keyword":
                if lexeme in TYPE_KEYWORDS:
                    if current_declared_type in ("unsigned", "signed") and lexeme in ("int", "long", "short", "char"):
                        current_declared_type = f"{current_declared_type} {lexeme}"
                    else:
                        current_declared_type = lexeme
                elif lexeme in ("return", "if", "else", "while", "for", "switch", "case", "break", "continue"):
                    current_declared_type = None

            elif token_type == "Identifier":
                last_identifier = lexeme
                scope_label = "global" if brace_depth == 0 else f"local ({current_function_scope})"

                if lexeme not in symbol_map:
                    symbol_counter += 1
                    inferred_type = current_declared_type if current_declared_type else "inferred/untyped"
                    symbol_map[lexeme] = SymbolEntry(
                        symbol_number=symbol_counter,
                        identifier_name=lexeme,
                        data_type=inferred_type,
                        first_occurrence=line_num,
                        occurrence_count=1,
                        scope=scope_label,
                    )
                else:
                    entry = symbol_map[lexeme]
                    entry.occurrence_count += 1
                    if entry.data_type == "inferred/untyped" and current_declared_type:
                        entry.data_type = current_declared_type

            elif token_type == "Separator":
                if lexeme == ";":
                    current_declared_type = None
                elif lexeme == "(":
                    # Check if identifier precedes '(' at top level -> function definition/declaration
                    if brace_depth == 0 and last_identifier and last_identifier in symbol_map:
                        current_function_scope = last_identifier
                        entry = symbol_map[last_identifier]
                        if not entry.data_type.endswith("(function)"):
                            entry.data_type = f"{entry.data_type} (function)"
                elif lexeme == "{":
                    brace_depth += 1
                    current_declared_type = None
                elif lexeme == "}":
                    brace_depth = max(0, brace_depth - 1)
                    if brace_depth == 0:
                        current_function_scope = "global"
                    current_declared_type = None

            # Update line count for multi-line comments
            if kind == "MULTI_LINE_COMMENT" and "\n" in lexeme:
                line_num += lexeme.count("\n")
                line_start_idx = match.start() + lexeme.rfind("\n") + 1

        statistics = self._compute_statistics(tokens, symbol_map, lexical_errors)

        return {
            "tokens": [t.to_dict() for t in tokens],
            "symbol_table": [s.to_dict() for s in symbol_map.values()],
            "lexical_errors": [e.to_dict() for e in lexical_errors],
            "statistics": statistics,
        }

    @staticmethod
    def _normalize_token_type(kind: str, lexeme: str) -> str:
        """Map raw regex group names into the 15 canonical lexical token categories."""
        if kind == "ID_OR_KEYWORD":
            return "Keyword" if lexeme in C_KEYWORDS else "Identifier"
        mapping = {
            "INTEGER_CONSTANT": "Integer Constant",
            "FLOATING_POINT_CONSTANT": "Floating-Point Constant",
            "STRING_LITERAL": "String Literal",
            "CHARACTER_LITERAL": "Character Literal",
            "ARITHMETIC_OPERATOR": "Arithmetic Operator",
            "RELATIONAL_OPERATOR": "Relational Operator",
            "RELATIONAL_SINGLE": "Relational Operator",
            "LOGICAL_OPERATOR": "Logical Operator",
            "LOGICAL_SINGLE": "Logical Operator",
            "ASSIGNMENT_OPERATOR": "Assignment Operator",
            "ASSIGNMENT_SINGLE": "Assignment Operator",
            "INC_DEC_OPERATOR": "Increment/Decrement Operator",
            "SPECIAL_SYMBOL": "Special Symbol",
            "PREPROCESSOR": "Special Symbol",
            "SEPARATOR": "Separator",
            "SINGLE_LINE_COMMENT": "Single-Line Comment",
            "MULTI_LINE_COMMENT": "Multi-Line Comment",
        }
        return mapping.get(kind, "Special Symbol")

    @staticmethod
    def _compute_statistics(
        tokens: List[Token],
        symbol_map: Dict[str, SymbolEntry],
        lexical_errors: List[LexicalError],
    ) -> Dict[str, int]:
        """Calculate exact token, symbol, and error metrics from analysis results."""
        total_keywords = sum(1 for t in tokens if t.token_type == "Keyword")
        total_identifiers = sum(1 for t in tokens if t.token_type == "Identifier")
        total_constants = sum(
            1
            for t in tokens
            if t.token_type
            in (
                "Integer Constant",
                "Floating-Point Constant",
                "String Literal",
                "Character Literal",
            )
        )
        total_operators = sum(
            1
            for t in tokens
            if t.token_type
            in (
                "Arithmetic Operator",
                "Relational Operator",
                "Logical Operator",
                "Assignment Operator",
                "Increment/Decrement Operator",
            )
        )
        total_special_symbols = sum(
            1 for t in tokens if t.token_type in ("Special Symbol", "Separator")
        )
        total_comments = sum(
            1 for t in tokens if t.token_type in ("Single-Line Comment", "Multi-Line Comment")
        )

        return {
            "total_tokens": len(tokens),
            "total_keywords": total_keywords,
            "total_identifiers": total_identifiers,
            "unique_symbols": len(symbol_map),
            "total_constants": total_constants,
            "total_operators": total_operators,
            "total_special_symbols": total_special_symbols,
            "total_comments": total_comments,
            "total_lexical_errors": len(lexical_errors),
        }
