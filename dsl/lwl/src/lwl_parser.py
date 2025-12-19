"""
LIMIT-WITHOUT-CONSTRAINT ENGINE (LWCE)
======================================

LIMIT WITHOUT CONSTRAINT LANGUAGE (LWL) PARSER
==============================================

Parser for the Limit Without Constraint Language.
Converts LWL tokens into abstract syntax trees.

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
Lines of Code Target: 3,500 - 5,500
"""

from typing import List, Dict, Any, Optional, Union, Tuple
from dataclasses import dataclass, field
from enum import Enum
from lwl_tokenizer import Token, TokenType, LWLTokenizer, tokenize_lwl_source


class ASTNodeType(Enum):
    """Advanced AST node types for LWL with expanded language features"""
    # Core program structure
    PROGRAM = "PROGRAM"
    MODULE = "MODULE"
    NAMESPACE = "NAMESPACE"

    # Limit declarations with advanced features
    LIMIT_DECLARATION = "LIMIT_DECLARATION"
    SOFTLIMIT_DECLARATION = "SOFTLIMIT_DECLARATION"
    CONSTRAINTVOID_DECLARATION = "CONSTRAINTVOID_DECLARATION"
    INVARIANTLOCK_DECLARATION = "INVARIANTLOCK_DECLARATION"
    COMPRESSIONGRADIENT_DECLARATION = "COMPRESSIONGRADIENT_DECLARATION"
    FLOW_SIMULATION_DECLARATION = "FLOW_SIMULATION_DECLARATION"
    INTERFERENCE_PATTERN_DECLARATION = "INTERFERENCE_PATTERN_DECLARATION"
    FLEXURESHEAR_DECLARATION = "FLEXURESHEAR_DECLARATION"
    LIMITDEBT_DECLARATION = "LIMITDEBT_DECLARATION"
    FREEDOMBOUNDARY_DECLARATION = "FREEDOMBOUNDARY_DECLARATION"

    # Advanced property and expression types
    PROPERTY_ASSIGNMENT = "PROPERTY_ASSIGNMENT"
    COMPUTED_PROPERTY = "COMPUTED_PROPERTY"
    DYNAMIC_PROPERTY = "DYNAMIC_PROPERTY"
    INHERITED_PROPERTY = "INHERITED_PROPERTY"

    # Complex expressions and operations
    EXPRESSION = "EXPRESSION"
    TENSOR_EXPRESSION = "TENSOR_EXPRESSION"
    QUANTUM_EXPRESSION = "QUANTUM_EXPRESSION"
    STOCHASTIC_EXPRESSION = "STOCHASTIC_EXPRESSION"
    ADAPTIVE_EXPRESSION = "ADAPTIVE_EXPRESSION"

    # Language constructs
    IDENTIFIER = "IDENTIFIER"
    QUALIFIED_IDENTIFIER = "QUALIFIED_IDENTIFIER"
    LITERAL = "LITERAL"
    COMPLEX_LITERAL = "COMPLEX_LITERAL"
    QUATERNION_LITERAL = "QUATERNION_LITERAL"
    TENSOR_LITERAL = "TENSOR_LITERAL"

    # Operators with advanced mathematics
    BINARY_OP = "BINARY_OP"
    UNARY_OP = "UNARY_OP"
    TERNARY_OP = "TERNARY_OP"
    CHAIN_OP = "CHAIN_OP"
    TENSOR_OP = "TENSOR_OP"

    # Function and method calls
    FUNCTION_CALL = "FUNCTION_CALL"
    METHOD_CALL = "METHOD_CALL"
    GENERIC_FUNCTION_CALL = "GENERIC_FUNCTION_CALL"
    LAMBDA_FUNCTION = "LAMBDA_FUNCTION"

    # Data structures
    ARRAY_LITERAL = "ARRAY_LITERAL"
    OBJECT_LITERAL = "OBJECT_LITERAL"
    TUPLE_LITERAL = "TUPLE_LITERAL"
    SET_LITERAL = "SET_LITERAL"
    MAP_LITERAL = "MAP_LITERAL"

    # Control flow and advanced constructs
    IF_EXPRESSION = "IF_EXPRESSION"
    MATCH_EXPRESSION = "MATCH_EXPRESSION"
    PATTERN_MATCHING = "PATTERN_MATCHING"
    GUARD_EXPRESSION = "GUARD_EXPRESSION"

    # Type system
    TYPE_ANNOTATION = "TYPE_ANNOTATION"
    GENERIC_TYPE = "GENERIC_TYPE"
    UNION_TYPE = "UNION_TYPE"
    INTERSECTION_TYPE = "INTERSECTION_TYPE"

    # Advanced language features
    MACRO_DEFINITION = "MACRO_DEFINITION"
    MACRO_EXPANSION = "MACRO_EXPANSION"
    TEMPLATE_INSTANTIATION = "TEMPLATE_INSTANTIATION"
    METAPROGRAMMING_CONSTRUCT = "METAPROGRAMMING_CONSTRUCT"

    # Import and module system
    IMPORT_DECLARATION = "IMPORT_DECLARATION"
    EXPORT_DECLARATION = "EXPORT_DECLARATION"
    MODULE_DECLARATION = "MODULE_DECLARATION"

    # Error handling and recovery
    TRY_EXPRESSION = "TRY_EXPRESSION"
    CATCH_EXPRESSION = "CATCH_EXPRESSION"
    FINALLY_EXPRESSION = "FINALLY_EXPRESSION"

    # Concurrency and parallelism
    ASYNC_EXPRESSION = "ASYNC_EXPRESSION"
    AWAIT_EXPRESSION = "AWAIT_EXPRESSION"
    PARALLEL_EXPRESSION = "PARALLEL_EXPRESSION"
    CONCURRENT_EXPRESSION = "CONCURRENT_EXPRESSION"

    # Optimization and performance
    OPTIMIZATION_HINT = "OPTIMIZATION_HINT"
    PERFORMANCE_ANNOTATION = "PERFORMANCE_ANNOTATION"
    MEMORY_LAYOUT_HINT = "MEMORY_LAYOUT_HINT"

    # Documentation and metadata
    DOCUMENTATION_COMMENT = "DOCUMENTATION_COMMENT"
    METADATA_ANNOTATION = "METADATA_ANNOTATION"
    ATTRIBUTE_ANNOTATION = "ATTRIBUTE_ANNOTATION"

    # Advanced mathematical constructs
    DIFFERENTIAL_EQUATION = "DIFFERENTIAL_EQUATION"
    INTEGRAL_EXPRESSION = "INTEGRAL_EXPRESSION"
    SERIES_EXPANSION = "SERIES_EXPANSION"
    TRANSFORM_EXPRESSION = "TRANSFORM_EXPRESSION"

    # Quantum computing constructs
    QUBIT_DECLARATION = "QUBIT_DECLARATION"
    QUANTUM_GATE = "QUANTUM_GATE"
    QUANTUM_CIRCUIT = "QUANTUM_CIRCUIT"
    QUANTUM_MEASUREMENT = "QUANTUM_MEASUREMENT"

    # Neural network constructs
    NEURAL_LAYER = "NEURAL_LAYER"
    ACTIVATION_FUNCTION = "ACTIVATION_FUNCTION"
    LOSS_FUNCTION = "LOSS_FUNCTION"
    OPTIMIZER_DECLARATION = "OPTIMIZER_DECLARATION"

    # Simulation and modeling
    SIMULATION_MODEL = "SIMULATION_MODEL"
    PHYSICS_ENGINE = "PHYSICS_ENGINE"
    CHEMICAL_REACTION = "CHEMICAL_REACTION"
    BIOLOGICAL_MODEL = "BIOLOGICAL_MODEL"

    # Domain-specific constructs
    FINANCIAL_MODEL = "FINANCIAL_MODEL"
    ECONOMIC_MODEL = "ECONOMIC_MODEL"
    SOCIAL_MODEL = "SOCIAL_MODEL"
    ECOLOGICAL_MODEL = "ECOLOGICAL_MODEL"

    # Advanced error types
    COMPILATION_ERROR = "COMPILATION_ERROR"
    RUNTIME_ERROR = "RUNTIME_ERROR"
    OPTIMIZATION_ERROR = "OPTIMIZATION_ERROR"


