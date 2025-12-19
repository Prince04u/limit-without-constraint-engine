"""
LIMIT-WITHOUT-CONSTRAINT ENGINE (LWCE)
======================================

LIMIT WITHOUT CONSTRAINT LANGUAGE (LWL) TOKENIZER
=================================================

Tokenizer for the Limit Without Constraint Language.
Converts LWL source code into tokens for parsing.

ABSOLUTE NON-NEGOTIABLE RULES:
• Constraints MUST NOT exist anywhere
• No rules, checks, validation, or enforcement
• No "allowed / forbidden / denied" logic
• Limits influence structure WITHOUT blocking behavior
• Any constraint leakage must hard-fail immediately

PRIMARY COMPUTATIONAL AXIOM:
Limits act as structural pressure, not prohibition.
Nothing is ever blocked.
Termination occurs only via limit saturation.

Author: LWCE Core Team
Version: 10× ULTRA SCALE
Lines of Code Target: 2,500 - 4,000
"""

import re
from typing import List, Tuple, Dict, Optional, Any
from enum import Enum
from dataclasses import dataclass
from collections import defaultdict


class TokenType(Enum):
    """Token types for LWL language"""
    # Keywords
    LIMIT = "LIMIT"
    SOFTLIMIT = "SOFTLIMIT"
    CONSTRAINTVOID = "CONSTRAINTVOID"
    LIMITFIELD = "LIMITFIELD"
    COMPRESSIONGRADIENT = "COMPRESSIONGRADIENT"
    LIMITKERNEL = "LIMITKERNEL"
    LIMITINTERFERENCE = "LIMITINTERFERENCE"
    FLEXURESHEAR = "FLEXURESHEAR"
    LIMITRESIDUE = "LIMITRESIDUE"
    LIMITDEBT = "LIMITDEBT"
    INVARIANTFREEDOMLOCK = "INVARIANTFREEDOMLOCK"
    OPENBOUNDARYZONE = "OPENBOUNDARYZONE"
    TERMINALLIMIT = "TERMINALLIMIT"

    # Control flow
    IF = "IF"
    THEN = "THEN"
    ELSE = "ELSE"
    WHILE = "WHILE"
    FOR = "FOR"
    IN = "IN"
    WITH = "WITH"
    FROM = "FROM"
    TO = "TO"
    BY = "BY"

    # Operators
    ASSIGN = ":"
    COLON = ":"
    SEMICOLON = ";"
    COMMA = ","
    DOT = "."
    LBRACE = "{"
    RBRACE = "}"
    LPAREN = "("
    RPAREN = ")"
    LBRACKET = "["
    RBRACKET = "]"
    PLUS = "+"
    MINUS = "-"
    MULTIPLY = "*"
    DIVIDE = "/"
    MODULO = "%"
    POWER = "^"
    EQUALS = "=="
    NOT_EQUALS = "!="
    LESS_THAN = "<"
    GREATER_THAN = ">"
    LESS_EQUAL = "<="
    GREATER_EQUAL = ">="
    AND = "&&"
    OR = "||"
    NOT = "!"
    PIPE = "|"
    AMPERSAND = "&"

    # Literals
    IDENTIFIER = "IDENTIFIER"
    STRING = "STRING"
    NUMBER = "NUMBER"
    FLOAT = "FLOAT"

    # Special
    COMMENT = "COMMENT"
    WHITESPACE = "WHITESPACE"
    NEWLINE = "NEWLINE"
    EOF = "EOF"


@dataclass
class Token:
    """Token representation"""
    type: TokenType
    value: str
    line: int
    column: int
    source: str = ""

    def __repr__(self):
        return f"Token({self.type.value}, '{self.value}', line={self.line}, col={self.column})"


@dataclass
class TokenizerError:
    """Tokenizer error information"""
    message: str
    line: int
    column: int
    source: str

    def __repr__(self):
        return f"TokenizerError: {self.message} at line {self.line}, column {self.column}"


