class TranslatorError(Exception):
    """Base class for translator errors."""
    pass


class LexerError(TranslatorError):
    """Lexical analysis error."""
    pass


class ParserError(TranslatorError):
    """Syntax analysis error."""
    pass


class SemanticError(TranslatorError):
    """Semantic analysis error."""
    pass
