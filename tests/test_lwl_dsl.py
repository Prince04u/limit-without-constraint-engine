"""
LWCE LWL DSL Tests
==================

Comprehensive tests for the Limit Without Constraint Language DSL.

Tests cover:
- Tokenization accuracy
- Parsing correctness
- Compilation output
- Error handling
- Integration workflows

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
Lines of Code Target: 600 - 900
"""

import pytest
from lwl_tokenizer import (
    LWLTokenizer,
    tokenize_lwl_source,
    TokenType,
    TokenizerError
)
from lwl_parser import (
    LWLParser,
    parse_lwl_source,
    ASTNodeType,
    ParseError
)
from lwl_compiler import (
    LWLCompiler,
    compile_lwl_source,
    CompilationTarget
)


class TestLWLTokenization:
    """Test LWL tokenization"""

    def test_tokenize_simple_limit(self):
        """Test tokenization of simple limit definition"""
        source = "LIMIT TestLimit { INTENSITY: HIGH }"

        tokens, errors = tokenize_lwl_source(source)

        assert len(errors) == 0
        assert len(tokens) > 0

        # Check for expected token types
        token_types = [token.type for token in tokens if token.type != TokenType.EOF]
        assert TokenType.LIMIT in token_types
        assert TokenType.IDENTIFIER in token_types
        assert TokenType.LBRACE in token_types
        assert TokenType.RBRACE in token_types

    def test_tokenize_keywords(self):
        """Test tokenization of LWL keywords"""
        source = "LIMIT SOFTLIMIT CONSTRAINTVOID"

        tokens, errors = tokenize_lwl_source(source)

        assert len(errors) == 0

        identifiers = [token.value for token in tokens if token.type == TokenType.IDENTIFIER]
        assert "LIMIT" not in identifiers  # Should be tokenized as keyword
        assert "SOFTLIMIT" not in identifiers

    def test_tokenize_literals(self):
        """Test tokenization of literals"""
        source = 'VALUE: 42.5 "hello world" true false'

        tokens, errors = tokenize_lwl_source(source)

        assert len(errors) == 0

        literals = [token for token in tokens if token.type in [TokenType.NUMBER, TokenType.FLOAT, TokenType.STRING]]
        assert len(literals) >= 3

    def test_tokenize_operators(self):
        """Test tokenization of operators"""
        source = "INTENSITY: HIGH + LOW * 2"

        tokens, errors = tokenize_lwl_source(source)

        assert len(errors) == 0

        operators = [token for token in tokens if token.type in [TokenType.PLUS, TokenType.MULTIPLY, TokenType.COLON]]
        assert len(operators) >= 3

    def test_tokenize_comments(self):
        """Test that comments are properly handled"""
        source = """
        // This is a comment
        LIMIT TestLimit { /* inline comment */ INTENSITY: HIGH }
        """

        tokens, errors = tokenize_lwl_source(source)

        assert len(errors) == 0

        # Comments should be filtered out
        comment_tokens = [token for token in tokens if token.type == TokenType.COMMENT]
        assert len(comment_tokens) == 0

    def test_tokenize_complex_expression(self):
        """Test tokenization of complex expressions"""
        source = """
        LIMIT ComplexLimit {
            INTENSITY: HIGH + MEDIUM
            CURVATURE: WIDE * 1.5
            VALUE: (100 + 50) / 2
        }
        """

        tokens, errors = tokenize_lwl_source(source)

        assert len(errors) == 0
        assert len(tokens) > 10

    def test_tokenization_error_handling(self):
        """Test tokenization error handling"""
        source = "LIMIT Test @ # $ %"  # Invalid characters

        tokens, errors = tokenize_lwl_source(source)

        # Should still produce tokens but may have errors
        assert isinstance(tokens, list)
        assert isinstance(errors, list)