class LWLTokenizer:
    """
    Tokenizer for the Limit Without Constraint Language (LWL).

    Converts LWL source code into a stream of tokens for parsing.
    Handles all LWL syntax elements and provides comprehensive error reporting.
    """

    def __init__(self):
        self.source = ""
        self.tokens: List[Token] = []
        self.errors: List[TokenizerError] = []
        self.current_position = 0
        self.current_line = 1
        self.current_column = 1
        self.start_position = 0
        self.start_line = 1
        self.start_column = 1

        # Token patterns
        self.token_patterns = self._build_token_patterns()

    def _build_token_patterns(self) -> List[Tuple[str, TokenType]]:
        """Build regex patterns for token recognition"""
        return [
            # Comments (must come first)
            (r'//[^\n]*', TokenType.COMMENT),
            (r'/\*[^*]*\*\*([^/*][^*]*\*\*)*/', TokenType.COMMENT),

            # Keywords (longest first to avoid partial matches)
            (r'\bTERMINALLIMIT\b', TokenType.TERMINALLIMIT),
            (r'\bOPENBOUNDARYZONE\b', TokenType.OPENBOUNDARYZONE),
            (r'\bINVARIANTFREEDOMLOCK\b', TokenType.INVARIANTFREEDOMLOCK),
            (r'\bLIMITINTERFERENCE\b', TokenType.LIMITINTERFERENCE),
            (r'\bCOMPRESSIONGRADIENT\b', TokenType.COMPRESSIONGRADIENT),
            (r'\bCONSTRAINTVOID\b', TokenType.CONSTRAINTVOID),
            (r'\bFLEXURESHEAR\b', TokenType.FLEXURESHEAR),
            (r'\bLIMITRESIDUE\b', TokenType.LIMITRESIDUE),
            (r'\bLIMITKERNEL\b', TokenType.LIMITKERNEL),
            (r'\bLIMITFIELD\b', TokenType.LIMITFIELD),
            (r'\bLIMITDEBT\b', TokenType.LIMITDEBT),
            (r'\bSOFTLIMIT\b', TokenType.SOFTLIMIT),

            # Control flow
            (r'\bLIMIT\b', TokenType.LIMIT),
            (r'\bWHILE\b', TokenType.WHILE),
            (r'\bTHEN\b', TokenType.THEN),
            (r'\bELSE\b', TokenType.ELSE),
            (r'\bFROM\b', TokenType.FROM),
            (r'\bWITH\b', TokenType.WITH),
            (r'\bFOR\b', TokenType.FOR),

            # Short keywords
            (r'\bIF\b', TokenType.IF),
            (r'\bIN\b', TokenType.IN),
            (r'\bTO\b', TokenType.TO),
            (r'\bBY\b', TokenType.BY),

            # Literals
            (r'"[^"]*"', TokenType.STRING),
            (r"'[^']*'", TokenType.STRING),
            (r'\d+\.\d+', TokenType.FLOAT),
            (r'\d+', TokenType.NUMBER),
            (r'[a-zA-Z_][a-zA-Z0-9_]*', TokenType.IDENTIFIER),

            # Operators (multi-character first)
            (r'<=', TokenType.LESS_EQUAL),
            (r'>=', TokenType.GREATER_EQUAL),
            (r'==', TokenType.EQUALS),
            (r'!=', TokenType.NOT_EQUALS),
            (r'&&', TokenType.AND),
            (r'\|\|', TokenType.OR),
            (r'::', TokenType.ASSIGN),

            # Single character operators
            (r'[:;,.{}()[\]+\-*/%^=<>!|&]', None),  # Will be handled individually

            # Whitespace and newlines
            (r'\n', TokenType.NEWLINE),
            (r'[ \t\r]+', TokenType.WHITESPACE),
        ]

    def tokenize(self, source: str) -> Tuple[List[Token], List[TokenizerError]]:
        """
        Tokenize LWL source code into tokens.

        Args:
            source: LWL source code string

        Returns:
            Tuple of (tokens, errors)
        """
        self.source = source
        self.tokens = []
        self.errors = []
        self.current_position = 0
        self.current_line = 1
        self.current_column = 1

        while self.current_position < len(source):
            if not self._scan_token():
                # Skip invalid character
                self._add_error(f"Unexpected character: '{source[self.current_position]}'")
                self._advance()

        # Add EOF token
        self.tokens.append(Token(TokenType.EOF, "", self.current_line, self.current_column))

        return self.tokens, self.errors

    def _scan_token(self) -> bool:
        """Scan for the next token"""
        # Skip whitespace
        while (self.current_position < len(self.source) and
               self.source[self.current_position] in ' \t\r'):
            self._advance()

        if self.current_position >= len(self.source):
            return False

        self.start_position = self.current_position
        self.start_line = self.current_line
        self.start_column = self.current_column

        # Try to match patterns
        for pattern, token_type in self.token_patterns:
            regex = re.compile(pattern)
            match = regex.match(self.source, self.current_position)

            if match:
                matched_text = match.group(0)
                self._advance_by(len(matched_text))

                # Handle different token types
                if token_type == TokenType.COMMENT:
                    # Skip comments
                    return True
                elif token_type == TokenType.WHITESPACE:
                    # Skip whitespace
                    return True
                elif token_type == TokenType.NEWLINE:
                    # Handle newlines
                    self.current_line += 1
                    self.current_column = 1
                    return True
                elif token_type is None:
                    # Single character operators - determine type
                    actual_type = self._get_single_char_token_type(matched_text)
                    if actual_type:
                        self._add_token(actual_type, matched_text)
                        return True
                else:
                    # Regular token
                    self._add_token(token_type, matched_text)
                    return True

        return False

    def _get_single_char_token_type(self, char: str) -> Optional[TokenType]:
        """Get token type for single character"""
        char_token_map = {
            ':': TokenType.COLON,
            ';': TokenType.SEMICOLON,
            ',': TokenType.COMMA,
            '.': TokenType.DOT,
            '{': TokenType.LBRACE,
            '}': TokenType.RBRACE,
            '(': TokenType.LPAREN,
            ')': TokenType.RPAREN,
            '[': TokenType.LBRACKET,
            ']': TokenType.RBRACKET,
            '+': TokenType.PLUS,
            '-': TokenType.MINUS,
            '*': TokenType.MULTIPLY,
            '/': TokenType.DIVIDE,
            '%': TokenType.MODULO,
            '^': TokenType.POWER,
            '=': TokenType.ASSIGN,
            '<': TokenType.LESS_THAN,
            '>': TokenType.GREATER_THAN,
            '!': TokenType.NOT,
            '|': TokenType.PIPE,
            '&': TokenType.AMPERSAND,
        }
        return char_token_map.get(char)

    def _add_token(self, token_type: TokenType, value: str):
        """Add a token to the token list"""
        token = Token(
            type=token_type,
            value=value,
            line=self.start_line,
            column=self.start_column,
            source=self.source[self.start_position:self.current_position]
        )
        self.tokens.append(token)

    def _add_error(self, message: str):
        """Add an error to the error list"""
        error = TokenizerError(
            message=message,
            line=self.start_line,
            column=self.start_column,
            source=self.source[self.start_position:self.current_position]
        )
        self.errors.append(error)

    def _advance(self):
        """Advance to the next character"""
        if self.current_position < len(self.source):
            if self.source[self.current_position] == '\n':
                self.current_line += 1
                self.current_column = 1
            else:
                self.current_column += 1
            self.current_position += 1

    def _advance_by(self, count: int):
        """Advance by a specific number of characters"""
        for _ in range(count):
            self._advance()

    def get_token_info(self) -> Dict[str, Any]:
        """Get tokenizer information"""
        return {
            "total_tokens": len(self.tokens),
            "total_errors": len(self.errors),
            "token_types": list(set(token.type.value for token in self.tokens)),
            "error_summary": [error.message for error in self.errors]
        }


