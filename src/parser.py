from dataclasses import dataclass

try:
    from .lexer import tokenize, Token
    from .errors import ParserError
except ImportError:
    from lexer import tokenize, Token
    from errors import ParserError

@dataclass
class Number:
    value: int


@dataclass
class Array:
    values: list


@dataclass
class Reference:
    name: str


@dataclass
class Declaration:
    value: object
    name: str
    line: int
    column: int


@dataclass
class Program:
    declarations: list


class Parser:

    def __init__(self, tokens):
        self.tokens = tokens
        self.position = 0

    def current(self):
        return self.tokens[self.position]

    def advance(self):
        token = self.current()
        if token.type != "EOF":
            self.position += 1
        return token

    def expect(self, token_type):
        token = self.current()

        if token.type != token_type:
            raise ParserError(
                f"Expected {token_type}, got '{token.value}' "
                f"at line {token.line}, column {token.column}"
            )

        return self.advance()

    def parse(self):
        declarations = []

        while self.current().type != "EOF":
            declarations.append(self.parse_declaration())

        return Program(declarations)

    def parse_declaration(self):
        value = self.parse_value()

        self.expect("ARROW")
        name = self.expect("NAME")
        self.expect("SEMICOLON")

        return Declaration(
            value=value,
            name=name.value,
            line=name.line,
            column=name.column
        )

    def parse_value(self):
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
        self.expect("AT")
        self.expect("LBRACE")
        name = self.expect("NAME")
        self.expect("RBRACE")

        return Reference(name.value)


def parse(source):
    tokens = tokenize(source)
    parser = Parser(tokens)
    return parser.parse()