@dataclass
class ASTNode:
    """Abstract Syntax Tree node"""
    node_type: ASTNodeType
    value: Any = None
    children: List['ASTNode'] = field(default_factory=list)
    attributes: Dict[str, Any] = field(default_factory=dict)
    line: int = 0
    column: int = 0

    def __repr__(self):
        return f"ASTNode({self.node_type.value}, {self.value}, children={len(self.children)})"


@dataclass
class ParseError:
    """Parser error information"""
    message: str
    line: int
    column: int
    expected: List[str] = field(default_factory=list)
    found: str = ""

    def __repr__(self):
        return f"ParseError: {self.message} at line {self.line}, column {self.column}"


class LWLParser:
    """
    Parser for the Limit Without Constraint Language (LWL).

    Converts token streams into abstract syntax trees representing
    LWL programs with limits, properties, and expressions.
    """

    def __init__(self):
        self.tokens: List[Token] = []
        self.current_token_index = 0
        self.errors: List[ParseError] = []
        self.ast: Optional[ASTNode] = None

    def parse(self, tokens: List[Token]) -> Tuple[Optional[ASTNode], List[ParseError]]:
        """
        Parse LWL tokens into an abstract syntax tree.

        Args:
            tokens: List of tokens from the tokenizer

        Returns:
            Tuple of (AST root node, parse errors)
        """
        self.tokens = tokens
        self.current_token_index = 0
        self.errors = []

        try:
            self.ast = self._parse_program()
        except Exception as e:
            self._add_error(f"Parse exception: {str(e)}")

        return self.ast, self.errors

    # =========================================================================
    # ADVANCED PARSING METHODS
    # =========================================================================

    def _parse_advanced_program(self) -> ASTNode:
        """Parse advanced LWL program with modules, namespaces, and imports"""
        program_node = ASTNode(
            node_type=ASTNodeType.PROGRAM,
            value="advanced_program",
            line=self._current_token().line if self.tokens else 1,
            column=self._current_token().column if self.tokens else 1
        )

        # Parse imports first
        while self._match(TokenType.IMPORT):
            import_node = self._parse_import_declaration()
            if import_node:
                program_node.children.append(import_node)

        # Parse module declarations
        while self._match(TokenType.MODULE):
            module_node = self._parse_module_declaration()
            if module_node:
                program_node.children.append(module_node)

        # Parse namespace declarations
        while self._match(TokenType.NAMESPACE):
            namespace_node = self._parse_namespace_declaration()
            if namespace_node:
                program_node.children.append(namespace_node)

        # Parse declarations
        while not self._is_at_end():
            declaration = self._parse_advanced_declaration()
            if declaration:
                program_node.children.append(declaration)

        return program_node

    def _parse_import_declaration(self) -> Optional[ASTNode]:
        """Parse import declaration"""
        import_node = ASTNode(
            node_type=ASTNodeType.IMPORT_DECLARATION,
            value="import",
            line=self._previous_token().line,
            column=self._previous_token().column
        )

        # Parse module path
        if self._match(TokenType.IDENTIFIER):
            module_path = self._parse_qualified_identifier()
            import_node.children.append(module_path)

        # Parse optional alias
        if self._match(TokenType.AS):
            if self._match(TokenType.IDENTIFIER):
                alias_node = ASTNode(
                    node_type=ASTNodeType.IDENTIFIER,
                    value=self._previous_token().value,
                    line=self._previous_token().line,
                    column=self._previous_token().column
                )
                import_node.children.append(alias_node)

        return import_node

    def _parse_module_declaration(self) -> Optional[ASTNode]:
        """Parse module declaration"""
        module_node = ASTNode(
            node_type=ASTNodeType.MODULE_DECLARATION,
            value="module",
            line=self._previous_token().line,
            column=self._previous_token().column
        )

        # Parse module name
        if self._match(TokenType.IDENTIFIER):
            name_node = ASTNode(
                node_type=ASTNodeType.IDENTIFIER,
                value=self._previous_token().value,
                line=self._previous_token().line,
                column=self._previous_token().column
            )
            module_node.children.append(name_node)

        # Parse module body
        if self._match(TokenType.LBRACE):
            while not self._check(TokenType.RBRACE) and not self._is_at_end():
                declaration = self._parse_advanced_declaration()
                if declaration:
                    module_node.children.append(declaration)

            if not self._match(TokenType.RBRACE):
                self._add_error("Expected '}' after module body")

        return module_node

    def _parse_namespace_declaration(self) -> Optional[ASTNode]:
        """Parse namespace declaration"""
        namespace_node = ASTNode(
            node_type=ASTNodeType.NAMESPACE,
            value="namespace",
            line=self._previous_token().line,
            column=self._previous_token().column
        )

        # Parse namespace name
        if self._match(TokenType.IDENTIFIER):
            name_node = ASTNode(
                node_type=ASTNodeType.IDENTIFIER,
                value=self._previous_token().value,
                line=self._previous_token().line,
                column=self._previous_token().column
            )
            namespace_node.children.append(name_node)

        # Parse namespace body
        if self._match(TokenType.LBRACE):
            while not self._check(TokenType.RBRACE) and not self._is_at_end():
                declaration = self._parse_advanced_declaration()
                if declaration:
                    namespace_node.children.append(declaration)

            if not self._match(TokenType.RBRACE):
                self._add_error("Expected '}' after namespace body")

        return namespace_node

    def _parse_advanced_declaration(self) -> Optional[ASTNode]:
        """Parse advanced declaration types"""
        if self._match(TokenType.LIMIT):
            return self._parse_limit_declaration()
        elif self._match(TokenType.SOFTLIMIT):
            return self._parse_softlimit_declaration()
        elif self._match(TokenType.CONSTRAINTVOID):
            return self._parse_constraintvoid_declaration()
        elif self._match(TokenType.INVARIANTLOCK):
            return self._parse_invariantlock_declaration()
        elif self._match(TokenType.COMPRESSIONGRADIENT):
            return self._parse_compressiongradient_declaration()
        elif self._match(TokenType.FLOWSIMULATION):
            return self._parse_flowsimulation_declaration()
        elif self._match(TokenType.INTERFERENCEPATTERN):
            return self._parse_interferencepattern_declaration()
        elif self._match(TokenType.FLEXURESHEAR):
            return self._parse_flexureshear_declaration()
        elif self._match(TokenType.LIMITDEBT):
            return self._parse_limitdebt_declaration()
        elif self._match(TokenType.FREEDOMBOUNDARY):
            return self._parse_freedomboundary_declaration()
        elif self._match(TokenType.FUNCTION):
            return self._parse_function_declaration()
        elif self._match(TokenType.MACRO):
            return self._parse_macro_declaration()
        elif self._match(TokenType.TYPE):
            return self._parse_type_declaration()
        else:
            self._add_error(f"Expected declaration, found {self._current_token().type}")
            self._advance()
            return None

    def _parse_constraintvoid_declaration(self) -> Optional[ASTNode]:
        """Parse constraint void declaration"""
        void_node = ASTNode(
            node_type=ASTNodeType.CONSTRAINTVOID_DECLARATION,
            value="constraintvoid",
            line=self._previous_token().line,
            column=self._previous_token().column
        )

        # Parse name
        if self._match(TokenType.IDENTIFIER):
            name_node = ASTNode(
                node_type=ASTNodeType.IDENTIFIER,
                value=self._previous_token().value,
                line=self._previous_token().line,
                column=self._previous_token().column
            )
            void_node.children.append(name_node)

        # Parse properties
        if self._match(TokenType.LBRACE):
            while not self._check(TokenType.RBRACE) and not self._is_at_end():
                if self._check(TokenType.IDENTIFIER):
                    property_node = self._parse_property_assignment()
                    if property_node:
                        void_node.children.append(property_node)
                else:
                    self._advance()

            if not self._match(TokenType.RBRACE):
                self._add_error("Expected '}' after constraint void properties")

        return void_node

    def _parse_invariantlock_declaration(self) -> Optional[ASTNode]:
        """Parse invariant lock declaration"""
        lock_node = ASTNode(
            node_type=ASTNodeType.INVARIANTLOCK_DECLARATION,
            value="invariantlock",
            line=self._previous_token().line,
            column=self._previous_token().column
        )

        # Parse name
        if self._match(TokenType.IDENTIFIER):
            name_node = ASTNode(
                node_type=ASTNodeType.IDENTIFIER,
                value=self._previous_token().value,
                line=self._previous_token().line,
                column=self._previous_token().column
            )
            lock_node.children.append(name_node)

        # Parse properties
        if self._match(TokenType.LBRACE):
            while not self._check(TokenType.RBRACE) and not self._is_at_end():
                if self._check(TokenType.IDENTIFIER):
                    property_node = self._parse_property_assignment()
                    if property_node:
                        lock_node.children.append(property_node)
                else:
                    self._advance()

            if not self._match(TokenType.RBRACE):
                self._add_error("Expected '}' after invariant lock properties")

        return lock_node

    def _parse_compressiongradient_declaration(self) -> Optional[ASTNode]:
        """Parse compression gradient declaration"""
        gradient_node = ASTNode(
            node_type=ASTNodeType.COMPRESSIONGRADIENT_DECLARATION,
            value="compressiongradient",
            line=self._previous_token().line,
            column=self._previous_token().column
        )

        # Parse name
        if self._match(TokenType.IDENTIFIER):
            name_node = ASTNode(
                node_type=ASTNodeType.IDENTIFIER,
                value=self._previous_token().value,
                line=self._previous_token().line,
                column=self._previous_token().column
            )
            gradient_node.children.append(name_node)

        # Parse properties
        if self._match(TokenType.LBRACE):
            while not self._check(TokenType.RBRACE) and not self._is_at_end():
                if self._check(TokenType.IDENTIFIER):
                    property_node = self._parse_property_assignment()
                    if property_node:
                        gradient_node.children.append(property_node)
                else:
                    self._advance()

            if not self._match(TokenType.RBRACE):
                self._add_error("Expected '}' after compression gradient properties")

        return gradient_node

    def _parse_flowsimulation_declaration(self) -> Optional[ASTNode]:
        """Parse flow simulation declaration"""
        flow_node = ASTNode(
            node_type=ASTNodeType.FLOW_SIMULATION_DECLARATION,
            value="flowsimulation",
            line=self._previous_token().line,
            column=self._previous_token().column
        )

        # Parse name
        if self._match(TokenType.IDENTIFIER):
            name_node = ASTNode(
                node_type=ASTNodeType.IDENTIFIER,
                value=self._previous_token().value,
                line=self._previous_token().line,
                column=self._previous_token().column
            )
            flow_node.children.append(name_node)

        # Parse properties
        if self._match(TokenType.LBRACE):
            while not self._check(TokenType.RBRACE) and not self._is_at_end():
                if self._check(TokenType.IDENTIFIER):
                    property_node = self._parse_property_assignment()
                    if property_node:
                        flow_node.children.append(property_node)
                else:
                    self._advance()

            if not self._match(TokenType.RBRACE):
                self._add_error("Expected '}' after flow simulation properties")

        return flow_node

    def _parse_interferencepattern_declaration(self) -> Optional[ASTNode]:
        """Parse interference pattern declaration"""
        interference_node = ASTNode(
            node_type=ASTNodeType.INTERFERENCE_PATTERN_DECLARATION,
            value="interferencepattern",
            line=self._previous_token().line,
            column=self._previous_token().column
        )

        # Parse name
        if self._match(TokenType.IDENTIFIER):
            name_node = ASTNode(
                node_type=ASTNodeType.IDENTIFIER,
                value=self._previous_token().value,
                line=self._previous_token().line,
                column=self._previous_token().column
            )
            interference_node.children.append(name_node)

        # Parse properties
        if self._match(TokenType.LBRACE):
            while not self._check(TokenType.RBRACE) and not self._is_at_end():
                if self._check(TokenType.IDENTIFIER):
                    property_node = self._parse_property_assignment()
                    if property_node:
                        interference_node.children.append(property_node)
                else:
                    self._advance()

            if not self._match(TokenType.RBRACE):
                self._add_error("Expected '}' after interference pattern properties")

        return interference_node

    def _parse_flexureshear_declaration(self) -> Optional[ASTNode]:
        """Parse flexure shear declaration"""
        shear_node = ASTNode(
            node_type=ASTNodeType.FLEXURESHEAR_DECLARATION,
            value="flexureshear",
            line=self._previous_token().line,
            column=self._previous_token().column
        )

        # Parse name
        if self._match(TokenType.IDENTIFIER):
            name_node = ASTNode(
                node_type=ASTNodeType.IDENTIFIER,
                value=self._previous_token().value,
                line=self._previous_token().line,
                column=self._previous_token().column
            )
            shear_node.children.append(name_node)

        # Parse properties
        if self._match(TokenType.LBRACE):
            while not self._check(TokenType.RBRACE) and not self._is_at_end():
                if self._check(TokenType.IDENTIFIER):
                    property_node = self._parse_property_assignment()
                    if property_node:
                        shear_node.children.append(property_node)
                else:
                    self._advance()

            if not self._match(TokenType.RBRACE):
                self._add_error("Expected '}' after flexure shear properties")

        return shear_node

    def _parse_limitdebt_declaration(self) -> Optional[ASTNode]:
        """Parse limit debt declaration"""
        debt_node = ASTNode(
            node_type=ASTNodeType.LIMITDEBT_DECLARATION,
            value="limitdebt",
            line=self._previous_token().line,
            column=self._previous_token().column
        )

        # Parse name
        if self._match(TokenType.IDENTIFIER):
            name_node = ASTNode(
                node_type=ASTNodeType.IDENTIFIER,
                value=self._previous_token().value,
                line=self._previous_token().line,
                column=self._previous_token().column
            )
            debt_node.children.append(name_node)

        # Parse properties
        if self._match(TokenType.LBRACE):
            while not self._check(TokenType.RBRACE) and not self._is_at_end():
                if self._check(TokenType.IDENTIFIER):
                    property_node = self._parse_property_assignment()
                    if property_node:
                        debt_node.children.append(property_node)
                else:
                    self._advance()

            if not self._match(TokenType.RBRACE):
                self._add_error("Expected '}' after limit debt properties")

        return debt_node

    def _parse_freedomboundary_declaration(self) -> Optional[ASTNode]:
        """Parse freedom boundary declaration"""
        boundary_node = ASTNode(
            node_type=ASTNodeType.FREEDOMBOUNDARY_DECLARATION,
            value="freedomboundary",
            line=self._previous_token().line,
            column=self._previous_token().column
        )

        # Parse name
        if self._match(TokenType.IDENTIFIER):
            name_node = ASTNode(
                node_type=ASTNodeType.IDENTIFIER,
                value=self._previous_token().value,
                line=self._previous_token().line,
                column=self._previous_token().column
            )
            boundary_node.children.append(name_node)

        # Parse properties
        if self._match(TokenType.LBRACE):
            while not self._check(TokenType.RBRACE) and not self._is_at_end():
                if self._check(TokenType.IDENTIFIER):
                    property_node = self._parse_property_assignment()
                    if property_node:
                        boundary_node.children.append(property_node)
                else:
                    self._advance()

            if not self._match(TokenType.RBRACE):
                self._add_error("Expected '}' after freedom boundary properties")

        return boundary_node

    def _parse_function_declaration(self) -> Optional[ASTNode]:
        """Parse function declaration"""
        function_node = ASTNode(
            node_type=ASTNodeType.FUNCTION_DECLARATION,
            value="function",
            line=self._previous_token().line,
            column=self._previous_token().column
        )

        # Parse function name
        if self._match(TokenType.IDENTIFIER):
            name_node = ASTNode(
                node_type=ASTNodeType.IDENTIFIER,
                value=self._previous_token().value,
                line=self._previous_token().line,
                column=self._previous_token().column
            )
            function_node.children.append(name_node)

        # Parse parameters
        if self._match(TokenType.LPAREN):
            parameters = self._parse_parameter_list()
            function_node.children.extend(parameters)

            if not self._match(TokenType.RPAREN):
                self._add_error("Expected ')' after function parameters")

        # Parse return type annotation (optional)
        if self._match(TokenType.COLON):
            return_type = self._parse_type_annotation()
            if return_type:
                function_node.children.append(return_type)

        # Parse function body
        if self._match(TokenType.LBRACE):
            body_statements = self._parse_statement_list()
            function_node.children.extend(body_statements)

            if not self._match(TokenType.RBRACE):
                self._add_error("Expected '}' after function body")

        return function_node

    def _parse_macro_declaration(self) -> Optional[ASTNode]:
        """Parse macro declaration"""
        macro_node = ASTNode(
            node_type=ASTNodeType.MACRO_DEFINITION,
            value="macro",
            line=self._previous_token().line,
            column=self._previous_token().column
        )

        # Parse macro name
        if self._match(TokenType.IDENTIFIER):
            name_node = ASTNode(
                node_type=ASTNodeType.IDENTIFIER,
                value=self._previous_token().value,
                line=self._previous_token().line,
                column=self._previous_token().column
            )
            macro_node.children.append(name_node)

        # Parse macro parameters
        if self._match(TokenType.LPAREN):
            parameters = self._parse_parameter_list()
            macro_node.children.extend(parameters)

            if not self._match(TokenType.RPAREN):
                self._add_error("Expected ')' after macro parameters")

        # Parse macro body
        if self._match(TokenType.LBRACE):
            body_tokens = self._parse_macro_body()
            macro_node.children.extend(body_tokens)

            if not self._match(TokenType.RBRACE):
                self._add_error("Expected '}' after macro body")

        return macro_node

    def _parse_type_declaration(self) -> Optional[ASTNode]:
        """Parse type declaration"""
        type_node = ASTNode(
            node_type=ASTNodeType.TYPE_DECLARATION,
            value="type",
            line=self._previous_token().line,
            column=self._previous_token().column
        )

        # Parse type name
        if self._match(TokenType.IDENTIFIER):
            name_node = ASTNode(
                node_type=ASTNodeType.IDENTIFIER,
                value=self._previous_token().value,
                line=self._previous_token().line,
                column=self._previous_token().column
            )
            type_node.children.append(name_node)

        # Parse type definition
        if self._match(TokenType.EQUALS):
            type_definition = self._parse_type_expression()
            if type_definition:
                type_node.children.append(type_definition)

        return type_node

    def _parse_qualified_identifier(self) -> ASTNode:
        """Parse qualified identifier (e.g., module.submodule.name)"""
        identifier_node = ASTNode(
            node_type=ASTNodeType.QUALIFIED_IDENTIFIER,
            value="qualified_identifier",
            line=self._current_token().line,
            column=self._current_token().column
        )

        # Parse first part
        if self._match(TokenType.IDENTIFIER):
            part_node = ASTNode(
                node_type=ASTNodeType.IDENTIFIER,
                value=self._previous_token().value,
                line=self._previous_token().line,
                column=self._previous_token().column
            )
            identifier_node.children.append(part_node)

        # Parse additional parts separated by dots
        while self._match(TokenType.DOT):
            if self._match(TokenType.IDENTIFIER):
                part_node = ASTNode(
                    node_type=ASTNodeType.IDENTIFIER,
                    value=self._previous_token().value,
                    line=self._previous_token().line,
                    column=self._previous_token().column
                )
                identifier_node.children.append(part_node)

        return identifier_node

    def _parse_tensor_expression(self) -> Optional[ASTNode]:
        """Parse tensor expression"""
        tensor_node = ASTNode(
            node_type=ASTNodeType.TENSOR_EXPRESSION,
            value="tensor_expression",
            line=self._current_token().line,
            column=self._current_token().column
        )

        # Parse tensor operations and dimensions
        if self._match(TokenType.LBRACKET):
            dimensions = []
            while not self._check(TokenType.RBRACKET) and not self._is_at_end():
                if self._check(TokenType.NUMBER):
                    dim_expr = self._parse_expression()
                    if dim_expr:
                        dimensions.append(dim_expr)
                    if not self._match(TokenType.COMMA):
                        break
                else:
                    break

            if self._match(TokenType.RBRACKET):
                tensor_node.children.extend(dimensions)

                # Parse tensor operations
                if self._match(TokenType.IDENTIFIER):
                    op_name = self._previous_token().value
                    if op_name in ['reshape', 'transpose', 'dot', 'matmul', 'einsum']:
                        operation_node = ASTNode(
                            node_type=ASTNodeType.TENSOR_OP,
                            value=op_name,
                            line=self._previous_token().line,
                            column=self._previous_token().column
                        )
                        tensor_node.children.append(operation_node)

        return tensor_node

    def _parse_quantum_expression(self) -> Optional[ASTNode]:
        """Parse quantum expression"""
        quantum_node = ASTNode(
            node_type=ASTNodeType.QUANTUM_EXPRESSION,
            value="quantum_expression",
            line=self._current_token().line,
            column=self._current_token().column
        )

        # Parse quantum operations
        if self._match(TokenType.IDENTIFIER):
            op_name = self._previous_token().value
            if op_name in ['hadamard', 'pauli_x', 'pauli_y', 'pauli_z', 'cnot', 'toffoli']:
                gate_node = ASTNode(
                    node_type=ASTNodeType.QUANTUM_GATE,
                    value=op_name,
                    line=self._previous_token().line,
                    column=self._previous_token().column
                )
                quantum_node.children.append(gate_node)

        return quantum_node

    def _parse_lambda_function(self) -> Optional[ASTNode]:
        """Parse lambda function expression"""
        lambda_node = ASTNode(
            node_type=ASTNodeType.LAMBDA_FUNCTION,
            value="lambda",
            line=self._previous_token().line,
            column=self._previous_token().column
        )

        # Parse parameters
        if self._match(TokenType.LPAREN):
            parameters = self._parse_parameter_list()
            lambda_node.children.extend(parameters)

            if not self._match(TokenType.RPAREN):
                self._add_error("Expected ')' after lambda parameters")

        # Parse arrow
        if not self._match(TokenType.ARROW):
            self._add_error("Expected '->' in lambda expression")

        # Parse body
        body_expr = self._parse_expression()
        if body_expr:
            lambda_node.children.append(body_expr)

        return lambda_node

    def _parse_if_expression(self) -> Optional[ASTNode]:
        """Parse if expression"""
        if_node = ASTNode(
            node_type=ASTNodeType.IF_EXPRESSION,
            value="if",
            line=self._previous_token().line,
            column=self._previous_token().column
        )

        # Parse condition
        condition = self._parse_expression()
        if condition:
            if_node.children.append(condition)

        # Parse then branch
        if self._match(TokenType.THEN):
            then_expr = self._parse_expression()
            if then_expr:
                if_node.children.append(then_expr)

        # Parse else branch
        if self._match(TokenType.ELSE):
            else_expr = self._parse_expression()
            if else_expr:
                if_node.children.append(else_expr)

        return if_node

    def _parse_match_expression(self) -> Optional[ASTNode]:
        """Parse match expression"""
        match_node = ASTNode(
            node_type=ASTNodeType.MATCH_EXPRESSION,
            value="match",
            line=self._previous_token().line,
            column=self._previous_token().column
        )

        # Parse value to match
        match_value = self._parse_expression()
        if match_value:
            match_node.children.append(match_value)

        # Parse match cases
        if self._match(TokenType.LBRACE):
            while not self._check(TokenType.RBRACE) and not self._is_at_end():
                if self._match(TokenType.CASE):
                    case_pattern = self._parse_pattern()
                    if self._match(TokenType.ARROW):
                        case_expr = self._parse_expression()
                        if case_pattern and case_expr:
                            case_node = ASTNode(
                                node_type=ASTNodeType.PATTERN_MATCHING,
                                value="case",
                                line=self._previous_token().line,
                                column=self._previous_token().column
                            )
                            case_node.children.extend([case_pattern, case_expr])
                            match_node.children.append(case_node)

            if not self._match(TokenType.RBRACE):
                self._add_error("Expected '}' after match expression")

        return match_node

    def _parse_pattern(self) -> Optional[ASTNode]:
        """Parse pattern for pattern matching"""
        # Simplified pattern parsing - would be much more sophisticated in production
        if self._match(TokenType.IDENTIFIER):
            pattern_node = ASTNode(
                node_type=ASTNodeType.IDENTIFIER,
                value=self._previous_token().value,
                line=self._previous_token().line,
                column=self._previous_token().column
            )
            return pattern_node

        return None

    def _parse_parameter_list(self) -> List[ASTNode]:
        """Parse parameter list"""
        parameters = []

        while not self._check(TokenType.RPAREN) and not self._is_at_end():
            if self._match(TokenType.IDENTIFIER):
                param_node = ASTNode(
                    node_type=ASTNodeType.IDENTIFIER,
                    value=self._previous_token().value,
                    line=self._previous_token().line,
                    column=self._previous_token().column
                )
                parameters.append(param_node)

                # Parse optional type annotation
                if self._match(TokenType.COLON):
                    type_annotation = self._parse_type_annotation()
                    if type_annotation:
                        param_node.children.append(type_annotation)

                if not self._match(TokenType.COMMA):
                    break
            else:
                break

        return parameters

    def _parse_type_annotation(self) -> Optional[ASTNode]:
        """Parse type annotation"""
        if self._match(TokenType.IDENTIFIER):
            type_node = ASTNode(
                node_type=ASTNodeType.TYPE_ANNOTATION,
                value=self._previous_token().value,
                line=self._previous_token().line,
                column=self._previous_token().column
            )
            return type_node

        return None

    def _parse_type_expression(self) -> Optional[ASTNode]:
        """Parse type expression"""
        # Simplified type expression parsing
        if self._match(TokenType.IDENTIFIER):
            type_node = ASTNode(
                node_type=ASTNodeType.TYPE_ANNOTATION,
                value=self._previous_token().value,
                line=self._previous_token().line,
                column=self._previous_token().column
            )
            return type_node

        return None

    def _parse_statement_list(self) -> List[ASTNode]:
        """Parse list of statements"""
        statements = []

        while not self._check(TokenType.RBRACE) and not self._is_at_end():
            statement = self._parse_statement()
            if statement:
                statements.append(statement)

        return statements

    def _parse_statement(self) -> Optional[ASTNode]:
        """Parse individual statement"""
        # Simplified statement parsing - would include various statement types
        expr = self._parse_expression()
        return expr

    def _parse_macro_body(self) -> List[ASTNode]:
        """Parse macro body tokens"""
        body_tokens = []

        # Collect tokens until closing brace
        brace_count = 1
        while not self._is_at_end() and brace_count > 0:
            if self._match(TokenType.LBRACE):
                brace_count += 1
            elif self._match(TokenType.RBRACE):
                brace_count -= 1
            else:
                # Collect all other tokens
                token = self._current_token()
                token_node = ASTNode(
                    node_type=ASTNodeType.LITERAL,
                    value=token.value,
                    line=token.line,
                    column=token.column
                )
                body_tokens.append(token_node)
                self._advance()

        return body_tokens

    def _parse_program(self) -> ASTNode:
        """Parse complete LWL program"""
        program_node = ASTNode(
            node_type=ASTNodeType.PROGRAM,
            value="program",
            line=self._current_token().line if self.tokens else 1,
            column=self._current_token().column if self.tokens else 1
        )

        # Parse declarations
        while not self._is_at_end():
            if self._match(TokenType.LIMIT):
                limit_node = self._parse_limit_declaration()
                if limit_node:
                    program_node.children.append(limit_node)
            elif self._match(TokenType.SOFTLIMIT):
                softlimit_node = self._parse_softlimit_declaration()
                if softlimit_node:
                    program_node.children.append(softlimit_node)
            else:
                # Skip unrecognized tokens or add error
                if not self._is_at_end():
                    self._add_error(f"Unexpected token: {self._current_token().type.value}")
                    self._advance()

        return program_node

    def _parse_limit_declaration(self) -> Optional[ASTNode]:
        """Parse LIMIT declaration"""
        start_token = self._previous_token()

        # Expect identifier
        if not self._match(TokenType.IDENTIFIER):
            self._add_error("Expected identifier after LIMIT")
            return None

        limit_name = self._previous_token().value

        # Expect left brace
        if not self._match(TokenType.LBRACE):
            self._add_error("Expected '{' after LIMIT identifier")
            return None

        # Create limit node
        limit_node = ASTNode(
            node_type=ASTNodeType.LIMIT_DECLARATION,
            value=limit_name,
            line=start_token.line,
            column=start_token.column
        )

        # Parse properties
        while not self._check(TokenType.RBRACE) and not self._is_at_end():
            if self._match(TokenType.IDENTIFIER):
                property_node = self._parse_property_assignment()
                if property_node:
                    limit_node.children.append(property_node)
            else:
                self._add_error(f"Expected property identifier, found {self._current_token().type.value}")
                self._advance()

        # Expect right brace
        if not self._match(TokenType.RBRACE):
            self._add_error("Expected '}' to close LIMIT declaration")

        return limit_node

    def _parse_softlimit_declaration(self) -> Optional[ASTNode]:
        """Parse SOFTLIMIT declaration"""
        start_token = self._previous_token()

        # Expect identifier
        if not self._match(TokenType.IDENTIFIER):
            self._add_error("Expected identifier after SOFTLIMIT")
            return None

        softlimit_name = self._previous_token().value

        # Expect left brace
        if not self._match(TokenType.LBRACE):
            self._add_error("Expected '{' after SOFTLIMIT identifier")
            return None

        # Create softlimit node
        softlimit_node = ASTNode(
            node_type=ASTNodeType.SOFTLIMIT_DECLARATION,
            value=softlimit_name,
            line=start_token.line,
            column=start_token.column
        )

        # Parse properties
        while not self._check(TokenType.RBRACE) and not self._is_at_end():
            if self._match(TokenType.IDENTIFIER):
                property_node = self._parse_property_assignment()
                if property_node:
                    softlimit_node.children.append(property_node)
            else:
                self._add_error(f"Expected property identifier, found {self._current_token().type.value}")
                self._advance()

        # Expect right brace
        if not self._match(TokenType.RBRACE):
            self._add_error("Expected '}' to close SOFTLIMIT declaration")

        return softlimit_node

    def _parse_property_assignment(self) -> Optional[ASTNode]:
        """Parse property assignment (IDENTIFIER: expression)"""
        property_name = self._previous_token().value
        start_line = self._previous_token().line
        start_column = self._previous_token().column

        # Expect colon
        if not self._match(TokenType.COLON):
            self._add_error("Expected ':' after property identifier")
            return None

        # Parse expression
        expression = self._parse_expression()
        if not expression:
            self._add_error("Expected expression after ':'")
            return None

        # Create property assignment node
        property_node = ASTNode(
            node_type=ASTNodeType.PROPERTY_ASSIGNMENT,
            value=property_name,
            line=start_line,
            column=start_column
        )
        property_node.children.append(expression)

        return property_node

    def _parse_expression(self) -> Optional[ASTNode]:
        """Parse expression with operator precedence"""
        return self._parse_binary_expression()

    def _parse_binary_expression(self) -> Optional[ASTNode]:
        """Parse binary expressions with precedence"""
        left = self._parse_unary_expression()

        # Handle binary operators
        while self._match(TokenType.PLUS, TokenType.MINUS, TokenType.MULTIPLY, TokenType.DIVIDE,
                         TokenType.EQUALS, TokenType.NOT_EQUALS, TokenType.LESS_THAN,
                         TokenType.GREATER_THAN, TokenType.LESS_EQUAL, TokenType.GREATER_EQUAL,
                         TokenType.AND, TokenType.OR):

            operator = self._previous_token().value
            right = self._parse_unary_expression()

            if not right:
                self._add_error("Expected expression after binary operator")
                return left

            # Create binary operation node
            binary_node = ASTNode(
                node_type=ASTNodeType.BINARY_OP,
                value=operator,
                line=self._previous_token().line,
                column=self._previous_token().column
            )
            binary_node.children = [left, right]
            left = binary_node

        return left

    def _parse_unary_expression(self) -> Optional[ASTNode]:
        """Parse unary expressions"""
        if self._match(TokenType.NOT, TokenType.MINUS):
            operator = self._previous_token().value
            operand = self._parse_unary_expression()

            if not operand:
                self._add_error("Expected expression after unary operator")
                return None

            unary_node = ASTNode(
                node_type=ASTNodeType.UNARY_OP,
                value=operator,
                line=self._previous_token().line,
                column=self._previous_token().column
            )
            unary_node.children = [operand]
            return unary_node

        return self._parse_primary_expression()

    def _parse_primary_expression(self) -> Optional[ASTNode]:
        """Parse primary expressions (literals, identifiers, parentheses)"""
        if self._match(TokenType.IDENTIFIER):
            return ASTNode(
                node_type=ASTNodeType.IDENTIFIER,
                value=self._previous_token().value,
                line=self._previous_token().line,
                column=self._previous_token().column
            )

        elif self._match(TokenType.STRING, TokenType.NUMBER, TokenType.FLOAT):
            return ASTNode(
                node_type=ASTNodeType.LITERAL,
                value=self._previous_token().value,
                line=self._previous_token().line,
                column=self._previous_token().column
            )

        elif self._match(TokenType.LPAREN):
            # Parenthesized expression
            expression = self._parse_expression()
            if not self._match(TokenType.RPAREN):
                self._add_error("Expected ')' after expression")
            return expression

        elif self._match(TokenType.LBRACKET):
            # Array literal
            return self._parse_array_literal()

        elif self._match(TokenType.LBRACE):
            # Object literal (for complex property values)
            return self._parse_object_literal()

        else:
            self._add_error(f"Unexpected token in expression: {self._current_token().type.value}")
            return None

    def _parse_array_literal(self) -> Optional[ASTNode]:
        """Parse array literal [item1, item2, ...]"""
        array_node = ASTNode(
            node_type=ASTNodeType.ARRAY_LITERAL,
            value="array",
            line=self._previous_token().line,
            column=self._previous_token().column
        )

        # Parse array elements
        while not self._check(TokenType.RBRACKET) and not self._is_at_end():
            element = self._parse_expression()
            if element:
                array_node.children.append(element)

            if not self._match(TokenType.COMMA):
                break

        if not self._match(TokenType.RBRACKET):
            self._add_error("Expected ']' to close array literal")

        return array_node

    def _parse_object_literal(self) -> Optional[ASTNode]:
        """Parse object literal {key: value, ...}"""
        object_node = ASTNode(
            node_type=ASTNodeType.OBJECT_LITERAL,
            value="object",
            line=self._previous_token().line,
            column=self._previous_token().column
        )

        # Parse object properties
        while not self._check(TokenType.RBRACE) and not self._is_at_end():
            if self._match(TokenType.IDENTIFIER):
                prop_name = self._previous_token().value

                if self._match(TokenType.COLON):
                    prop_value = self._parse_expression()
                    if prop_value:
                        # Create property node
                        prop_node = ASTNode(
                            node_type=ASTNodeType.PROPERTY_ASSIGNMENT,
                            value=prop_name,
                            line=self._previous_token().line,
                            column=self._previous_token().column
                        )
                        prop_node.children.append(prop_value)
                        object_node.children.append(prop_node)

                    if not self._match(TokenType.COMMA):
                        break
                else:
                    self._add_error("Expected ':' after property name")
            else:
                self._add_error("Expected property name")

        if not self._match(TokenType.RBRACE):
            self._add_error("Expected '}' to close object literal")

        return object_node

    # Token navigation methods
    def _current_token(self) -> Token:
        """Get current token"""
        if self.current_token_index >= len(self.tokens):
            return self.tokens[-1] if self.tokens else Token(TokenType.EOF, "", 0, 0)
        return self.tokens[self.current_token_index]

    def _previous_token(self) -> Token:
        """Get previous token"""
        if self.current_token_index > 0:
            return self.tokens[self.current_token_index - 1]
        return self.tokens[0] if self.tokens else Token(TokenType.EOF, "", 0, 0)

    def _advance(self) -> Token:
        """Advance to next token"""
        if not self._is_at_end():
            self.current_token_index += 1
        return self._previous_token()

    def _match(self, *token_types: TokenType) -> bool:
        """Check if current token matches any of the given types"""
        for token_type in token_types:
            if self._check(token_type):
                self._advance()
                return True
        return False

    def _check(self, token_type: TokenType) -> bool:
        """Check if current token is of given type"""
        if self._is_at_end():
            return token_type == TokenType.EOF
        return self._current_token().type == token_type

    def _is_at_end(self) -> bool:
        """Check if at end of token stream"""
        return self.current_token_index >= len(self.tokens) or \
               self._current_token().type == TokenType.EOF

    def _add_error(self, message: str, expected: List[str] = None, found: str = None):
        """Add a parse error"""
        current_token = self._current_token()
        error = ParseError(
            message=message,
            line=current_token.line,
            column=current_token.column,
            expected=expected or [],
            found=found or current_token.type.value
        )
        self.errors.append(error)


