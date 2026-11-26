-- ============================================================================
-- PostgreSQL Database Schema: Smart Lexical Analyzer and Token Management System
-- Subject: Compiler Design (5CS221PC) - TEC Mini Project
-- Database Name: lexical_analyzer_db
-- ============================================================================

-- Create database (run separately as superuser if not already created):
-- CREATE DATABASE lexical_analyzer_db;

-- 1. Analysis History Table (Parent Entity)
CREATE TABLE IF NOT EXISTS analysis_history (
    analysis_id SERIAL PRIMARY KEY,
    source_code TEXT NOT NULL,
    total_tokens INTEGER NOT NULL DEFAULT 0,
    total_errors INTEGER NOT NULL DEFAULT 0,
    total_keywords INTEGER NOT NULL DEFAULT 0,
    total_identifiers INTEGER NOT NULL DEFAULT 0,
    total_constants INTEGER NOT NULL DEFAULT 0,
    total_operators INTEGER NOT NULL DEFAULT 0,
    total_special_symbols INTEGER NOT NULL DEFAULT 0,
    total_comments INTEGER NOT NULL DEFAULT 0,
    analysis_date TIMESTAMP WITHOUT TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- 2. Tokens Table (Child of analysis_history)
CREATE TABLE IF NOT EXISTS tokens (
    token_id SERIAL PRIMARY KEY,
    analysis_id INTEGER NOT NULL,
    token_number INTEGER NOT NULL,
    lexeme TEXT NOT NULL,
    token_type VARCHAR(50) NOT NULL,
    line_number INTEGER NOT NULL,
    column_number INTEGER NOT NULL,
    CONSTRAINT fk_tokens_analysis
        FOREIGN KEY (analysis_id)
        REFERENCES analysis_history (analysis_id)
        ON DELETE CASCADE
);

-- 3. Symbol Table (Child of analysis_history)
CREATE TABLE IF NOT EXISTS symbol_table (
    symbol_id SERIAL PRIMARY KEY,
    analysis_id INTEGER NOT NULL,
    symbol_number INTEGER NOT NULL,
    identifier_name VARCHAR(128) NOT NULL,
    data_type VARCHAR(50) NOT NULL DEFAULT 'unknown',
    first_occurrence INTEGER NOT NULL,
    occurrence_count INTEGER NOT NULL DEFAULT 1,
    scope VARCHAR(64) NOT NULL DEFAULT 'global',
    CONSTRAINT fk_symbol_analysis
        FOREIGN KEY (analysis_id)
        REFERENCES analysis_history (analysis_id)
        ON DELETE CASCADE
);

-- 4. Lexical Errors Table (Child of analysis_history)
CREATE TABLE IF NOT EXISTS lexical_errors (
    error_id SERIAL PRIMARY KEY,
    analysis_id INTEGER NOT NULL,
    error_number INTEGER NOT NULL,
    error_description TEXT NOT NULL,
    line_number INTEGER NOT NULL,
    column_number INTEGER NOT NULL,
    CONSTRAINT fk_errors_analysis
        FOREIGN KEY (analysis_id)
        REFERENCES analysis_history (analysis_id)
        ON DELETE CASCADE
);

-- Performance Indexes on Foreign Keys
CREATE INDEX IF NOT EXISTS idx_tokens_analysis_id ON tokens (analysis_id);
CREATE INDEX IF NOT EXISTS idx_symbol_table_analysis_id ON symbol_table (analysis_id);
CREATE INDEX IF NOT EXISTS idx_lexical_errors_analysis_id ON lexical_errors (analysis_id);
