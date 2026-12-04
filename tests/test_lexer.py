import unittest

from src.lexer import tokenize
from src.errors import LexerError


class LexerTests(unittest.TestCase):

    def test_number(self):
        tokens = tokenize("123 -5 +7")

        self.assertEqual(
            [t.type for t in tokens],
            ["NUMBER", "NUMBER", "NUMBER", "EOF"]
        )

        self.assertEqual(tokens[0].value, "123")
        self.assertEqual(tokens[1].value, "-5")
        self.assertEqual(tokens[2].value, "+7")

    def test_name(self):
        tokens = tokenize("port server")

        self.assertEqual(tokens[0].type, "NAME")
        self.assertEqual(tokens[0].value, "port")
        self.assertEqual(tokens[1].value, "server")

    def test_array_tokens(self):
        tokens = tokenize("[1, 2, 3] -> ports;")

        self.assertEqual(
            [t.type for t in tokens],
            [
                "LBRACKET",
                "NUMBER",
                "COMMA",
                "NUMBER",
                "COMMA",
                "NUMBER",
                "RBRACKET",
                "ARROW",
                "NAME",
                "SEMICOLON",
                "EOF",
            ]
        )

    def test_constant_reference(self):
        tokens = tokenize("@{port}")

        self.assertEqual(
            [t.type for t in tokens],
            ["AT", "LBRACE", "NAME", "RBRACE", "EOF"]
        )

    def test_comments(self):
        tokens = tokenize("// comment\n10 -> port;")

        self.assertEqual(
            [t.type for t in tokens],
            ["NUMBER", "ARROW", "NAME", "SEMICOLON", "EOF"]
        )

        self.assertEqual(tokens[0].line, 2)

    def test_invalid_character(self):
        with self.assertRaises(LexerError):
            tokenize("10 -> Port;")

    def test_line_and_column(self):
        tokens = tokenize("\n  42")

        self.assertEqual(tokens[0].line, 2)
        self.assertEqual(tokens[0].column, 3)


if __name__ == "__main__":
    unittest.main()