# =============================================================================
# AST UTILITY FUNCTIONS
# =============================================================================

def print_ast(node: ASTNode, indent: int = 0):
    """Print formatted AST"""
    prefix = "  " * indent
    print(f"{prefix}{node.node_type.value}: {node.value}")

    if node.attributes:
        for key, value in node.attributes.items():
            print(f"{prefix}  @{key}: {value}")

    for child in node.children:
        print_ast(child, indent + 1)


def traverse_ast(node: ASTNode, visitor_func):
    """Traverse AST with visitor function"""
    visitor_func(node)
    for child in node.children:
        traverse_ast(child, visitor_func)


def find_nodes_by_type(node: ASTNode, node_type: ASTNodeType) -> List[ASTNode]:
    """Find all nodes of specific type in AST"""
    results = []

    def visitor(n):
        if n.node_type == node_type:
            results.append(n)

    traverse_ast(node, visitor)
    return results


def extract_limit_definitions(ast: ASTNode) -> Dict[str, Dict[str, Any]]:
    """Extract limit definitions from AST"""
    limits = {}

    limit_nodes = find_nodes_by_type(ast, ASTNodeType.LIMIT_DECLARATION)
    softlimit_nodes = find_nodes_by_type(ast, ASTNodeType.SOFTLIMIT_DECLARATION)

    for node in limit_nodes + softlimit_nodes:
        limit_name = node.value
        properties = {}

        for child in node.children:
            if child.node_type == ASTNodeType.PROPERTY_ASSIGNMENT:
                prop_name = child.value
                if child.children:
                    prop_value = extract_expression_value(child.children[0])
                    properties[prop_name] = prop_value

        limits[limit_name] = properties

    return limits


