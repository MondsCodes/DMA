#!/usr/bin/env python3.11
"""
NL2SQL demo — college.sqlite  (OpenAI GPT backend)

Setup (one-time):
  1. Get an API key at https://platform.openai.com/api-keys
  2. Copy .env.example → .env and paste your key
  3. python3.11 setup_college_db.py
  4. python3.11 nl2sql_demo.py
"""
import os, sqlite3

# ── Load .env if present (before importing openai) ───────────────────────────
_env_path = os.path.join(os.path.dirname(__file__), '.env')
if os.path.exists(_env_path):
    with open(_env_path) as _f:
        for _line in _f:
            _line = _line.strip()
            if _line and not _line.startswith('#') and '=' in _line:
                _k, _v = _line.split('=', 1)
                os.environ.setdefault(_k.strip(), _v.strip().strip('"').strip("'"))

from openai import OpenAI

DB_PATH = 'college.sqlite'
client: OpenAI = None   # initialised in __main__ after key check


# ── Core functions ─────────────────────────────────────────────────────────────

def get_schema(db_path: str) -> str:
    con  = sqlite3.connect(db_path)
    rows = con.execute(
        "SELECT sql FROM sqlite_master WHERE type='table'"
    ).fetchall()
    con.close()
    return '\n\n'.join(r[0] for r in rows if r[0])


def generate_sql(question: str, schema: str) -> str:
    resp = client.chat.completions.create(
        model='gpt-4o',
        max_tokens=512,
        messages=[
            {
                'role': 'system',
                'content': (
                    'You are an expert SQL assistant. '
                    'Return ONLY a valid SQLite query — no explanation, no markdown fences.'
                )
            },
            {
                'role': 'user',
                'content': (
                    f"Database schema:\n{schema}\n\n"
                    f"Question: {question}\n\nSQL:"
                )
            }
        ]
    )
    sql = resp.choices[0].message.content.strip()
    # Strip markdown fences GPT sometimes adds despite instructions
    if sql.startswith('```'):
        sql = sql.split('\n', 1)[-1]
    if sql.endswith('```'):
        sql = sql.rsplit('```', 1)[0]
    return sql.strip()


def execute_sql(sql: str, db_path: str):
    con = sqlite3.connect(db_path)
    try:
        cur  = con.execute(sql)
        rows = cur.fetchall()
        cols = [d[0] for d in cur.description] if cur.description else []
        con.close()
        return rows, cols, None
    except Exception as e:
        con.close()
        return None, [], str(e)


def nl2sql(question: str, retries: int = 2):
    schema = get_schema(DB_PATH)
    sql    = generate_sql(question, schema)
    print(f"  SQL: {sql}")

    for attempt in range(retries + 1):
        rows, cols, err = execute_sql(sql, DB_PATH)
        if rows is not None:
            return rows, cols, sql
        print(f"  [retry {attempt + 1}] Error: {err}")
        sql = generate_sql(
            f"{question}\n\nPrevious SQL raised: {err}. Fix it.",
            schema
        )
        print(f"  Fixed SQL: {sql}")

    return [], [], sql


# ── Display helpers ────────────────────────────────────────────────────────────

def print_results(rows, cols):
    if not rows:
        print("  (no rows returned)")
        return
    widths = [
        max(len(str(c)), max((len(str(r[i])) for r in rows), default=0))
        for i, c in enumerate(cols)
    ]
    sep = '  ' + '-+-'.join('-' * w for w in widths)
    print('  ' + ' | '.join(str(c).ljust(w) for c, w in zip(cols, widths)))
    print(sep)
    for row in rows[:10]:
        print('  ' + ' | '.join(str(v).ljust(w) for v, w in zip(row, widths)))
    if len(rows) > 10:
        print(f"  ... ({len(rows)} total rows, showing first 10)")


# ── Demo questions ─────────────────────────────────────────────────────────────

QUESTIONS = [
    "How many students are enrolled in the Computer Science department?",
    "List the top 5 students by GPA.",
    "What courses are offered by the Mathematics department?",
    "Which students are enrolled in Database Systems?",
    "What is the average GPA of students in each department?",

    "List the names of students along with their department names who have a GPA higher than the average GPA of all students.",
    "Find the department that has the highest number of students enrolled and show the total count.",
    "List all courses along with the number of students enrolled in each course, sorted from highest to lowest enrollment."

]

if __name__ == '__main__':
    # Preflight checks
    if not os.environ.get('OPENAI_API_KEY'):
        print(
            "\n[ERROR] OPENAI_API_KEY is not set.\n"
            "  1. Get a key at: https://platform.openai.com/api-keys\n"
            "  2. Create a .env file in this folder:\n"
            "       OPENAI_API_KEY=sk-...\n"
            "  3. Re-run this script.\n"
        )
        raise SystemExit(1)

    client = OpenAI()   # safe to initialise now that the key is confirmed

    if not os.path.exists(DB_PATH):
        print(f"[ERROR] {DB_PATH} not found. Run:  python3.11 setup_college_db.py")
        raise SystemExit(1)

    print("=" * 60)
    print("  NL2SQL Demo  —  college.sqlite")
    print("=" * 60)

    for q in QUESTIONS:
        print(f"\nQ: {q}")
        rows, cols, _ = nl2sql(q)
        print_results(rows, cols)

    print("\n" + "=" * 60)
    print("Done.")
