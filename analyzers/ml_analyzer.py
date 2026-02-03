import re

class MLAnalyzer:
    """
    Simplified ML analyzer using pattern matching.
    For production, you'd use actual ML models like CodeBERT.
    """
    
    def __init__(self):
        self.bug_patterns = []
    
    def analyze(self, code):
        """Detect common bug patterns"""
        self.bug_patterns = []
        
        self.check_exception_handling(code)
        self.check_resource_leaks(code)
        self.check_infinite_loops(code)
        self.check_null_pointer(code)
        self.check_type_errors(code)
        
        return self.bug_patterns
    
    def check_exception_handling(self, code):
        """Check for bare except clauses"""
        matches = re.finditer(r'except\s*:', code)
        for match in matches:
            line_num = code[:match.start()].count('\n') + 1
            self.bug_patterns.append({
                'type': 'Poor Exception Handling',
                'severity': 'MEDIUM',
                'line': line_num,
                'message': 'Bare except clause detected',
                'suggestion': 'Specify exception types (e.g., except ValueError:)',
                'confidence': 0.85
            })
    
    def check_resource_leaks(self, code):
        """Check for file operations without proper closing"""
        # Check for open() without 'with' statement
        if re.search(r'\bopen\s*\([^)]+\)', code) and not re.search(r'with\s+open\s*\(', code):
            matches = re.finditer(r'\bopen\s*\([^)]+\)', code)
            for match in matches:
                # Check if it's not in a with statement
                context = code[max(0, match.start()-50):match.start()]
                if 'with' not in context:
                    line_num = code[:match.start()].count('\n') + 1
                    self.bug_patterns.append({
                        'type': 'Resource Leak',
                        'severity': 'HIGH',
                        'line': line_num,
                        'message': 'File opened without using context manager',
                        'suggestion': 'Use "with open(...) as f:" to ensure proper closure',
                        'confidence': 0.90
                    })
    
    def check_infinite_loops(self, code):
        """Check for potential infinite loops"""
        # Simple heuristic: while True without break
        pattern = r'while\s+True\s*:'
        matches = re.finditer(pattern, code)
        
        for match in matches:
            # Check if there's a break statement in the next 200 characters
            snippet = code[match.end():match.end()+200]
            if 'break' not in snippet and 'return' not in snippet:
                line_num = code[:match.start()].count('\n') + 1
                self.bug_patterns.append({
                    'type': 'Potential Infinite Loop',
                    'severity': 'HIGH',
                    'line': line_num,
                    'message': 'while True without visible break/return',
                    'suggestion': 'Ensure loop has proper exit condition',
                    'confidence': 0.65
                })
    
    def check_null_pointer(self, code):
        """Check for potential None reference errors"""
        # Look for dict access without get() or checking
        patterns = [
            r'\w+\[["\'][^"\']+["\']\]',  # dict['key']
        ]
        
        for pattern in patterns:
            matches = re.finditer(pattern, code)
            for match in matches:
                line_num = code[:match.start()].count('\n') + 1
                # Check if there's no preceding if statement checking for None
                context = code[max(0, match.start()-100):match.start()]
                if 'if' not in context and 'get(' not in match.group():
                    self.bug_patterns.append({
                        'type': 'Potential KeyError',
                        'severity': 'MEDIUM',
                        'line': line_num,
                        'message': 'Dictionary access without safety check',
                        'suggestion': 'Use .get() method or check key existence first',
                        'confidence': 0.60
                    })
                    break  # One warning per code block is enough
    
    def check_type_errors(self, code):
        """Check for potential type mismatches"""
        # String concatenation with non-strings
        if re.search(r'["\'][^"\']*["\']\s*\+\s*\w+(?!\s*["\'])', code):
            matches = re.finditer(r'["\'][^"\']*["\']\s*\+\s*\w+', code)
            for match in matches:
                line_num = code[:match.start()].count('\n') + 1
                self.bug_patterns.append({
                    'type': 'Potential TypeError',
                    'severity': 'MEDIUM',
                    'line': line_num,
                    'message': 'String concatenation with potential non-string',
                    'suggestion': 'Use f-strings or str() conversion',
                    'confidence': 0.70
                })