def extract_expression_value(node: ASTNode) -> Any:
    """Extract value from expression node"""
    if node.node_type == ASTNodeType.LITERAL:
        value = node.value
        # Try to convert to appropriate type
        if value.replace('.', '').isdigit():
            return float(value) if '.' in value else int(value)
        elif (value.startswith('"') and value.endswith('"')) or \
             (value.startswith("'") and value.endswith("'")):
            return value[1:-1]  # Remove quotes
        return value

    elif node.node_type == ASTNodeType.IDENTIFIER:
        return node.value

    elif node.node_type == ASTNodeType.ARRAY_LITERAL:
        return [extract_expression_value(child) for child in node.children]

    elif node.node_type == ASTNodeType.OBJECT_LITERAL:
        obj = {}
        for child in node.children:
            if child.node_type == ASTNodeType.PROPERTY_ASSIGNMENT:
                prop_name = child.value
                if child.children:
                    prop_value = extract_expression_value(child.children[0])
                    obj[prop_name] = prop_value
        return obj

    elif node.node_type == ASTNodeType.BINARY_OP:
        if len(node.children) >= 2:
            left = extract_expression_value(node.children[0])
            right = extract_expression_value(node.children[1])
            op = node.value

            # Simple evaluation for basic operations
            if op == '+':
                return left + right if isinstance(left, (int, float)) and isinstance(right, (int, float)) else f"{left}+{right}"
            elif op == '-':
                return left - right if isinstance(left, (int, float)) and isinstance(right, (int, float)) else f"{left}-{right}"
            elif op == '*':
                return left * right if isinstance(left, (int, float)) and isinstance(right, (int, float)) else f"{left}*{right}"
            elif op == '/':
                return left / right if isinstance(left, (int, float)) and isinstance(right, (int, float)) and right != 0 else f"{left}/{right}"

        return f"binary_op({node.value})"

    elif node.node_type == ASTNodeType.UNARY_OP:
        if node.children:
            operand = extract_expression_value(node.children[0])
            op = node.value
            if op == '-':
                return -operand if isinstance(operand, (int, float)) else f"-{operand}"
            elif op == '!':
                return not operand if isinstance(operand, bool) else f"!{operand}"
        return f"unary_op({node.value})"

    return f"complex_expression({node.node_type.value})"


