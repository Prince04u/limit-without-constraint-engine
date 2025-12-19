"""
LWL DSL TESTS
=============

Comprehensive tests for the Limit Without Constraint Language DSL.

Tests cover:
- Tokenization
- Parsing
- Compilation
- Error handling
- Integration scenarios

Author: LWCE Core Team
Version: 10× ULTRA SCALE
"""

import unittest
import numpy as np
from lwl_tokenizer import LWLTokenizer, tokenize_lwl_source, TokenType
from lwl_parser import LWLParser, parse_lwl_source, ASTNodeType
from lwl_compiler import LWLCompiler, compile_lwl_source, CompilationTarget, CompilationResult


class TestLWLTokenizer(unittest.TestCase):
    """Test LWL tokenizer functionality"""

    def setUp(self):
        self.tokenizer = LWLTokenizer()

    def test_basic_tokenization(self):
        """Test basic tokenization"""
        source = "LIMIT MyLimit { INTENSITY: HIGH }"
        tokens, errors = self.tokenizer.tokenize(source)

        self.assertEqual(len(errors), 0)
        self.assertGreater(len(tokens), 0)

        # Check for expected tokens
        token_types = [token.type for token in tokens if token.type != TokenType.EOF]
        self.assertIn(TokenType.LIMIT, token_types)
        self.assertIn(TokenType.IDENTIFIER, token_types)
        self.assertIn(TokenType.LBRACE, token_types)
        self.assertIn(TokenType.RBRACE, token_types)

    def test_keyword_recognition(self):
        """Test keyword recognition"""
        source = "LIMIT SOFTLIMIT CONSTRAINTVOID"
        tokens, errors = self.tokenizer.tokenize(source)

        self.assertEqual(len(errors), 0)
        token_values = [token.value for token in tokens if token.type != TokenType.EOF]
        self.assertIn("LIMIT", token_values)
        self.assertIn("SOFTLIMIT", token_values)

    def test_literal_parsing(self):
        """Test literal parsing"""
        source = 'VALUE: 42.5 "hello" true'
        tokens, errors = self.tokenizer.tokenize(source)

        self.assertEqual(len(errors), 0)
        literals = [token for token in tokens if token.type in [TokenType.NUMBER, TokenType.FLOAT, TokenType.STRING]]
        self.assertGreater(len(literals), 0)

    def test_operator_recognition(self):
        """Test operator recognition"""
        source = "INTENSITY: HIGH + LOW"
        tokens, errors = self.tokenizer.tokenize(source)

        self.assertEqual(len(errors), 0)
        operators = [token for token in tokens if token.type == TokenType.PLUS]
        self.assertGreater(len(operators), 0)


class TestLWLParser(unittest.TestCase):
    """Test LWL parser functionality"""

    def setUp(self):
        self.parser = LWLParser()

    def test_basic_parsing(self):
        """Test basic parsing"""
        source = """
        LIMIT MyLimit {
            INTENSITY: HIGH
            CURVATURE: WIDE
        }
        """

        ast, errors = parse_lwl_source(source)

        self.assertEqual(len(errors), 0)
        self.assertIsNotNone(ast)
        self.assertEqual(ast.node_type, ASTNodeType.PROGRAM)

    def test_limit_declaration_parsing(self):
        """Test limit declaration parsing"""
        source = "LIMIT TestLimit { INTENSITY: MEDIUM }"

        ast, errors = parse_lwl_source(source)

        self.assertEqual(len(errors), 0)
        self.assertIsNotNone(ast)

        # Check for limit declaration
        from lwl_parser import find_nodes_by_type
        limit_nodes = find_nodes_by_type(ast, ASTNodeType.LIMIT_DECLARATION)
        self.assertEqual(len(limit_nodes), 1)
        self.assertEqual(limit_nodes[0].value, "TestLimit")

    def test_property_assignment_parsing(self):
        """Test property assignment parsing"""
        source = """
        LIMIT Test {
            INTENSITY: HIGH
            VALUE: 42.5
            FLAGS: [true, false]
        }
        """

        ast, errors = parse_lwl_source(source)

        self.assertEqual(len(errors), 0)
        self.assertIsNotNone(ast)

        # Check properties
        from lwl_parser import extract_limit_definitions
        limits = extract_limit_definitions(ast)
        self.assertIn("Test", limits)
        self.assertIn("INTENSITY", limits["Test"])
        self.assertIn("VALUE", limits["Test"])

    def test_expression_parsing(self):
        """Test expression parsing"""
        source = "LIMIT Test { VALUE: 1 + 2 * 3 }"

        ast, errors = parse_lwl_source(source)

        self.assertEqual(len(errors), 0)
        self.assertIsNotNone(ast)

    def test_error_handling(self):
        """Test error handling"""
        source = "LIMIT { INTENSITY: }"  # Invalid syntax

        ast, errors = parse_lwl_source(source)

        # Should have errors but not crash
        self.assertIsNotNone(ast)  # AST might still be generated partially


