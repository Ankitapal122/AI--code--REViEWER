import pandas as pd
from datetime import datetime

class ReportGenerator:
    @staticmethod
    def generate_summary(static_issues, security_issues, ml_issues):
        """Generate analysis summary"""
        total_issues = len(static_issues) + len(security_issues) + len(ml_issues)
        
        # Count by severity
        all_issues = static_issues + security_issues + ml_issues
        severity_count = {
            'CRITICAL': sum(1 for i in all_issues if i.get('severity') == 'CRITICAL'),
            'HIGH': sum(1 for i in all_issues if i.get('severity') == 'HIGH'),
            'MEDIUM': sum(1 for i in all_issues if i.get('severity') == 'MEDIUM'),
            'LOW': sum(1 for i in all_issues if i.get('severity') == 'LOW'),
        }
        
        return {
            'total_issues': total_issues,
            'static_analysis': len(static_issues),
            'security_vulnerabilities': len(security_issues),
            'potential_bugs': len(ml_issues),
            'severity_breakdown': severity_count,
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }
    
    @staticmethod
    def create_dataframe(issues, category):
        """Convert issues to pandas DataFrame"""
        if not issues:
            return pd.DataFrame()
        
        df_data = []
        for issue in issues:
            df_data.append({
                'Category': category,
                'Type': issue.get('type', 'Unknown'),
                'Severity': issue.get('severity', 'N/A'),
                'Line': issue.get('line', 'N/A'),
                'Message': issue.get('message', ''),
                'Suggestion': issue.get('suggestion', '')
            })
        
        return pd.DataFrame(df_data)