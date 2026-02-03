import ast
import re
from radon.complexity import cc_visit
from radon.metrics import mi_visit, h_visit

class StaticAnalyzer:
    def __init__(self):
        self.issues = []
    
    def analyze(self, code):
        """Main analysis function"""
        self.issues = []
        
        try:
            # Parse code to AST
            tree = ast.parse(code)
            
            # Run different checks
            self.check_complexity(code)
            self.check_code_smells(tree)
            self.check_naming_conventions(tree)
            self.check_duplicate_code(code)
            
            return self.issues
        except SyntaxError as e:
            return [{
                'type': 'Syntax Error',
                'severity': 'CRITICAL',
                'line': e.lineno,
                'message': str(e),
                'suggestion': 'Fix syntax errors before proceeding'
            }]
    
    def check_complexity(self, code):
        """Check cyclomatic complexity"""
        try:
            complexity_results = cc_visit(code)
            
            for item in complexity_results:
                if item.complexity > 10:
                    self.issues.append({
                        'type': 'High Complexity',
                        'severity': 'MEDIUM',
                        'line': item.lineno,
                        'function': item.name,
                        'complexity': item.complexity,
                        'message': f"Function '{item.name}' has complexity {item.complexity}",
                        'suggestion': 'Break down into smaller functions (recommended: < 10)'
                    })
                elif item.complexity > 7:
                    self.issues.append({
                        'type': 'Moderate Complexity',
                        'severity': 'LOW',
                        'line': item.lineno,
                        'function': item.name,
                        'complexity': item.complexity,
                        'message': f"Function '{item.name}' has complexity {item.complexity}",
                        'suggestion': 'Consider refactoring for better readability'
                    })
        except Exception as e:
            pass
    
    def check_code_smells(self, tree):
        """Detect common code smells"""
        for node in ast.walk(tree):
            # Long function detection
            if isinstance(node, ast.FunctionDef):
                body_lines = len(node.body)
                if body_lines > 50:
                    self.issues.append({
                        'type': 'Long Function',
                        'severity': 'MEDIUM',
                        'line': node.lineno,
                        'function': node.name,
                        'message': f"Function '{node.name}' has {body_lines} statements",
                        'suggestion': 'Functions should ideally be < 50 lines'
                    })
            
            # Too many parameters
            if isinstance(node, ast.FunctionDef):
                param_count = len(node.args.args)
                if param_count > 5:
                    self.issues.append({
                        'type': 'Too Many Parameters',
                        'severity': 'LOW',
                        'line': node.lineno,
                        'function': node.name,
                        'message': f"Function '{node.name}' has {param_count} parameters",
                        'suggestion': 'Consider using a configuration object or reducing parameters'
                    })
            
            # Nested loops (performance issue)
            if isinstance(node, ast.For):
                for child in ast.walk(node):
                    if child != node and isinstance(child, ast.For):
                        self.issues.append({
                            'type': 'Nested Loops',
                            'severity': 'MEDIUM',
                            'line': node.lineno,
                            'message': 'Deeply nested loops detected',
                            'suggestion': 'Consider optimization or refactoring for O(n²) complexity'
                        })
                        break
    
    def check_naming_conventions(self, tree):
        """Check PEP 8 naming conventions"""
        for node in ast.walk(tree):
            # Function names should be snake_case
            if isinstance(node, ast.FunctionDef):
                if not re.match(r'^[a-z_][a-z0-9_]*$', node.name) and not node.name.startswith('__'):
                    self.issues.append({
                        'type': 'Naming Convention',
                        'severity': 'LOW',
                        'line': node.lineno,
                        'message': f"Function '{node.name}' doesn't follow snake_case convention",
                        'suggestion': 'Use lowercase with underscores (e.g., my_function)'
                    })
            
            # Class names should be PascalCase
            if isinstance(node, ast.ClassDef):
                if not re.match(r'^[A-Z][a-zA-Z0-9]*$', node.name):
                    self.issues.append({
                        'type': 'Naming Convention',
                        'severity': 'LOW',
                        'line': node.lineno,
                        'message': f"Class '{node.name}' doesn't follow PascalCase convention",
                        'suggestion': 'Use PascalCase (e.g., MyClass)'
                    })
    
    def check_duplicate_code(self, code):
        """Simple duplicate code detection"""
        lines = code.split('\n')
        line_map = {}
        
        for i, line in enumerate(lines):
            stripped = line.strip()
            if len(stripped) > 20 and not stripped.startswith('#'):
                if stripped in line_map:
                    self.issues.append({
                        'type': 'Duplicate Code',
                        'severity': 'LOW',
                        'line': i + 1,
                        'message': f'Duplicate code found (also at line {line_map[stripped] + 1})',
                        'suggestion': 'Extract into a reusable function'
                    })
                else:
                    line_map[stripped] = i