def validate_ast(ast: ASTNode) -> List[str]:
    """Validate AST structure"""
    errors = []

    # Check for required program structure
    if ast.node_type != ASTNodeType.PROGRAM:
        errors.append("Root node must be PROGRAM")

    # Check limit declarations
    limit_nodes = find_nodes_by_type(ast, ASTNodeType.LIMIT_DECLARATION)
    softlimit_nodes = find_nodes_by_type(ast, ASTNodeType.SOFTLIMIT_DECLARATION)

    for node in limit_nodes + softlimit_nodes:
        if not node.value:
            errors.append("Limit declaration missing name")

        # Check properties
        for child in node.children:
            if child.node_type == ASTNodeType.PROPERTY_ASSIGNMENT:
                if not child.children:
                    errors.append(f"Property '{child.value}' missing value")

    return errors


def optimize_ast(ast: ASTNode) -> ASTNode:
    """Optimize AST structure"""
    # Simple optimization: remove redundant nodes
    optimized = ast  # Placeholder for optimization logic
    return optimized


def serialize_ast(ast: ASTNode) -> Dict[str, Any]:
    """Serialize AST to dictionary"""
    return {
        "node_type": ast.node_type.value,
        "value": ast.value,
        "children": [serialize_ast(child) for child in ast.children],
        "attributes": ast.attributes.copy(),
        "line": ast.line,
        "column": ast.column
    }


