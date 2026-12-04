from dataclasses import dataclass

try:
    from .errors import LexerError
except ImportError:
    from errors import LexerError


@dataclass
class Token:
    type: str
    value: str
    line: int
    column: int


def tokenize(source):
    tokens = []

    i = 0
    line = 1
    column = 1

    while i < len(source):
        char = source[i]

        if char in " \t\r":
            i += 1
            column += 1
            continue

        if char == "\n":
            i += 1
            line += 1
            column = 1
            continue

        if source.startswith("//", i):
            while i < len(source) and source[i] != "\n":
                i += 1
                column += 1
            continue

        start_line = line
        start_column = column

        if source.startswith("->", i):
            tokens.append(Token("ARROW", "->", line, column))
            i += 2
            column += 2
            continue

        if char.isdigit() or (
            char in "+-" and i + 1 < len(source)
            and source[i + 1].isdigit()
        ):
            start = i

            if char in "+-":
                i += 1
                column += 1

            while i < len(source) and source[i].isdigit():
                i += 1
                column += 1

            value = source[start:i]
            tokens.append(Token("NUMBER", value, start_line, start_column))
            continue

        if "a" <= char <= "z":
            start = i

            while i < len(source) and "a" <= source[i] <= "z":
                i += 1
                column += 1

            value = source[start:i]
            tokens.append(Token("NAME", value, start_line, start_column))
            continue

        single_tokens = {
            "@": "AT",
            "{": "LBRACE",
            "}": "RBRACE",
            "[": "LBRACKET",
            "]": "RBRACKET",
            ",": "COMMA",
            ";": "SEMICOLON",
        }

        if char in single_tokens:
            tokens.append(
                Token(single_tokens[char], char, line, column)
            )
            i += 1
            column += 1
            continue

        raise LexerError(
            f"Unexpected character '{char}' "
            f"at line {line}, column {column}"
        )

    tokens.append(Token("EOF", "", line, column))

    return tokens
