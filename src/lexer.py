
"""Lexical analyzer for the configuration language."""

from dataclasses import dataclass

try:
    from .errors import LexerError
except ImportError:
    from errors import LexerError


@dataclass
class Token:
    """Represents a lexical token with its source location."""

    type: str
    value: str
    line: int
    column: int


def tokenize(source):
    """Convert source text into a sequence of lexical tokens."""
    tokens = []
    index = 0
    line = 1
    column = 1

    while index < len(source):
        char = source[index]

        if char in " \t\r":
            index += 1
            column += 1
            continue

        if char == "\n":
            tokens.append(Token("NEWLINE", "\n", line, column))
            index += 1
            line += 1
            column = 1
            continue

        if source.startswith("//", index):
            index, column = skip_comment(source, index, column)
            continue

        token, index, column = read_token(
            source, index, line, column
        )
        tokens.append(token)

    tokens.append(Token("EOF", "", line, column))
    return tokens


def skip_comment(source, index, column):
    """Skip a comment while preserving its terminating newline."""
    while index < len(source) and source[index] != "\n":
        index += 1
        column += 1

    return index, column


def read_token(source, index, line, column):
    """Read one token and return it with updated source position."""
    char = source[index]

    if source.startswith("->", index):
        return Token("ARROW", "->", line, column), index + 2, column + 2

    if char.isdigit() or is_signed_number(source, index):
        return read_number(source, index, line, column)

    if "a" <= char <= "z":
        return read_name(source, index, line, column)

    token_types = {
        "@": "AT",
        "{": "LBRACE",
        "}": "RBRACE",
        "[": "LBRACKET",
        "]": "RBRACKET",
        ",": "COMMA",
        ";": "SEMICOLON",
    }

    if char in token_types:
        token = Token(token_types[char], char, line, column)
        return token, index + 1, column + 1

    raise LexerError(
        f"Unexpected character '{char}' at line {line}, "
        f"column {column}"
    )


def is_signed_number(source, index):
    """Check whether a sign is followed by a digit."""
    char = source[index]

    return (
        char in "+-"
        and index + 1 < len(source)
        and source[index + 1].isdigit()
    )


def read_number(source, index, line, column):
    """Read a signed or unsigned integer token."""
    start = index

    if source[index] in "+-":
        index += 1
        column += 1

    while index < len(source) and source[index].isdigit():
        index += 1
        column += 1

    value = source[start:index]
    token = Token("NUMBER", value, line, column - len(value))

    return token, index, column


def read_name(source, index, line, column):
    """Read a lowercase identifier."""
    start = index
    start_column = column

    while index < len(source):
        char = source[index]

        if not "a" <= char <= "z":
            break

        index += 1
        column += 1

    value = source[start:index]
    token = Token("NAME", value, line, start_column)

    return token, index, column