def deserialize_ast(data: Dict[str, Any]) -> ASTNode:
    """Deserialize AST from dictionary"""
    node = ASTNode(
        node_type=ASTNodeType(data["node_type"]),
        value=data["value"],
        attributes=data["attributes"],
        line=data["line"],
        column=data["column"]
    )
    node.children = [deserialize_ast(child) for child in data["children"]]
    return node


def count_ast_nodes(ast: ASTNode) -> Dict[str, int]:
    """Count AST nodes by type"""
    counts = {}

    def counter(node):
        node_type = node.node_type.value
        counts[node_type] = counts.get(node_type, 0) + 1

    traverse_ast(ast, counter)
    return counts


def get_ast_depth(ast: ASTNode) -> int:
    """Get maximum depth of AST"""
    if not ast.children:
        return 1

    return 1 + max(get_ast_depth(child) for child in ast.children)


def extract_ast_paths(ast: ASTNode, current_path: List[str] = None) -> List[List[str]]:
    """Extract all paths through AST"""
    if current_path is None:
        current_path = []

    paths = []
    current_path.append(ast.node_type.value)

    if not ast.children:
        paths.append(current_path.copy())
    else:
        for child in ast.children:
            child_paths = extract_ast_paths(child, current_path.copy())
            paths.extend(child_paths)

    return paths


