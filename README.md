# Smart Lexical Analyzer and Token Management System

**Subject:** Compiler Design (Subject Code: `5CS221PC`)  
**Project Type:** TEC Mini Project / Programming Assignment  
**Institution:** Department of Computer Science & Engineering, Shri Sant Gajanan Maharaj College of Engineering, Shegaon – 444 203  
**Academic Session:** Autumn/Winter 2026–2027  

---

## 1. Project Description
The **Smart Lexical Analyzer and Token Management System** is a full-stack web application developed in Python (Flask) and PostgreSQL that implements the first phase of a compiler—**Lexical Analysis (Scanning)**. Users write or load C-like source code into an interactive web editor, execute lexical analysis, inspect categorized tokens with exact line and column coordinates, view an automatically constructed deduplicated Symbol Table with inferred data types and scopes, diagnose lexical errors gracefully without application crashes, and persist every analysis session inside a normalized PostgreSQL relational database (`lexical_analyzer_db`).

## 2. Project Objectives
- Implement a deterministic maximal-munch lexical analyzer in Python capable of recognizing 15 canonical token categories.
- Separate reserved C keywords from user-defined identifiers and resolve multi-character operator ambiguities (`++`, `==`, `!=`, `<=`, `>=`, `&&`, `||`, `+=`, etc.).
- Construct a deduplicated Symbol Table tracking identifier names, inferred data types, first occurrence line numbers, total occurrence counts, and lexical scopes.
- Detect and report lexical errors (unterminated string literals, unterminated character literals, unterminated multi-line comments, malformed numeric identifiers, and invalid characters) with exact line and column diagnostics.
- Integrate PostgreSQL using `psycopg2` to persist and retrieve analysis history, tokens, symbol table records, and lexical errors.

## 3. Key Features
- **Modern Web Dashboard:** Responsive Bootstrap 5 UI with line-numbered dark code editor, live token filtering, sample program loader, and statistic summary cards.
- **15 Token Categories:** Keywords, Identifiers, Integer Constants, Floating-Point Constants, String Literals, Character Literals, Arithmetic Operators, Relational Operators, Logical Operators, Assignment Operators, Increment/Decrement Operators, Special Symbols, Separators, Single-Line Comments, and Multi-Line Comments.
- **Symbol Table Management:** Tracks unique identifiers, inferred types (`int`, `float`, `char`, `double`, function signatures), first line, frequency count, and scope (`global` vs. `local (function)`).
- **PostgreSQL Persistence:** 4 normalized tables (`analysis_history`, `tokens`, `symbol_table`, `lexical_errors`) with primary keys, foreign keys (`ON DELETE CASCADE`), parameterized SQL queries, and transaction safety.

## 4. Technology Stack
- **Programming Language:** Python 3.10+
- **Backend Framework:** Flask 3.0.3
- **Frontend Technologies:** HTML5, CSS3, Bootstrap 5.3, Vanilla JavaScript (ES6+)
- **Database:** PostgreSQL 15+
- **Database Driver:** Psycopg2 (`psycopg2-binary`)
- **Platform & IDE:** Windows 10/11, Visual Studio Code

## 5. System Architecture
```
[Web Browser (HTML5 / CSS3 / Bootstrap 5 / JS)]
                     │  HTTP POST /api/analyze (JSON)
                     ▼
          [Flask Web Server (app.py)]
             ├──► [SmartLexicalAnalyzer (lexer.py)]
             │       ├── Regex Maximal-Munch Scanner
             │       ├── Symbol Table Builder
             │       └── Lexical Error Detector
             └──► [DatabaseManager (database.py / psycopg2)]
                     └──► [PostgreSQL: lexical_analyzer_db]
                            ├── analysis_history
                            ├── tokens
                            ├── symbol_table
                            └── lexical_errors
```

## 6. Folder Structure
```
Smart_Lexical_Analyzer/
├── app.py                  # Flask application routes & REST endpoints
├── lexer.py                # Lexical analyzer engine, symbol table & error detector
├── database.py             # Psycopg2 PostgreSQL connection & CRUD manager
├── config.py               # Environment variable configuration loader
├── schema.sql              # PostgreSQL DDL schema (4 relational tables + indexes)
├── requirements.txt        # Python package dependencies
├── .env.example            # Template for PostgreSQL credentials
├── .gitignore              # Git exclusion rules
├── README.md               # Project documentation
├── templates/              # Jinja2 HTML templates (base, index, history, result)
├── static/                 # Custom CSS and frontend JavaScript
├── sample_programs/        # Built-in C sample source files (sample1.c - sample3.c)
├── tests/                  # Automated unit test suite (test_lexer.py)
├── screenshots/            # Application execution screenshots
└── docs/                   # Academic report & installation documentation
```

## 7. PostgreSQL Installation & Database Setup
1. **Install PostgreSQL:** Download and install PostgreSQL for Windows from [https://www.postgresql.org/download/windows/](https://www.postgresql.org/download/windows/). Remember the password set for the `postgres` superuser.
2. **Create the Database:** Open **SQL Shell (psql)** or pgAdmin and execute:
   ```sql
   CREATE DATABASE lexical_analyzer_db;
   ```
3. **Configure Environment Variables:** Copy `.env.example` to `.env` and update `DB_PASSWORD`:
   ```powershell
   Copy-Item .env.example .env
   ```
   Edit `.env`:
   ```env
   DB_HOST=localhost
   DB_PORT=5432
   DB_NAME=lexical_analyzer_db
   DB_USER=postgres
   DB_PASSWORD=your_actual_postgres_password
   ```
4. **Schema Initialization:** Tables are created automatically when `app.py` starts, or manually via:
   ```powershell
   psql -U postgres -d lexical_analyzer_db -f schema.sql
   ```

## 8. Python Dependency Installation & Execution (Windows PowerShell)
```powershell
# 1. Navigate to the project folder
cd Smart_Lexical_Analyzer

# 2. Create and activate a virtual environment
python -m venv venv
.env\Scripts\Activate.ps1

# 3. Install required packages
pip install -r requirements.txt

# 4. Run the Flask server
python app.py
```
Open your browser and navigate to: **`http://127.0.0.1:5000`**

## 9. Running Automated Tests
Execute the 7 unit test cases verifying keywords, identifiers, constants, operators, literals, comments, and lexical error detection:
```powershell
python -m unittest discover -s tests -v
```

## 10. GitHub Upload Commands
```bash
git init
git add .
git commit -m "Initial commit - Smart Lexical Analyzer and Token Management System"
git branch -M main
git remote add origin YOUR_GITHUB_REPOSITORY_URL
git push -u origin main
```

## 11. Screenshots
Place captured screenshots inside the `screenshots/` directory:
- `01_dashboard.png` – Main Analyzer Dashboard
- `02_token_table.png` – Token Classification Table & Statistics
- `03_symbol_table.png` – Symbol Table with Inferred Types & Scopes
- `04_lexical_errors.png` – Lexical Error Detection Output
- `05_analysis_history.png` – PostgreSQL Analysis History & Saved Inspection
- `06_postgresql_records.png` – pgAdmin / psql Table Verification

## 12. Future Scope
- **Syntax Analysis (Parser):** Construct a Recursive Descent or LALR(1) parser to build Abstract Syntax Trees (AST).
- **Semantic Analysis:** Add type-checking rules, scope resolution across nested blocks, and undeclared variable checks.
- **Intermediate Code Generation:** Generate Three-Address Code (TAC) from validated AST nodes.
- **Multi-Language Support:** Extend token specifications to support Python, Java, and Rust grammars.
