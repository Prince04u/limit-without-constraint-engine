"""
LIMIT WITHOUT CONSTRAINT LANGUAGE (LWL)
=======================================

The Limit Without Constraint Language is a domain-specific language
for defining and configuring limits in the LWCE system.

Core Components:
- lwl_tokenizer: Converts LWL source code into tokens
- lwl_parser: Parses tokens into abstract syntax trees
- lwl_compiler: Compiles AST into executable configurations

Example LWL Code:
```
LIMIT MyLimit {
    INTENSITY: HIGH
    CURVATURE: WIDE
    DOMAIN: SOFT
}

SOFTLIMIT AnotherLimit {
    INTENSITY: MEDIUM
    CURVATURE: NORMAL
}
```

Author: LWCE Core Team
Version: 10× ULTRA SCALE
"""

from .lwl_tokenizer import (
    LWLTokenizer,
    tokenize_lwl_source,
    Token,
    TokenType,
    TokenizerError
)

from .lwl_parser import (
    LWLParser,
    parse_lwl_source,
    ASTNode,
    ASTNodeType,
    ParseError
)

from .lwl_compiler import (
    LWLCompiler,
    compile_lwl_source,
    compile_lwl_file,
    CompilationTarget,
    CompiledLimit,
    CompilationResult
)

__version__ = "10.0.0"
__author__ = "LWCE Core Team"
__description__ = "Limit Without Constraint Language (LWL) DSL"

def compile_lwl_string(source: str, target=CompilationTarget.PYTHON_DICT):
    """
    Compile LWL source string into target format.

    Args:
        source: LWL source code string
        target: Compilation target (default: PYTHON_DICT)

    Returns:
        CompilationResult object
    """
    return compile_lwl_source(source, target)

def parse_and_compile(source: str, target=CompilationTarget.PYTHON_DICT):
    """
    Parse and compile LWL source in one step.

    Args:
        source: LWL source code string
        target: Compilation target

    Returns:
        Tuple of (AST, CompilationResult)
    """
    ast, parse_errors = parse_lwl_source(source)

    if parse_errors:
        result = CompilationResult()
        result.compilation_errors = [str(error) for error in parse_errors]
        return ast, result

    compiler = LWLCompiler()
    compilation_result = compiler.compile(ast, target)

    return ast, compilation_result