# =============================================================================
# PARSER TESTING AND DEMONSTRATION
# =============================================================================

def parse_lwl_source(source: str) -> Tuple[Optional[ASTNode], List[ParseError]]:
    """Parse LWL source code into AST"""
    # Tokenize
    tokens, tokenizer_errors = tokenize_lwl_source(source)

    if tokenizer_errors:
        # Convert tokenizer errors to parse errors
        parse_errors = [ParseError(
            message=err.message,
            line=err.line,
            column=err.column
        ) for err in tokenizer_errors]
        return None, parse_errors

    # Parse
    parser = LWLParser()
    ast, parse_errors = parser.parse(tokens)

    return ast, parse_errors


def main():
    """
    Main execution function for the LWL Parser.
    Demonstrates parser functionality with sample LWL code.
    """
    print("LIMIT-WITHOUT-CONSTRAINT ENGINE - LWL PARSER v10× ULTRA SCALE")
    print("=" * 60)

    # Sample LWL code
    sample_lwl = '''
    LIMIT MyLimit {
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

    SOFTLIMIT AnotherLimit {
        INTENSITY: MEDIUM + LOW
        CURVATURE: NORMAL
    }
    '''

    print("Sample LWL Code:")
    print(sample_lwl)
    print()

    # Parse
    ast, errors = parse_lwl_source(sample_lwl)

    if errors:
        print("Parse Errors:")
        for error in errors:
            print(f"  {error}")
        print()
    else:
        print("Parse successful!")
        print()

        if ast:
            print("Abstract Syntax Tree:")
            print_ast(ast)
            print()

            # Extract limit definitions
            limits = extract_limit_definitions(ast)
            print("Extracted Limit Definitions:")
            for name, properties in limits.items():
                print(f"  {name}: {properties}")
            print()

            # Validate AST
            validation_errors = validate_ast(ast)
            if validation_errors:
                print("Validation Errors:")
                for error in validation_errors:
                    print(f"  - {error}")
            else:
                print("AST validation passed.")

            # AST statistics
            node_counts = count_ast_nodes(ast)
            print(f"\nAST Statistics: {node_counts}")
            print(f"AST Depth: {get_ast_depth(ast)}")


if __name__ == "__main__":
    main()
