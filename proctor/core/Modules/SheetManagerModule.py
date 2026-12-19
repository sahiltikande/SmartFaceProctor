import os
import re
import pandas as pd


# Accepted header spellings (compared case-insensitively, ignoring spaces/underscores).
# Supports both the downloadable template (Questions, Option A..D) and the
# format described in the scheduling guide (question, option1..option4).
_COLUMN_ALIASES = {
    "question": ["question", "questions", "questiontext"],
    "option1": ["option1", "optiona", "a"],
    "option2": ["option2", "optionb", "b"],
    "option3": ["option3", "optionc", "c"],
    "option4": ["option4", "optiond", "d"],
    "answer": ["answer", "correctanswer", "correctoption", "ans"],
}

_LETTERS = ["A", "B", "C", "D"]


def _norm_header(name):
    return re.sub(r"[\s_\-]+", "", str(name)).lower()


def _cell(value):
    """Convert a cell to a clean string; empty cells (NaN) become ''."""
    if value is None or (isinstance(value, float) and pd.isna(value)):
        return ""
    if isinstance(value, float) and value.is_integer():
        value = int(value)
    return str(value).strip()


def _normalize_answer(raw, options):
    """
    Return the answer as a letter A-D, which is what the exam page submits.
    Accepts: 'A'..'D', '1'..'4', 'Option B', 'Option 2', or the full option text.
    Falls back to the upper-cased raw value if nothing matches.
    """
    ans = raw.strip()
    if not ans:
        return ""
    compact = _norm_header(ans).upper()          # "Option B" -> "OPTIONB"
    compact = compact.replace("OPTION", "")
    if compact in _LETTERS:
        return compact
    if compact in {"1", "2", "3", "4"}:
        return _LETTERS[int(compact) - 1]
    for letter, text in zip(_LETTERS, options):
        if text and ans.lower() == text.lower():
            return letter
    return ans.upper()


def get_questions_from_excel(file_path):
    """
    Reads an Excel file and returns questions as dictionaries with keys:
    question, option1, option2, option3, option4, answer (answer is A-D).
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Excel file not found: {file_path}")

    try:
        df = pd.read_excel(file_path)
    except Exception as e:
        raise ValueError(f"Error reading Excel file: {str(e)}")

    if df.empty:
        raise ValueError("The Excel file is empty")

    # Map our canonical keys to the actual column names in the file
    headers = {_norm_header(c): c for c in df.columns}
    column_for = {}
    for key, aliases in _COLUMN_ALIASES.items():
        for alias in aliases:
            if alias in headers:
                column_for[key] = headers[alias]
                break

    missing = [k for k in ("question", "option1", "option2", "answer") if k not in column_for]
    if missing:
        raise ValueError(
            "Missing required column(s): " + ", ".join(missing) +
            ". Expected headers like: Questions, Option A, Option B, Option C, Option D, Answer"
        )

    questions = []
    for _, row in df.iterrows():
        q = {key: _cell(row.get(col)) for key, col in column_for.items()}
        for key in _COLUMN_ALIASES:
            q.setdefault(key, "")
        if not q["question"]:
            continue
        q["answer"] = _normalize_answer(
            q["answer"], [q["option1"], q["option2"], q["option3"], q["option4"]]
        )
        questions.append(q)

    if not questions:
        raise ValueError("No valid questions found in the Excel file")

    return questions
