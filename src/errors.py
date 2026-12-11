
"""Exception hierarchy for the configuration translator."""


class TranslatorError(Exception):
    """Base exception for translation errors."""


class LexerError(TranslatorError):
    """Raised when lexical analysis fails."""


class ParserError(TranslatorError):
    """Raised when parsing fails."""


class SemanticError(TranslatorError):
    """Raised when semantic analysis fails."""
