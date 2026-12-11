
"""Syntax analyzer for the configuration language."""

from dataclasses import dataclass

try:
    from .lexer import tokenize
    from .errors import ParserError
except ImportError:
    from lexer import tokenize
    from errors import ParserError


@dataclass
class Number:
    """Represent an integer literal."""

    value: int


@dataclass
class Array:
    """Represent an array of expressions."""

    values: list


@dataclass
class Reference:
    """Represent a reference to a named constant."""

    name: str


@dataclass
class Declaration:
    """Represent a named constant declaration."""

    value: object
    name: str
    line: int
    column: int


@dataclass
class Program:
    """Represent parsed declarations and output expressions."""

    declarations: list
    expressions: list


class Parser:
    """Parse tokens into a configuration program."""

    def __init__(self, tokens):
        """Initialize parser state."""
        self.tokens = tokens
        self.position = 0
        self.declarations = []
        self.expressions = []

    def current(self):
        """Return the current token."""
        return self.tokens[self.position]

    def advance(self):
        """Consume and return the current token."""
        token = self.current()

        if token.type != "EOF":
            self.position += 1

        return token

    def expect(self, token_type):
        """Consume a token of the expected type."""
        token = self.current()

        if token.type != token_type:
            raise ParserError(
                f"Expected {token_type}, got '{token.value}' "
                f"at line {token.line}, column {token.column}"
            )

        return self.advance()

    def parse(self):
        """Parse all declarations and result expressions."""
        while self.current().type != "EOF":
            self.skip_newlines()

            if self.current().type == "EOF":
                break

            self.parse_statement()

        return Program(self.declarations, self.expressions)

    def skip_newlines(self):
        """Skip newline tokens between statements."""
        while self.current().type == "NEWLINE":
            self.advance()

    def parse_statement(self):
        """Parse a declaration or standalone expression."""
        value = self.parse_value()

        if self.current().type == "ARROW":
            self.parse_declaration(value)
            return

        self.expressions.append(value)
        self.expect_statement_end()

    def parse_declaration(self, value):
        """Parse and store a named constant declaration."""
        self.advance()
        name = self.expect("NAME")
        self.expect("SEMICOLON")

        self.declarations.append(
            Declaration(
                value=value,
                name=name.value,
                line=name.line,
                column=name.column,
            )
        )

    def expect_statement_end(self):
        """Require a newline or end of input after an expression."""
        if self.current().type not in {"NEWLINE", "EOF"}:
            token = self.current()

            raise ParserError(
                f"Unexpected token '{token.value}' "
                f"at line {token.line}, column {token.column}"
            )

    def parse_value(self):
        """Parse a number, array, or constant reference."""
        token = self.current()

        if token.type == "NUMBER":
            self.advance()
            return Number(int(token.value))

        if token.type == "LBRACKET":
            return self.parse_array()

        if token.type == "AT":
            return self.parse_reference()

        raise ParserError(
            f"Expected value, got '{token.value}' "
            f"at line {token.line}, column {token.column}"
        )

    def parse_array(self):
        """Parse an array, including nested and empty arrays."""
        self.expect("LBRACKET")
        values = []

        if self.current().type == "RBRACKET":
            self.advance()
            return Array(values)

        values.append(self.parse_value())

        while self.current().type == "COMMA":
            self.advance()
            values.append(self.parse_value())

        self.expect("RBRACKET")
        return Array(values)

    def parse_reference(self):
        """Parse a reference using the @{name} syntax."""
        self.expect("AT")
        self.expect("LBRACE")
        name = self.expect("NAME")
        self.expect("RBRACE")

        return Reference(name.value)


def parse(source):
    """Tokenize and parse source configuration text."""
    parser = Parser(tokenize(source))
    return parser.parse()
