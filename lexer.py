"""Regular-expression-based lexical analyzer for common source-code languages."""

from __future__ import annotations

import builtins
import keyword
import re
from dataclasses import asdict, dataclass


@dataclass(frozen=True)
class Token:
    """A recognized lexeme and its source location."""

    lexeme: str
    token_type: str
    line: int


@dataclass(frozen=True)
class LexicalError:
    """An unsupported character or malformed string and its source location."""

    lexeme: str
    message: str
    line: int
    column: int


_TOKEN_PATTERNS = (
    ("COMMENT", r"/\*[\s\S]*?\*/|\#[^\r\n]*"),
    ("CHARACTER", r"L?'(?:\\.|[^'\\\r\n])+'"),
    ("STRING", r"(?:[rRuUbUfF$@]{1,3})?(?:\"(?:\\.|[^\"\\\r\n])*\"|'(?:\\.|[^'\\\r\n])*')|`(?:\\.|[^`\\])*`"),
    (
        "FLOAT",
        r"(?:0[xX][0-9A-Fa-f]*(?:\.[0-9A-Fa-f]*)?[pP][+-]?\d+|\d+\.\d*|\.\d+)(?:[eE][+-]?\d+)?[fFlLdD]?"
        r"|\d+[eE][+-]?\d+[fFlLdD]?",
    ),
    (
        "INTEGER",
        r"(?:0[xX][0-9A-Fa-f]+|0[bB][01]+|0[oO][0-7]+|0[0-7]+|\d+)(?:[uUlL]{1,3}|n)?",
    ),
    ("IDENTIFIER", r"[^\W\d]\w*"),
    (
        "OPERATOR",
        r"\?\?|=>|===|!==|\*\*=|<<=|>>=|&&=|\|\|=|\?\?=|\+\+|--|::|\.\.\.|->|"
        r"\+=|-=|\*=|/=|%=|&=|\|=|\^=|==|!=|>=|<=|&&|\|\||<<|>>|\*\*|//|"
        r"[+\-*\/%=&<>!~^|?]",
    ),
    ("DELIMITER", r"[(){}\[\],;:.]"),
)
_TOKEN_REGEX = re.compile(
    "|".join(f"(?P<{name}>{pattern})" for name, pattern in _TOKEN_PATTERNS)
)
_KEYWORDS = frozenset(keyword.kwlist) | frozenset(
    """
    abstract assert async await auto break case catch class const continue
    debugger default delete do else enum export extends final finally for
    foreach from func function if implements import in instanceof interface
    internal is let match namespace native new null nil package private
    protected public record ref readonly return sealed static struct super
    switch synchronized this throw throws trait try typedef typeof type
    union unsafe use using var virtual void volatile where while yield
    bool byte char double float int integer long object short signed
    string uint ulong ushort uintptr unsigned wchar
    """.split()
)
_BUILTIN_FUNCTIONS = frozenset(
    name for name, value in vars(builtins).items() if callable(value)
)
_PREPROCESSOR_DIRECTIVES = frozenset(
    {
        "include", "define", "undef", "ifdef", "ifndef", "if", "elif",
        "else", "endif", "pragma", "error", "warning", "line",
    }
)


def _classify(match: re.Match[str]) -> str:
    category = match.lastgroup
    lexeme = match.group()
    if category == "CHARACTER":
        content = lexeme[2:-1] if lexeme.startswith("L'") else lexeme[1:-1]
        if len(content) <= 6 and not any(char.isspace() for char in content):
            return "Character"
        return "String"
    if category == "IDENTIFIER":
        if lexeme in _KEYWORDS:
            return "Keyword"
        if lexeme in _BUILTIN_FUNCTIONS:
            return "Built-in Function"
        return "Identifier"
    return {
        "COMMENT": "Comment",
        "STRING": "String",
        "CHARACTER": "Character",
        "FLOAT": "Float",
        "INTEGER": "Integer",
        "OPERATOR": "Operator",
        "DELIMITER": "Delimiter",
    }[category]