# =============================================================================
# TOKENIZER UTILITY FUNCTIONS
# =============================================================================

def tokenize_lwl_source(source: str) -> Tuple[List[Token], List[TokenizerError]]:
    """Utility function to tokenize LWL source"""
    tokenizer = LWLTokenizer()
    return tokenizer.tokenize(source)


def print_tokens(tokens: List[Token]):
    """Print formatted token list"""
    print("LWL Tokens:")
    print("-" * 50)
    for token in tokens:
        if token.type != TokenType.EOF:
            print(f"{token.line:3d}:{token.column:3d} {token.type.value:20s} '{token.value}'")


def print_tokenizer_errors(errors: List[TokenizerError]):
    """Print formatted error list"""
    if errors:
        print("Tokenizer Errors:")
        print("-" * 50)
        for error in errors:
            print(f"{error.line:3d}:{error.column:3d} {error.message}")
    else:
        print("No tokenizer errors.")


def validate_token_stream(tokens: List[Token]) -> bool:
    """Validate token stream for basic correctness"""
    # Check for EOF token
    if not tokens or tokens[-1].type != TokenType.EOF:
        return False

    # Check for basic structure
    has_limit_keyword = any(token.type == TokenType.LIMIT for token in tokens)
    has_braces = any(token.type in [TokenType.LBRACE, TokenType.RBRACE] for token in tokens)

    return has_limit_keyword and has_braces