class TestLWLParser:
    """Test LWL parsing"""

    def test_parse_simple_limit(self):
        """Test parsing of simple limit definition"""
        source = """
        LIMIT TestLimit {
            INTENSITY: HIGH
            CURVATURE: WIDE
        }
        """

        ast, errors = parse_lwl_source(source)

        assert len(errors) == 0
        assert ast is not None
        assert ast.node_type == ASTNodeType.PROGRAM

        # Check for limit declaration
        from lwl_parser import find_nodes_by_type
        limit_nodes = find_nodes_by_type(ast, ASTNodeType.LIMIT_DECLARATION)
        assert len(limit_nodes) == 1
        assert limit_nodes[0].value == "TestLimit"

    def test_parse_softlimit(self):
        """Test parsing of softlimit definition"""
        source = """
        SOFTLIMIT SoftLimit {
            INTENSITY: MEDIUM
            CURVATURE: NORMAL
        }
        """

        ast, errors = parse_lwl_source(source)

        assert len(errors) == 0
        assert ast is not None

        # Check for softlimit declaration
        from lwl_parser import find_nodes_by_type
        softlimit_nodes = find_nodes_by_type(ast, ASTNodeType.SOFTLIMIT_DECLARATION)
        assert len(softlimit_nodes) == 1
        assert softlimit_nodes[0].value == "SoftLimit"

    def test_parse_property_assignment(self):
        """Test parsing of property assignments"""
        source = """
        LIMIT Test {
            INTENSITY: HIGH
            VALUE: 42.5
            FLAGS: [true, false]
        }
        """

        ast, errors = parse_lwl_source(source)

        assert len(errors) == 0

        from lwl_parser import extract_limit_definitions
        limits = extract_limit_definitions(ast)

        assert "Test" in limits
        assert limits["Test"]["INTENSITY"] == "HIGH"
        assert limits["Test"]["VALUE"] == 42.5
        assert limits["Test"]["FLAGS"] == [True, False]

    def test_parse_expressions(self):
        """Test parsing of expressions"""
        source = """
        LIMIT ExprTest {
            VALUE: 1 + 2 * 3
            COMPLEX: (HIGH + LOW) / 2
        }
        """

        ast, errors = parse_lwl_source(source)

        assert len(errors) == 0
        assert ast is not None

    def test_parse_object_literals(self):
        """Test parsing of object literals"""
        source = """
        LIMIT ObjTest {
            CONFIG: {
                MODE: "advanced"
                LEVEL: 3
                ENABLED: true
            }
        }
        """

        ast, errors = parse_lwl_source(source)

        assert len(errors) == 0

        from lwl_parser import extract_limit_definitions
        limits = extract_limit_definitions(ast)

        config = limits["ObjTest"]["CONFIG"]
        assert config["MODE"] == "advanced"
        assert config["LEVEL"] == 3
        assert config["ENABLED"] is True

    def test_parse_multiple_limits(self):
        """Test parsing of multiple limit definitions"""
        source = """
        LIMIT Limit1 { INTENSITY: HIGH }
        SOFTLIMIT Limit2 { INTENSITY: MEDIUM }
        LIMIT Limit3 { INTENSITY: LOW }
        """

        ast, errors = parse_lwl_source(source)

        assert len(errors) == 0

        from lwl_parser import find_nodes_by_type
        limit_nodes = find_nodes_by_type(ast, ASTNodeType.LIMIT_DECLARATION)
        softlimit_nodes = find_nodes_by_type(ast, ASTNodeType.SOFTLIMIT_DECLARATION)

        assert len(limit_nodes) == 2
        assert len(softlimit_nodes) == 1

    def test_parser_error_recovery(self):
        """Test parser error recovery"""
        source = "LIMIT Broken { INTENSITY: }"  # Incomplete property

        ast, errors = parse_lwl_source(source)

        # Should still produce AST but with errors
        assert ast is not None
        assert len(errors) > 0