def tokenize(source_code: str) -> tuple[list[Token], list[LexicalError]]:
    """Tokenize common source-code syntax and report malformed or unsupported input.

    The scanner is language-neutral: it recognizes shared lexical patterns used
    by Python, C/C++, Java, JavaScript, C#, Go, Rust, Swift, and similar
    languages. It does not verify the grammar or keywords of one specific
    language; # directives are recognized as preprocessing tokens in C/C++.
    """
    tokens: list[Token] = []
    errors: list[LexicalError] = []
    position = 0
    line = 1
    column = 1
    length = len(source_code)

    while position < length:
        char = source_code[position]
        if char.isspace():
            if char == "\n":
                line += 1
                column = 1
            else:
                column += 1
            position += 1
            continue

        if char == "#" and position == 0 or (
            char == "#"
            and position > 0
            and source_code[position - 1] in ("\n", "\r")
        ):
            line_end = source_code.find("\n", position)
            if line_end == -1:
                line_end = length
            line_text = source_code[position:line_end]
            directive = re.match(r"#\s*([A-Za-z]+)", line_text)
            if directive and directive.group(1).lower() in _PREPROCESSOR_DIRECTIVES:
                lexeme = line_text
                tokens.append(Token(lexeme, "Preprocessor", line))
                column += len(lexeme)
                position = line_end
                continue

        if source_code.startswith("/*", position):
            end = source_code.find("*/", position + 2)
            if end == -1:
                lexeme = source_code[position:]
                errors.append(
                    LexicalError(
                        lexeme=lexeme,
                        message="Unterminated block comment",
                        line=line,
                        column=column,
                    )
                )
                break
            lexeme = source_code[position:end + 2]
            tokens.append(Token(lexeme, "Comment", line))
            newlines = lexeme.count("\n")
            if newlines:
                line += newlines
                column = len(lexeme.rsplit("\n", 1)[-1]) + 1
            else:
                column += len(lexeme)
            position = end + 2
            continue

        if source_code.startswith("//", position):
            line_start = source_code.rfind("\n", 0, position) + 1
            prefix = source_code[line_start:position]
            if not prefix.strip():
                line_end = source_code.find("\n", position)
                if line_end == -1:
                    line_end = length
                lexeme = source_code[position:line_end]
                tokens.append(Token(lexeme, "Comment", line))
                column += len(lexeme)
                position = line_end
                continue

        match = _TOKEN_REGEX.match(source_code, position)
        if match:
            lexeme = match.group()
            tokens.append(Token(lexeme, _classify(match), line))
            newlines = lexeme.count("\n")
            if newlines:
                line += newlines
                column = len(lexeme.rsplit("\n", 1)[-1]) + 1
            else:
                column += len(lexeme)
            position = match.end()
            continue

        if char in ("'", '"'):
            end = position + 1
            escaped = False
            while end < length and source_code[end] not in ("\n", "\r"):
                current = source_code[end]
                if current == char and not escaped:
                    break
                if current == "\\" and not escaped:
                    escaped = True
                else:
                    escaped = False
                end += 1
            lexeme = source_code[position:end]
            errors.append(
                LexicalError(
                    lexeme=lexeme,
                    message="Unterminated string literal",
                    line=line,
                    column=column,
                )
            )
            column += len(lexeme)
            position = end
            continue

        errors.append(
            LexicalError(
                lexeme=char,
                message=f"Unsupported character: {char!r}",
                line=line,
                column=column,
            )
        )
        position += 1
        column += 1

    return tokens, errors


def tokens_as_dicts(tokens: list[Token]) -> list[dict[str, object]]:
    """Convert tokens to records suitable for a Pandas DataFrame."""
    return [asdict(token) for token in tokens]


def errors_as_dicts(errors: list[LexicalError]) -> list[dict[str, object]]:
    """Convert lexical errors to records suitable for a Pandas DataFrame."""
    return [asdict(error) for error in errors]
