"""
database.py
PostgreSQL Database Connectivity & Persistence Layer using Psycopg2.
Handles connection management, automatic schema creation, transactional insertion
of analysis results (analysis_history, tokens, symbol_table, lexical_errors),
and retrieval of historical records.
"""

import os
import logging
from typing import Dict, Any, List, Optional, Tuple
import psycopg2
from psycopg2.extras import RealDictCursor, execute_values
from config import Config

logger = logging.getLogger(__name__)


class DatabaseManager:
    """Manages PostgreSQL operations for the Smart Lexical Analyzer."""

    def __init__(self) -> None:
        self.db_params = Config.get_db_params()

    def get_connection(self):
        """Establish and return a new PostgreSQL connection."""
        return psycopg2.connect(**self.db_params)

    def test_connection(self) -> Tuple[bool, str]:
        """Verify whether PostgreSQL is reachable with current credentials."""
        try:
            with self.get_connection() as conn:
                with conn.cursor() as cur:
                    cur.execute("SELECT version();")
                    version = cur.fetchone()[0]
            return True, f"Connected to PostgreSQL ({version.split(',')[0]})"
        except psycopg2.Error as exc:
            logger.error("PostgreSQL connection test failed: %s", exc)
            return False, f"PostgreSQL connection failed: {exc}"

    def initialize_database(self) -> Tuple[bool, str]:
        """
        Execute schema.sql to create required tables and indexes automatically
        if they do not already exist.
        """
        schema_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "schema.sql")
        try:
            with open(schema_path, "r", encoding="utf-8") as f:
                schema_sql = f.read()

            with self.get_connection() as conn:
                with conn.cursor() as cur:
                    cur.execute(schema_sql)
                conn.commit()
            return True, "PostgreSQL tables verified/initialized successfully."
        except (OSError, psycopg2.Error) as exc:
            logger.error("Database initialization failed: %s", exc)
            return False, f"Database initialization error: {exc}"

    def save_analysis(self, source_code: str, analysis_result: Dict[str, Any]) -> int:
        """
        Persist a complete lexical analysis session inside a single atomic transaction.
        Inserts into analysis_history, tokens, symbol_table, and lexical_errors.
        Returns the newly generated analysis_id.
        """
        stats = analysis_result["statistics"]
        tokens = analysis_result["tokens"]
        symbols = analysis_result["symbol_table"]
        errors = analysis_result["lexical_errors"]

        conn = None
        try:
            conn = self.get_connection()
            with conn:
                with conn.cursor() as cur:
                    # 1. Insert master record into analysis_history
                    insert_history_sql = """
                        INSERT INTO analysis_history (
                            source_code, total_tokens, total_errors,
                            total_keywords, total_identifiers, total_constants,
                            total_operators, total_special_symbols, total_comments
                        )
                        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                        RETURNING analysis_id;
                    """
                    cur.execute(
                        insert_history_sql,
                        (
                            source_code,
                            stats["total_tokens"],
                            stats["total_lexical_errors"],
                            stats["total_keywords"],
                            stats["total_identifiers"],
                            stats["total_constants"],
                            stats["total_operators"],
                            stats["total_special_symbols"],
                            stats["total_comments"],
                        ),
                    )
                    analysis_id = cur.fetchone()[0]

                    # 2. Batch insert tokens
                    if tokens:
                        token_rows = [
                            (
                                analysis_id,
                                t["token_number"],
                                t["lexeme"],
                                t["token_type"],
                                t["line_number"],
                                t["column_number"],
                            )
                            for t in tokens
                        ]
                        execute_values(
                            cur,
                            """
                            INSERT INTO tokens (
                                analysis_id, token_number, lexeme, token_type, line_number, column_number
                            ) VALUES %s;
                            """,
                            token_rows,
                        )

                    # 3. Batch insert symbol table entries
                    if symbols:
                        symbol_rows = [
                            (
                                analysis_id,
                                s["symbol_number"],
                                s["identifier_name"],
                                s["data_type"],
                                s["first_occurrence"],
                                s["occurrence_count"],
                                s["scope"],
                            )
                            for s in symbols
                        ]
                        execute_values(
                            cur,
                            """
                            INSERT INTO symbol_table (
                                analysis_id, symbol_number, identifier_name, data_type,
                                first_occurrence, occurrence_count, scope
                            ) VALUES %s;
                            """,
                            symbol_rows,
                        )

                    # 4. Batch insert lexical errors
                    if errors:
                        error_rows = [
                            (
                                analysis_id,
                                e["error_number"],
                                e["error_description"],
                                e["line_number"],
                                e["column_number"],
                            )
                            for e in errors
                        ]
                        execute_values(
                            cur,
                            """
                            INSERT INTO lexical_errors (
                                analysis_id, error_number, error_description, line_number, column_number
                            ) VALUES %s;
                            """,
                            error_rows,
                        )

            return analysis_id
        except psycopg2.Error as exc:
            if conn:
                conn.rollback()
            logger.error("Failed to save analysis to PostgreSQL: %s", exc)
            raise
        finally:
            if conn:
                conn.close()

    def get_all_history(self, limit: int = 50) -> List[Dict[str, Any]]:
        """Retrieve recent lexical analysis sessions ordered by newest first."""
        query = """
            SELECT
                analysis_id,
                LEFT(source_code, 120) AS code_preview,
                LENGTH(source_code) AS code_length,
                total_tokens,
                total_errors,
                total_keywords,
                total_identifiers,
                analysis_date
            FROM analysis_history
            ORDER BY analysis_id DESC
            LIMIT %s;
        """
        with self.get_connection() as conn:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute(query, (limit,))
                return [dict(row) for row in cur.fetchall()]

    def get_analysis_by_id(self, analysis_id: int) -> Optional[Dict[str, Any]]:
        """Retrieve complete details (metadata, tokens, symbol table, errors) for an analysis_id."""
        with self.get_connection() as conn:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute(
                    "SELECT * FROM analysis_history WHERE analysis_id = %s;",
                    (analysis_id,),
                )
                header = cur.fetchone()
                if not header:
                    return None

                cur.execute(
                    """
                    SELECT token_id, token_number, lexeme, token_type, line_number, column_number
                    FROM tokens
                    WHERE analysis_id = %s
                    ORDER BY token_number ASC;
                    """,
                    (analysis_id,),
                )
                tokens = [dict(row) for row in cur.fetchall()]

                cur.execute(
                    """
                    SELECT symbol_id, symbol_number, identifier_name, data_type,
                           first_occurrence, occurrence_count, scope
                    FROM symbol_table
                    WHERE analysis_id = %s
                    ORDER BY symbol_number ASC;
                    """,
                    (analysis_id,),
                )
                symbol_table = [dict(row) for row in cur.fetchall()]

                cur.execute(
                    """
                    SELECT error_id, error_number, error_description, line_number, column_number
                    FROM lexical_errors
                    WHERE analysis_id = %s
                    ORDER BY error_number ASC;
                    """,
                    (analysis_id,),
                )
                lexical_errors = [dict(row) for row in cur.fetchall()]

        header_dict = dict(header)
        statistics = {
            "total_tokens": header_dict["total_tokens"],
            "total_keywords": header_dict["total_keywords"],
            "total_identifiers": header_dict["total_identifiers"],
            "unique_symbols": len(symbol_table),
            "total_constants": header_dict["total_constants"],
            "total_operators": header_dict["total_operators"],
            "total_special_symbols": header_dict["total_special_symbols"],
            "total_comments": header_dict["total_comments"],
            "total_lexical_errors": header_dict["total_errors"],
        }

        return {
            "analysis": header_dict,
            "tokens": tokens,
            "symbol_table": symbol_table,
            "lexical_errors": lexical_errors,
            "statistics": statistics,
        }

    def delete_analysis(self, analysis_id: int) -> bool:
        """Delete an analysis record and cascade delete child rows."""
        with self.get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "DELETE FROM analysis_history WHERE analysis_id = %s;",
                    (analysis_id,),
                )
                deleted = cur.rowcount > 0
            conn.commit()
        return deleted
