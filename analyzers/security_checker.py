import re

class SecurityChecker:
    def __init__(self):
        self.vulnerabilities = []
    
    def analyze(self, code):
        """Check for security vulnerabilities"""
        self.vulnerabilities = []
        
        self.check_hardcoded_secrets(code)
        self.check_sql_injection(code)
        self.check_command_injection(code)
        self.check_eval_usage(code)
        self.check_pickle_usage(code)
        
        return self.vulnerabilities
    
    def check_hardcoded_secrets(self, code):
        """Detect hardcoded passwords, API keys, tokens"""
        patterns = [
            (r'password\s*=\s*["\'][^"\']+["\']', 'Hardcoded Password'),
            (r'api[_-]?key\s*=\s*["\'][^"\']+["\']', 'Hardcoded API Key'),
            (r'secret[_-]?key\s*=\s*["\'][^"\']+["\']', 'Hardcoded Secret Key'),
            (r'token\s*=\s*["\'][^"\']+["\']', 'Hardcoded Token'),
            (r'aws[_-]?access[_-]?key', 'AWS Access Key'),
        ]
        
        for pattern, vuln_type in patterns:
            matches = re.finditer(pattern, code, re.IGNORECASE)
            for match in matches:
                line_num = code[:match.start()].count('\n') + 1
                self.vulnerabilities.append({
                    'type': vuln_type,
                    'severity': 'CRITICAL',
                    'line': line_num,
                    'message': f'{vuln_type} detected in code',
                    'suggestion': 'Use environment variables or secure vault services'
                })
    
    def check_sql_injection(self, code):
        """Detect potential SQL injection vulnerabilities"""
        patterns = [
            r'execute\s*\([^)]*\+[^)]*\)',
            r'executemany\s*\([^)]*\+[^)]*\)',
            r'cursor\.execute\s*\([^)]*%[^)]*\)',
            r'\.raw\s*\([^)]*\+[^)]*\)',
        ]
        
        for pattern in patterns:
            matches = re.finditer(pattern, code, re.IGNORECASE)
            for match in matches:
                line_num = code[:match.start()].count('\n') + 1
                self.vulnerabilities.append({
                    'type': 'SQL Injection Risk',
                    'severity': 'CRITICAL',
                    'line': line_num,
                    'message': 'Potential SQL injection vulnerability',
                    'suggestion': 'Use parameterized queries or ORM methods'
                })
    
    def check_command_injection(self, code):
        """Detect command injection risks"""
        patterns = [
            r'os\.system\s*\([^)]*\+',
            r'subprocess\.call\s*\([^)]*\+',
            r'subprocess\.run\s*\([^)]*shell\s*=\s*True',
        ]
        
        for pattern in patterns:
            matches = re.finditer(pattern, code, re.IGNORECASE)
            for match in matches:
                line_num = code[:match.start()].count('\n') + 1
                self.vulnerabilities.append({
                    'type': 'Command Injection Risk',
                    'severity': 'HIGH',
                    'line': line_num,
                    'message': 'Potential command injection vulnerability',
                    'suggestion': 'Avoid shell=True and validate all inputs'
                })
    
    def check_eval_usage(self, code):
        """Detect dangerous eval() usage"""
        if re.search(r'\beval\s*\(', code):
            matches = re.finditer(r'\beval\s*\(', code)
            for match in matches:
                line_num = code[:match.start()].count('\n') + 1
                self.vulnerabilities.append({
                    'type': 'Dangerous Function Usage',
                    'severity': 'HIGH',
                    'line': line_num,
                    'message': 'Use of eval() detected',
                    'suggestion': 'Avoid eval() - use ast.literal_eval() or safer alternatives'
                })
    
    def check_pickle_usage(self, code):
        """Detect insecure pickle usage"""
        if re.search(r'pickle\.loads?\s*\(', code):
            matches = re.finditer(r'pickle\.loads?\s*\(', code)
            for match in matches:
                line_num = code[:match.start()].count('\n') + 1
                self.vulnerabilities.append({
                    'type': 'Insecure Deserialization',
                    'severity': 'MEDIUM',
                    'line': line_num,
                    'message': 'Pickle usage detected',
                    'suggestion': 'Only unpickle data from trusted sources or use JSON'
                })