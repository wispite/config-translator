import unittest

from src.errors import (
    TranslatorError,
    LexerError,
    ParserError,
    SemanticError
)

from src.lexer import tokenize
from src.parser import parse
from src.translator import resolve_constants

class ErrorTests(unittest.TestCase):

    def test_error_hierarchy(self):
        self.assertTrue(issubclass(LexerError, TranslatorError))
        self.assertTrue(issubclass(ParserError, TranslatorError))
        self.assertTrue(issubclass(SemanticError, TranslatorError))

    def test_lexer_error(self):
        with self.assertRaises(LexerError):
            tokenize("10 -> port; $")

    def test_parser_error(self):
        with self.assertRaises(ParserError):
            parse("10 port;")

    def test_semantic_error(self):
        program = parse("@{missing} -> result;")

        with self.assertRaises(SemanticError):
            resolve_constants(program)

if __name__ == "__main__":
    unittest.main()