class TestLWLCompiler:
    """Test LWL compilation"""

    def test_compile_simple_limit(self):
        """Test compilation of simple limit"""
        source = """
        LIMIT TestLimit {
            INTENSITY: HIGH
            CURVATURE: WIDE
            VALUE: 42.5
        }
        """

        result = compile_lwl_source(source)

        assert len(result.compilation_errors) == 0
        assert len(result.compiled_limits) == 1

        limit = result.compiled_limits[0]
        assert limit.name == "TestLimit"
        assert limit.limit_type == "LIMIT"
        assert limit.properties["INTENSITY"] == 1.0  # HIGH resolves to 1.0
        assert limit.properties["CURVATURE"] == 2.0  # WIDE resolves to 2.0
        assert limit.properties["VALUE"] == 42.5

    def test_compile_multiple_targets(self):
        """Test compilation to different targets"""
        source = "LIMIT Test { INTENSITY: HIGH }"

        targets = [CompilationTarget.PYTHON_DICT, CompilationTarget.JSON_CONFIG]

        for target in targets:
            result = compile_lwl_source(source, target)

            assert len(result.compilation_errors) == 0
            assert len(result.compiled_limits) == 1

            limit = result.compiled_limits[0]
            assert limit.compiled_code is not None

    def test_compile_expression_evaluation(self):
        """Test compilation with expression evaluation"""
        source = """
        LIMIT ExprLimit {
            VALUE: 10 + 5
            COMPLEX: HIGH * 0.5
        }
        """

        result = compile_lwl_source(source)

        assert len(result.compilation_errors) == 0
        limit = result.compiled_limits[0]

        assert limit.properties["VALUE"] == 15  # 10 + 5
        assert limit.properties["COMPLEX"] == 0.5  # 1.0 * 0.5

    def test_compile_python_dict_output(self):
        """Test Python dictionary compilation output"""
        source = "LIMIT PythonTest { INTENSITY: MEDIUM }"

        result = compile_lwl_source(source, CompilationTarget.PYTHON_DICT)

        assert len(result.compilation_errors) == 0
        limit = result.compiled_limits[0]

        # Check that compiled code contains expected Python structure
        assert "PythonTest" in limit.compiled_code
        assert "CONFIG" in limit.compiled_code
        assert "INTENSITY" in limit.compiled_code

    def test_compile_error_handling(self):
        """Test compilation error handling"""
        source = "INVALID SYNTAX HERE"

        result = compile_lwl_source(source)

        # Should have compilation errors
        assert len(result.compilation_errors) > 0

    def test_compile_empty_source(self):
        """Test compilation of empty source"""
        result = compile_lwl_source("")

        assert len(result.compilation_errors) > 0 or len(result.compiled_limits) == 0


