import streamlit as st
import sys
from pathlib import Path

# Add project root to path
sys.path.append(str(Path(__file__).parent))

from analyzers.static_analyzer import StaticAnalyzer
from analyzers.security_checker import SecurityChecker
from analyzers.ml_analyzer import MLAnalyzer
from utils.report_generator import ReportGenerator
import pandas as pd

# Page config
st.set_page_config(
    page_title="AI Code Review Assistant",
    page_icon="🤖",
    layout="wide"
)

# Custom CSS
st.markdown("""
    <style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
    }
    </style>
""", unsafe_allow_html=True)

# Header
st.markdown('<div class="main-header">🤖 AI Code Review Assistant</div>', unsafe_allow_html=True)
st.markdown("**Automated code analysis tool for bug detection, security checks, and code quality improvements**")

# Sidebar
with st.sidebar:
    st.header("⚙️ Settings")
    
    analysis_options = st.multiselect(
        "Select Analysis Types:",
        ["Static Analysis", "Security Check", "Bug Detection"],
        default=["Static Analysis", "Security Check", "Bug Detection"]
    )
    
    st.markdown("---")
    st.markdown("### 📊 About")
    st.info("""
    This tool analyzes your Python code for:
    - Code quality issues
    - Security vulnerabilities
    - Potential bugs
    - Best practice violations
    """)
    
    st.markdown("### 👨‍💻 Created By")
    st.write("BSc CS Final Year Project")

# Main content
col1, col2 = st.columns([2, 1])

with col1:
    st.subheader("📝 Paste Your Code Here")
    code_input = st.text_area(
        "Python Code:",
        height=400,
        placeholder="# Paste your Python code here...\n\ndef example_function():\n    pass",
        label_visibility="collapsed"
    )

with col2:
    st.subheader("📤 Or Upload File")
    uploaded_file = st.file_uploader("Choose a Python file", type=['py'])
    
    if uploaded_file is not None:
        code_input = uploaded_file.read().decode('utf-8')
        st.success(f"✅ Loaded: {uploaded_file.name}")

# Sample code button
if st.button("📋 Load Sample Code"):
    code_input = """
import os

password = "hardcoded123"  # Security issue

def calculate_total(items):
    total = 0
    for item in items:
        for detail in item:  # Nested loop
            for x in detail:  # Triple nested!
                total += x
    return total

def processData(user_input):  # Naming issue
    result = eval(user_input)  # Dangerous!
    return result

file = open('data.txt', 'r')  # Resource leak
data = file.read()

while True:  # Potential infinite loop
    print("Running")
"""
    st.rerun()

# Analyze button
if st.button("🔍 Analyze Code", type="primary", use_container_width=True):
    if not code_input or code_input.strip() == "":
        st.error("⚠️ Please provide code to analyze!")
    else:
        with st.spinner("🔄 Analyzing your code..."):
            # Initialize analyzers
            static_analyzer = StaticAnalyzer()
            security_checker = SecurityChecker()
            ml_analyzer = MLAnalyzer()
            
            # Run analyses
            static_issues = static_analyzer.analyze(code_input) if "Static Analysis" in analysis_options else []
            security_issues = security_checker.analyze(code_input) if "Security Check" in analysis_options else []
            ml_issues = ml_analyzer.analyze(code_input) if "Bug Detection" in analysis_options else []
            
            # Generate report
            summary = ReportGenerator.generate_summary(static_issues, security_issues, ml_issues)
            
            st.success("✅ Analysis Complete!")
            
            # Display summary metrics
            st.markdown("---")
            st.subheader("📊 Analysis Summary")
            
            metric_cols = st.columns(4)
            with metric_cols[0]:
                st.metric("Total Issues", summary['total_issues'])
            with metric_cols[1]:
                st.metric("Critical", summary['severity_breakdown']['CRITICAL'], 
                         delta=None, delta_color="inverse")
            with metric_cols[2]:
                st.metric("High", summary['severity_breakdown']['HIGH'])
            with metric_cols[3]:
                st.metric("Medium/Low", 
                         summary['severity_breakdown']['MEDIUM'] + summary['severity_breakdown']['LOW'])
            
            # Detailed results in tabs
            st.markdown("---")
            tab1, tab2, tab3, tab4 = st.tabs(["🔒 Security", "📈 Code Quality", "🐛 Potential Bugs", "📄 Full Report"])
            
            with tab1:
                st.subheader("🔒 Security Vulnerabilities")
                if security_issues:
                    for issue in security_issues:
                        severity_color = {
                            'CRITICAL': '🔴',
                            'HIGH': '🟠',
                            'MEDIUM': '🟡',
                            'LOW': '🟢'
                        }.get(issue['severity'], '⚪')
                        
                        with st.expander(f"{severity_color} {issue['type']} - Line {issue['line']}"):
                            st.warning(f"**Message:** {issue['message']}")
                            st.info(f"**Suggestion:** {issue['suggestion']}")
                else:
                    st.success("✅ No security vulnerabilities detected!")
            
            with tab2:
                st.subheader("📈 Code Quality Issues")
                if static_issues:
                    for issue in static_issues:
                        severity_color = {
                            'CRITICAL': '🔴',
                            'HIGH': '🟠',
                            'MEDIUM': '🟡',
                            'LOW': '🟢'
                        }.get(issue['severity'], '⚪')
                        
                        with st.expander(f"{severity_color} {issue['type']} - Line {issue['line']}"):
                            st.warning(f"**Message:** {issue['message']}")
                            st.info(f"**Suggestion:** {issue['suggestion']}")
                else:
                    st.success("✅ No code quality issues detected!")
            
            with tab3:
                st.subheader("🐛 Potential Bugs")
                if ml_issues:
                    for issue in ml_issues:
                        severity_color = {
                            'CRITICAL': '🔴',
                            'HIGH': '🟠',
                            'MEDIUM': '🟡',
                            'LOW': '🟢'
                        }.get(issue['severity'], '⚪')
                        
                        confidence = issue.get('confidence', 0) * 100
                        
                        with st.expander(f"{severity_color} {issue['type']} - Line {issue['line']} (Confidence: {confidence:.0f}%)"):
                            st.warning(f"**Message:** {issue['message']}")
                            st.info(f"**Suggestion:** {issue['suggestion']}")
                else:
                    st.success("✅ No potential bugs detected!")
            
            with tab4:
                st.subheader("📄 Complete Report")
                
                # Combine all issues into DataFrame
                all_dfs = []
                if security_issues:
                    all_dfs.append(ReportGenerator.create_dataframe(security_issues, "Security"))
                if static_issues:
                    all_dfs.append(ReportGenerator.create_dataframe(static_issues, "Quality"))
                if ml_issues:
                    all_dfs.append(ReportGenerator.create_dataframe(ml_issues, "Bugs"))
                
                if all_dfs:
                    combined_df = pd.concat(all_dfs, ignore_index=True)
                    st.dataframe(combined_df, use_container_width=True)
                    
                    # Download button
                    csv = combined_df.to_csv(index=False)
                    st.download_button(
                        label="📥 Download Report (CSV)",
                        data=csv,
                        file_name=f"code_review_report_{summary['timestamp'].replace(' ', '_')}.csv",
                        mime="text/csv"
                    )
                else:
                    st.info("No issues found - your code looks good!")

# Footer
st.markdown("---")
st.markdown("""
<div style='text-align: center; color: #666; padding: 2rem;'>
    <p>🤖 AI Code Review Assistant | Built with Streamlit & Python</p>
    <p>For educational purposes - BSc CS Final Year Project</p>
</div>
""", unsafe_allow_html=True)