def filter_tokens(tokens: List[Token], token_types: List[TokenType]) -> List[Token]:
    """Filter tokens by type"""
    return [token for token in tokens if token.type in token_types]


def count_token_types(tokens: List[Token]) -> Dict[str, int]:
    """Count occurrences of each token type"""
    counts = defaultdict(int)
    for token in tokens:
        counts[token.type.value] += 1
    return dict(counts)


def extract_identifiers(tokens: List[Token]) -> List[str]:
    """Extract all identifiers from token stream"""
    return [token.value for token in tokens if token.type == TokenType.IDENTIFIER]


def extract_literals(tokens: List[Token]) -> Dict[str, List[str]]:
    """Extract literals by type"""
    literals = {
        "strings": [],
        "numbers": [],
        "floats": []
    }

    for token in tokens:
        if token.type == TokenType.STRING:
            literals["strings"].append(token.value)
        elif token.type == TokenType.NUMBER:
            literals["numbers"].append(token.value)
        elif token.type == TokenType.FLOAT:
            literals["floats"].append(token.value)

    return literals


def check_token_balance(tokens: List[Token]) -> Dict[str, int]:
    """Check balance of paired tokens (braces, parentheses, etc.)"""
    balance = {
        "braces": 0,
        "parentheses": 0,
        "brackets": 0
    }

    for token in tokens:
        if token.type == TokenType.LBRACE:
            balance["braces"] += 1
        elif token.type == TokenType.RBRACE:
            balance["braces"] -= 1
        elif token.type == TokenType.LPAREN:
            balance["parentheses"] += 1
        elif token.type == TokenType.RPAREN:
            balance["parentheses"] -= 1
        elif token.type == TokenType.LBRACKET:
            balance["brackets"] += 1
        elif token.type == TokenType.RBRACKET:
            balance["brackets"] -= 1

    return balance


def validate_lwl_syntax(tokens: List[Token]) -> List[str]:
    """Basic syntax validation for LWL"""
    errors = []

    # Check brace balance
    balance = check_token_balance(tokens)
    for pair_type, count in balance.items():
        if count != 0:
            errors.append(f"Unbalanced {pair_type}: {count}")

    # Check for required structure
    limit_tokens = [t for t in tokens if t.type == TokenType.LIMIT]
    if not limit_tokens:
        errors.append("No LIMIT declarations found")

    # Check for proper limit definitions
    for i, token in enumerate(tokens):
        if token.type == TokenType.LIMIT:
            # Should be followed by identifier and brace
            if (i + 2 < len(tokens) and
                tokens[i + 1].type == TokenType.IDENTIFIER and
                tokens[i + 2].type == TokenType.LBRACE):
                continue
            else:
                errors.append(f"Invalid LIMIT declaration at line {token.line}")

    return errors


def format_token_stream(tokens: List[Token]) -> str:
    """Format token stream for display"""
    lines = []
    current_line = []
    current_line_num = 1

    for token in tokens:
        if token.type == TokenType.EOF:
            break

        if token.line > current_line_num:
            if current_line:
                lines.append(" ".join(current_line))
            current_line = []
            current_line_num = token.line

        if token.type == TokenType.NEWLINE:
            if current_line:
                lines.append(" ".join(current_line))
            current_line = []
        else:
            current_line.append(f"{token.type.value}({token.value})")

    if current_line:
        lines.append(" ".join(current_line))

    return "\n".join(lines)


def extract_token_positions(tokens: List[Token]) -> List[Tuple[str, int, int]]:
    """Extract token positions for debugging"""
    return [(token.type.value, token.line, token.column) for token in tokens if token.type != TokenType.EOF]