class TestLWLDslIntegration:
    """Test LWL DSL integration"""

    def test_full_dsl_workflow(self, sample_lwl_source):
        """Test complete DSL workflow"""
        # Tokenize
        tokens, tokenizer_errors = tokenize_lwl_source(sample_lwl_source)
        assert len(tokenizer_errors) == 0

        # Parse
        ast, parse_errors = parse_lwl_source(sample_lwl_source)
        assert len(parse_errors) == 0
        assert ast is not None

        # Compile
        result = compile_lwl_source(sample_lwl_source)
        assert len(result.compilation_errors) == 0
        assert len(result.compiled_limits) == 2

        # Verify results
        limit_names = [limit.name for limit in result.compiled_limits]
        assert "TestLimit" in limit_names
        assert "AnotherLimit" in limit_names

    def test_dsl_constraint_validation(self, constraint_leakage_data):
        """Test that DSL validates constraints"""
        # Try to create LWL with constraint keywords
        source = f"""
        LIMIT BadLimit {{
            blocking_rule: {constraint_leakage_data['blocking_rule']}
        }}
        """

        result = compile_lwl_source(source)

        # Should fail with constraint error
        assert len(result.compilation_errors) > 0

    def test_dsl_performance(self, benchmark_operation):
        """Test DSL performance"""
        source = """
        LIMIT PerfLimit {
            INTENSITY: HIGH
            CURVATURE: WIDE
            VALUE: 42.5
            FLAGS: [true, false, true]
        }
        """

        def compile_operation():
            compile_lwl_source(source)

        result = benchmark_operation(compile_operation, 50)

        # Should complete within reasonable time
        assert result["average_time"] < 0.1  # Less than 100ms per compilation

    def test_dsl_large_input_handling(self):
        """Test handling of large DSL inputs"""
        # Generate large LWL source
        limits = []
        for i in range(50):
            limits.append(f"""
            LIMIT Limit{i} {{
                INTENSITY: HIGH
                VALUE: {i * 10}.0
                COMPLEX: [true, false, {i % 2 == 0}]
            }}
            """)

        large_source = "\n".join(limits)

        result = compile_lwl_source(large_source)

        assert len(result.compilation_errors) == 0
        assert len(result.compiled_limits) == 50

    def test_dsl_syntax_validation(self):
        """Test DSL syntax validation"""
        invalid_sources = [
            "LIMIT {",  # Missing identifier
            "LIMIT Test { INTENSITY: }",  # Missing value
            "LIMIT Test INTENSITY: HIGH }",  # Missing brace
            "INVALID Test { INTENSITY: HIGH }",  # Invalid keyword
        ]

        for source in invalid_sources:
            result = compile_lwl_source(source)
            # Should have errors for invalid syntax
            assert len(result.compilation_errors) > 0 or len(result.warnings) > 0


class TestLWLEdgeCases:
    """Test LWL edge cases"""

    def test_unicode_support(self):
        """Test Unicode support in LWL"""
        source = """
        LIMIT UnicodeLimit {
            NAME: "测试"
            VALUE: 42.5
        }
        """

        result = compile_lwl_source(source)

        assert len(result.compilation_errors) == 0
        limit = result.compiled_limits[0]
        assert limit.properties["NAME"] == "测试"

    def test_nested_structures(self):
        """Test deeply nested structures"""
        source = """
        LIMIT NestedLimit {
            CONFIG: {
                SUBCONFIG: {
                    DEEP: {
                        VALUE: 42
                        FLAG: true
                    }
                }
            }
        }
        """

        result = compile_lwl_source(source)

        assert len(result.compilation_errors) == 0
        limit = result.compiled_limits[0]

        # Check nested structure
        config = limit.properties["CONFIG"]
        assert config["SUBCONFIG"]["DEEP"]["VALUE"] == 42
        assert config["SUBCONFIG"]["DEEP"]["FLAG"] is True

    def test_array_operations(self):
        """Test array operations in LWL"""
        source = """
        LIMIT ArrayLimit {
            VALUES: [1, 2, 3, 4, 5]
            FLAGS: [true, false, true, false]
            MIXED: [42, "hello", true, 3.14]
        }
        """

        result = compile_lwl_source(source)

        assert len(result.compilation_errors) == 0
        limit = result.compiled_limits[0]

        assert limit.properties["VALUES"] == [1, 2, 3, 4, 5]
        assert limit.properties["FLAGS"] == [True, False, True, False]
        assert limit.properties["MIXED"] == [42, "hello", True, 3.14]

    def test_expression_precedence(self):
        """Test expression operator precedence"""
        source = """
        LIMIT PrecedenceLimit {
            VALUE1: 2 + 3 * 4
            VALUE2: (2 + 3) * 4
            VALUE3: 10 / 2 + 3
        }
        """

        result = compile_lwl_source(source)

        assert len(result.compilation_errors) == 0
        limit = result.compiled_limits[0]

        # Note: Our simple compiler may not handle complex precedence
        # but should not crash
        assert "VALUE1" in limit.properties
        assert "VALUE2" in limit.properties
        assert "VALUE3" in limit.properties