class TestLWLCompiler(unittest.TestCase):
    """Test LWL compiler functionality"""

    def setUp(self):
        self.compiler = LWLCompiler()

    def test_basic_compilation(self):
        """Test basic compilation"""
        source = """
        LIMIT MyLimit {
            INTENSITY: HIGH
            CURVATURE: WIDE
        }
        """

        result = compile_lwl_source(source)

        self.assertEqual(len(result.compilation_errors), 0)
        self.assertGreater(len(result.compiled_limits), 0)

        limit = result.compiled_limits[0]
        self.assertEqual(limit.name, "MyLimit")
        self.assertEqual(limit.limit_type, "LIMIT")
        self.assertIn("INTENSITY", limit.properties)

    def test_property_compilation(self):
        """Test property compilation"""
        source = """
        LIMIT Test {
            INTENSITY: HIGH
            VALUE: 42.5
            FLAGS: [true, false]
        }
        """

        result = compile_lwl_source(source)

        self.assertEqual(len(result.compilation_errors), 0)
        limit = result.compiled_limits[0]

        self.assertEqual(limit.properties["INTENSITY"], 1.0)  # HIGH = 1.0
        self.assertEqual(limit.properties["VALUE"], 42.5)
        self.assertEqual(limit.properties["FLAGS"], [True, False])

    def test_multiple_limits_compilation(self):
        """Test multiple limits compilation"""
        source = """
        LIMIT Limit1 { INTENSITY: HIGH }
        SOFTLIMIT Limit2 { INTENSITY: MEDIUM }
        """

        result = compile_lwl_source(source)

        self.assertEqual(len(result.compilation_errors), 0)
        self.assertEqual(len(result.compiled_limits), 2)

        limit_names = [limit.name for limit in result.compiled_limits]
        self.assertIn("Limit1", limit_names)
        self.assertIn("Limit2", limit_names)

    def test_compilation_targets(self):
        """Test different compilation targets"""
        source = "LIMIT Test { INTENSITY: HIGH }"

        for target in CompilationTarget:
            result = compile_lwl_source(source, target)
            self.assertEqual(len(result.compilation_errors), 0)
            self.assertGreater(len(result.compiled_limits), 0)

            limit = result.compiled_limits[0]
            self.assertIsNotNone(limit.compiled_code)

    def test_expression_compilation(self):
        """Test expression compilation"""
        source = """
        LIMIT Test {
            VALUE: 1 + 2
            COMPLEX: HIGH * 0.5
        }
        """

        result = compile_lwl_source(source)

        self.assertEqual(len(result.compilation_errors), 0)
        limit = result.compiled_limits[0]

        # Check if expressions were evaluated
        self.assertIsInstance(limit.properties.get("VALUE"), (int, float))

    def test_error_compilation(self):
        """Test compilation error handling"""
        source = "INVALID SYNTAX HERE"

        result = compile_lwl_source(source)

        # Should have compilation errors
        self.assertGreater(len(result.compilation_errors), 0)


class TestLWLDslIntegration(unittest.TestCase):
    """Test LWL DSL integration scenarios"""

    def test_complete_workflow(self):
        """Test complete LWL workflow"""
        source = """
        LIMIT ComplexLimit {
            INTENSITY: HIGH
            CURVATURE: WIDE
            DOMAIN: SOFT
            VALUE: 42.5
            FLAGS: [true, false, true]
            CONFIG: {
                MODE: "advanced"
                LEVEL: 3
            }
        }

        SOFTLIMIT SimpleLimit {
            INTENSITY: MEDIUM
            CURVATURE: NORMAL
        }
        """

        # Tokenize
        tokens, tokenizer_errors = tokenize_lwl_source(source)
        self.assertEqual(len(tokenizer_errors), 0)

        # Parse
        ast, parse_errors = parse_lwl_source(source)
        self.assertEqual(len(parse_errors), 0)
        self.assertIsNotNone(ast)

        # Compile
        result = compile_lwl_source(source, CompilationTarget.PYTHON_DICT)
        self.assertEqual(len(result.compilation_errors), 0)
        self.assertEqual(len(result.compiled_limits), 2)

        # Verify compiled limits
        limit_names = [limit.name for limit in result.compiled_limits]
        self.assertIn("ComplexLimit", limit_names)
        self.assertIn("SimpleLimit", limit_names)

        complex_limit = next(l for l in result.compiled_limits if l.name == "ComplexLimit")
        self.assertEqual(complex_limit.properties["INTENSITY"], 1.0)
        self.assertEqual(complex_limit.properties["VALUE"], 42.5)
        self.assertEqual(complex_limit.properties["FLAGS"], [True, False, True])

    def test_large_limit_set(self):
        """Test compilation of large limit sets"""
        # Generate multiple limits
        limits_source = []
        for i in range(10):
            limits_source.append(f"""
            LIMIT Limit{i} {{
                INTENSITY: HIGH
                VALUE: {i * 10}.0
            }}
            """)

        source = "\n".join(limits_source)

        result = compile_lwl_source(source)

        self.assertEqual(len(result.compilation_errors), 0)
        self.assertEqual(len(result.compiled_limits), 10)

    def test_compilation_optimization(self):
        """Test compilation optimization"""
        source = """
        LIMIT Optimized {
            INTENSITY: HIGH
            CURVATURE: NORMAL  // Default value
            VALUE: 100.0
        }
        """

        result = compile_lwl_source(source)

        self.assertEqual(len(result.compilation_errors), 0)
        limit = result.compiled_limits[0]

        # Should have properties
        self.assertIn("INTENSITY", limit.properties)
        self.assertIn("VALUE", limit.properties)


if __name__ == '__main__':
    unittest.main()