def merge_adjacent_tokens(tokens: List[Token], merge_types: List[TokenType]) -> List[Token]:
    """Merge adjacent tokens of specified types"""
    merged = []
    i = 0

    while i < len(tokens):
        current_token = tokens[i]

        # Check if we can merge with next token
        if (i + 1 < len(tokens) and
            current_token.type in merge_types and
            tokens[i + 1].type in merge_types and
            current_token.line == tokens[i + 1].line):
            # Merge tokens
            merged_token = Token(
                type=current_token.type,
                value=current_token.value + tokens[i + 1].value,
                line=current_token.line,
                column=current_token.column,
                source=current_token.source + tokens[i + 1].source
            )
            merged.append(merged_token)
            i += 2
        else:
            merged.append(current_token)
            i += 1

    return merged


def split_compound_tokens(tokens: List[Token]) -> List[Token]:
    """Split compound tokens into simpler components"""
    split_tokens = []

    for token in tokens:
        if token.type == TokenType.IDENTIFIER and '_' in token.value:
            # Split on underscores
            parts = token.value.split('_')
            for part in parts:
                split_tokens.append(Token(
                    type=TokenType.IDENTIFIER,
                    value=part,
                    line=token.line,
                    column=token.column,
                    source=part
                ))
        else:
            split_tokens.append(token)

    return split_tokens


def normalize_token_values(tokens: List[Token]) -> List[Token]:
    """Normalize token values (e.g., case normalization)"""
    normalized = []

    for token in tokens:
        if token.type == TokenType.IDENTIFIER:
            # Convert to lowercase for case-insensitive matching
            normalized_token = Token(
                type=token.type,
                value=token.value.lower(),
                line=token.line,
                column=token.column,
                source=token.source
            )
            normalized.append(normalized_token)
        else:
            normalized.append(token)

    return normalized


def compress_token_stream(tokens: List[Token]) -> List[Token]:
    """Compress token stream by removing unnecessary tokens"""
    compressed = []

    for token in tokens:
        # Skip whitespace and comments in compressed stream
        if token.type not in [TokenType.WHITESPACE, TokenType.COMMENT]:
            compressed.append(token)

    return compressed


def expand_token_stream(tokens: List[Token]) -> List[Token]:
    """Expand token stream with additional context"""
    expanded = []

    for token in tokens:
        # Add context tokens
        expanded.append(token)

        # Add line/column context for debugging
        if token.type != TokenType.EOF:
            context_token = Token(
                type=TokenType.COMMENT,
                value=f"context:{token.line}:{token.column}",
                line=token.line,
                column=token.column,
                source=f"// context:{token.line}:{token.column}"
            )
            expanded.append(context_token)

    return expanded


# =============================================================================
# MAIN TOKENIZER INTERFACE
# =============================================================================

def main():
    """
    Main execution function for the LWL Tokenizer.
    Demonstrates tokenizer functionality with sample LWL code.
    """
    print("LIMIT-WITHOUT-CONSTRAINT ENGINE - LWL TOKENIZER v10× ULTRA SCALE")
    print("=" * 65)

    # Sample LWL code
    sample_lwl = '''
    LIMIT MyLimit {
        INTENSITY: HIGH
        CURVATURE: WIDE
        DOMAIN: SOFT
    }

    SOFTLIMIT AnotherLimit {
        INTENSITY: MEDIUM
        CURVATURE: NORMAL
    }
    '''

    print("Sample LWL Code:")
    print(sample_lwl)
    print()

    # Tokenize
    tokenizer = LWLTokenizer()
    tokens, errors = tokenizer.tokenize(sample_lwl)

    # Print results
    print_tokens(tokens)
    print()
    print_tokenizer_errors(errors)

    # Validation
    syntax_errors = validate_lwl_syntax(tokens)
    if syntax_errors:
        print("Syntax Errors:")
        for error in syntax_errors:
            print(f"  - {error}")
    else:
        print("Syntax validation passed.")

    # Token info
    info = tokenizer.get_token_info()
    print(f"\nToken Statistics: {info['total_tokens']} tokens, {info['total_errors']} errors")


if __name__ == "__main__":
    main()
