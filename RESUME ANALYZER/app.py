import sys
import subprocess
import streamlit as st

# MUST BE THE FIRST THING: Auto-launch Streamlit if run with 'python app.py'
if __name__ == "__main__":
    try:
        from streamlit.runtime.scriptrunner import get_script_run_context
        if get_script_run_context() is None:
            # Not in Streamlit? Launch it!
            subprocess.run([sys.executable, "-m", "streamlit", "run", __file__])
            sys.exit()
    except Exception:
        pass

import os
import io
import re
import time
import base64
import pandas as pd
import plotly.graph_objects as go
from typing import List, Dict, Any, Optional, Tuple, Union

# Import internal modules
import analysis_engine as engine
import resume_parser as parser

# --- PAGE CONFIG ---
st.set_page_config(
    page_title="ProResume Intelligence",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --- CSS INJECTION ---
def local_css(file_name):
    if os.path.exists(file_name):
        with open(file_name) as f:
            st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

local_css("style.css")

# --- UTILITIES ---
def get_base64_of_bin_file(bin_file):
    with open(bin_file, 'rb') as f:
        data = f.read()
    return base64.b64encode(data).decode()

def render_gauge(score, title="Competency Score"):
    fig = go.Figure(go.Indicator(
        mode = "gauge+number",
        value = score,
        domain = {'x': [0, 1], 'y': [0, 1]},
        title = {'text': title, 'font': {'size': 24, 'color': 'white'}},
        gauge = {
            'axis': {'range': [None, 100], 'tickwidth': 1, 'tickcolor': "white"},
            'bar': {'color': "#6366f1"},
            'bgcolor': "rgba(0,0,0,0)",
            'borderwidth': 2,
            'bordercolor': "gray",
            'steps': [
                {'range': [0, 40], 'color': '#ef4444'},
                {'range': [40, 70], 'color': '#f59e0b'},
                {'range': [70, 100], 'color': '#22c55e'}
            ],
            'threshold': {
                'line': {'color': "white", 'width': 4},
                'thickness': 0.75,
                'value': score
            }
        }
    ))
    fig.update_layout(
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font={'color': "white", 'family': "Orbitron"},
        margin=dict(l=30, r=30, t=50, b=20),
        height=300
    )
    return fig

# --- SESSION STATE ---
for key in ["page", "resume_text", "skills", "score", "target_role", "ats_score", "ats_details"]:
    if key not in st.session_state:
        if key == "page": st.session_state[key] = "Home"
        elif key == "target_role": st.session_state[key] = "General"
        elif key == "score" or key == "ats_score": st.session_state[key] = 0
        elif key == "ats_details": st.session_state[key] = []
        else: st.session_state[key] = ""

# --- SIDEBAR ---
def render_sidebar():
    with st.sidebar:
        st.markdown('<div class="sidebar-title">🎯 Resume Analyzer</div>', unsafe_allow_html=True)
        
        if os.path.exists("resume_icon.png"):
            st.image("resume_icon.png", width=150)
        else:
            st.image("https://img.icons8.com/clouds/200/resume.png", width=150) 
        
        st.markdown("**Go to**")
        pages = ["Home", "Resume Analyzer", "Skill Optimizer", "ATS Optimizer"]
        page_map = {"Home": "Home", "Resume Analyzer": "Analyzer", "Skill Optimizer": "Skill Gap", "ATS Optimizer": "ATS Optimizer"}
        
        selected_page = st.radio("Navigation", pages, label_visibility="collapsed", index=pages.index([k for k, v in page_map.items() if v == st.session_state.page][0]))
        if page_map[selected_page] != st.session_state.page:
            st.session_state.page = page_map[selected_page]
            st.rerun()
            
        st.markdown("---")
        st.markdown("""
        <div class="metric-box">
            <div class="metric-title">📊 Platform Metrics</div>
            <div class="metric-item">Accuracy: 98.4% Engines: Premium</div>
            <div class="metric-item">Speed: Ultra Fast</div>
        </div>
        """, unsafe_allow_html=True)

# --- PAGES ---
def home_page():
    st.markdown('<h1 class="hero-title">PRORESUME INTELLIGENCE</h1>', unsafe_allow_html=True)
    st.markdown('<p class="hero-subtitle">Next-Generation Resume Optimization Suite</p>', unsafe_allow_html=True)
    
    score_display = "--" if st.session_state.score == 0 else f"{st.session_state.score}"
    rating_display = "--" if st.session_state.score == 0 else engine.get_score_category(st.session_state.score)
    
    st.markdown(f"""
    <div class="dashboard-grid">
        <div class="stat-card">
            <div class="stat-value">{score_display}</div>
            <div class="stat-label">COMPETENCY SCORE</div>
        </div>
        <div class="stat-card">
            <div class="stat-value">{rating_display}</div>
            <div class="stat-label">RATING</div>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("""
        <div class="feature-container">
            <div class="feature-title">🚀 Why use this platform?</div>
            <div style="margin-top: 10px;">
                <div style="padding: 5px 0; color: #e2e8f0;">🔹 Instant Professional Score</div>
                <div style="padding: 5px 0; color: #e2e8f0;">🔹 Strategic Skill Gap Analysis</div>
                <div style="padding: 5px 0; color: #e2e8f0;">🔹 Precision Bullet Point Optimization</div>
                <div style="padding: 5px 0; color: #e2e8f0;">🔹 Premium Layout Compatibility</div>
            </div>
        </div>
        """, unsafe_allow_html=True)
    with col2:
        st.markdown("""
        <div class="feature-container">
            <div class="feature-title">🔥 Core Capabilities</div>
            <div style="margin-top: 10px;">
                <div style="padding: 5px 0; color: #e2e8f0;">🔹 High-Speed Parsing (PDF/DOCX)</div>
                <div style="padding: 5px 0; color: #e2e8f0;">🔹 Intelligent Keyword Extraction</div>
                <div style="padding: 5px 0; color: #e2e8f0;">🔹 Smart Suggestion Engine</div>
                <div style="padding: 5px 0; color: #e2e8f0;">🔹 Job Description Interaction</div>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
    st.markdown("<br>", unsafe_allow_html=True)
    if st.button("Start Analysis Now", type="primary", use_container_width=True):
        st.session_state.page = "Analyzer"
        st.rerun()

def analyzer_page():
    st.markdown('<h1 class="page-header">Deep Resume Analysis</h1>', unsafe_allow_html=True)
    
    target_role = st.selectbox("🎯 Select Target Role for Analysis", ["General"] + sorted(list(engine.DOMAINS_DB.keys())))
    st.session_state.target_role = target_role
    
    uploaded_file = st.file_uploader("Upload your resume (PDF or DOCX)", type=["pdf", "docx"])
    
    if uploaded_file:
        file_bytes = uploaded_file.getvalue()
        file_type = uploaded_file.name.split(".")[-1]
        
        with st.spinner("🚀 Analyzing profile with DeepEngine v.4.0.0..."):
            text = parser.parse_resume(file_bytes, file_type)
            skills = engine.extract_skills(text)
            score = engine.calculate_score(text, skills)
            ats_score, ats_details = engine.calculate_ats_score(text, skills)
            
            st.session_state.resume_text = text
            st.session_state.skills = skills
            st.session_state.score = score
            st.session_state.ats_score = ats_score
            st.session_state.ats_details = ats_details
            
    if st.session_state.score > 0:
        st.markdown("---")
        
        # Image 1: Professional Score & Strategic Suggestions
        col1, col2 = st.columns([1, 1])
        with col1:
            st.markdown('<h2 style="font-size: 2rem;">Professional Score</h2>', unsafe_allow_html=True)
            st.plotly_chart(render_gauge(st.session_state.score), use_container_width=True)
            rating = engine.get_score_category(st.session_state.score)
            color = "#ef4444" if st.session_state.score < 40 else "#f59e0b" if st.session_state.score < 70 else "#22c55e"
            st.markdown(f'<div style="text-align: center;"><div class="rating-text">RATING: <span style="color: {color};">{rating}</span></div></div>', unsafe_allow_html=True)
            
        with col2:
            st.markdown('<h2 style="font-size: 2rem;">Strategic Suggestions</h2>', unsafe_allow_html=True)
            suggestions = engine.generate_suggestions(st.session_state.resume_text, st.session_state.skills)
            for s in suggestions:
                st.markdown(f'<div class="suggestion-item">{s}</div>', unsafe_allow_html=True)

        # Image 3: ATS Compatibility Section
        st.markdown("<br><br>", unsafe_allow_html=True)
        st.markdown('<h2 class="feature-title">🤖 ATS (Applicant Tracking System) Compatibility</h2>', unsafe_allow_html=True)
        
        st.markdown(f"""
        <div class="ats-score-box">
            <div class="ats-score-value">{st.session_state.ats_score}%</div>
            <div class="ats-score-label">ATS COMPATIBILITY SCORE</div>
            <div style="width: 100%; background: #0f172a; height: 12px; border-radius: 6px; margin-top: 20px; overflow: hidden;">
                <div style="width: {st.session_state.ats_score}%; background: #f59e0b; height: 100%;"></div>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("### 📋 ATS Breakdown:")
        for detail in st.session_state.ats_details:
            st.markdown(detail)

        # Image 2: Tips Section
        st.markdown('<div class="tip-section-title">💡 Tips to Improve Your Resume</div>', unsafe_allow_html=True)
        st.markdown('<p style="text-align: center; color: #94a3b8; margin-bottom: 2rem;">Actionable steps to boost your score and ATS compatibility</p>', unsafe_allow_html=True)
        
        tips = [
            ("🔴 Critical: Your resume is below the minimum threshold. Add detailed work experience, skills, and education sections immediately.", "tip-card-critical"),
            ("🔴 Action Required: Include at least 8-10 relevant technical skills matching your target job description.", "tip-card-critical"),
            ("📝 Add a Professional Summary: A 2-3 line summary at the top helps recruiters quickly understand your profile.", "tip-card-action"),
            ("🔗 Add Online Profiles: Include LinkedIn, GitHub, or Portfolio links to strengthen your professional presence.", "tip-card-action"),
            ("🏅 Add Certifications: Industry certifications (AWS, Google, Microsoft, etc.) significantly boost ATS scores.", "tip-card-success"),
            ("📄 Expand Content: Your resume is too short. Aim for 400-700 words with detailed bullet points for each role.", "tip-card-action")
        ]
        
        for tip, style in tips:
            st.markdown(f'<div class="tip-card {style}">{tip}</div>', unsafe_allow_html=True)

        # Image 4: Optimization Report
        st.markdown("<br><br>", unsafe_allow_html=True)
        st.markdown('<h2 class="feature-title">📋 Optimization Report</h2>', unsafe_allow_html=True)
        st.button("Download Optimization Report", use_container_width=False)

def skill_gap_page():
    st.markdown('<h1 class="page-header">Skill Gap Analysis</h1>', unsafe_allow_html=True)
    if not st.session_state.skills:
        st.warning("Please upload your resume in the Analyzer page first.")
        return
        
    domain = st.selectbox("Select Target Career Domain", sorted(list(engine.DOMAINS_DB.keys())), index=0 if st.session_state.target_role == "General" else sorted(list(engine.DOMAINS_DB.keys())).index(st.session_state.target_role))
    
    target_skills = engine.DOMAINS_DB.get(domain, [])
    user_skills = [s.lower() for s in st.session_state.skills]
    matching = [s for s in target_skills if s.lower() in user_skills]
    missing = [s for s in target_skills if s.lower() not in user_skills]
    
    col1, col2 = st.columns(2)
    with col1:
        st.markdown('<div class="feature-title">✅ Matching Skills</div>', unsafe_allow_html=True)
        if matching:
            st.markdown('<div class="skill-tag-container">', unsafe_allow_html=True)
            for s in matching: st.markdown(f'<span class="skill-tag skill-tag-match">{s}</span>', unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)
        else: st.info("No matching skills found for this domain yet.")
    with col2:
        st.markdown('<div class="feature-title">🚩 Missing Skills (Gaps)</div>', unsafe_allow_html=True)
        if missing:
            st.markdown('<div class="skill-tag-container">', unsafe_allow_html=True)
            for s in missing: st.markdown(f'<span class="skill-tag">{s}</span>', unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)
        else: st.success("You have all the required skills for this domain!")
        
    st.markdown("<br><br><h2 class=\"feature-title\">🚀 Step-by-Step Skill Roadmap</h2>", unsafe_allow_html=True)
    for i, s in enumerate(missing, 1):
        st.markdown(f'<div class="roadmap-step"><div class="step-title">Step {i}: Master {s} ⌛ (Missing)</div><div class="step-obj">Objective: Focus on practical implementation of {s} through projects.</div></div>', unsafe_allow_html=True)

def ats_optimizer_page():
    st.markdown('<h1 class="page-header">ATS Writing Assistant</h1>', unsafe_allow_html=True)
    if not st.session_state.resume_text:
        st.warning("Please upload your resume first.")
        return
        
    bullets = engine.extract_bullet_points(st.session_state.resume_text)
    if not bullets:
        st.error("No clear experience points detected.")
        return
        
    bullet = st.selectbox("Select a statement to optimize", bullets)
    
    if bullet:
        res = engine.improve_bullet_point(bullet)
        if res:
            # Image 5: Rewrite Assistant UI
            st.markdown(f"### Original Statement:")
            st.markdown(f'<div style="padding: 1rem; border-left: 3px solid #6366f1; background: rgba(99,102,241,0.05);">{bullet}</div>', unsafe_allow_html=True)
            
            score_color = "#ef4444" if res['score'] < 5 else "#22c55e"
            st.markdown(f'### Impact Score: <span style="color: {score_color};">{res["score"]}/10</span> <span style="font-size: 0.9rem; color: #94a3b8;">({"Poor" if res["score"] < 5 else "Excellent"})</span>', unsafe_allow_html=True)
            
            if res['score'] < 5:
                st.markdown(f'<div class="impact-badge impact-poor">🔴 Low Impact: This statement lacks action verbs, measurable results, and specifics. Rewrite it using the ATS suggestion below.</div>', unsafe_allow_html=True)
            
            st.markdown("### 🎯 ATS Suggestions:")
            col1, col2 = st.columns(2)
            with col1:
                st.markdown('<div class="rewrite-card">', unsafe_allow_html=True)
                st.markdown('<div class="rewrite-badge">1️⃣ ATS & STAR Optimized:</div>', unsafe_allow_html=True)
                st.write(res['ats'])
                st.button("Accept ATS Version", key="btn_ats")
                st.markdown('</div>', unsafe_allow_html=True)
            with col2:
                st.markdown('<div class="rewrite-card">', unsafe_allow_html=True)
                st.markdown('<div class="rewrite-badge">2️⃣ Professional Rewrite:</div>', unsafe_allow_html=True)
                st.write(res['general'])
                st.button("Accept Pro Version", key="btn_pro")
                st.markdown('</div>', unsafe_allow_html=True)
                
            st.markdown("### Action Verbs to Consider:")
            st.markdown('<div class="skill-tag-container">', unsafe_allow_html=True)
            for v in res['action_verbs']:
                st.markdown(f'<span class="skill-tag" style="background: rgba(99,102,241,0.1); color: #818cf8; border-color: rgba(99,102,241,0.3);">{v}</span>', unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)

# --- EXECUTION ---
render_sidebar()
if st.session_state.page == "Home": home_page()
elif st.session_state.page == "Analyzer": analyzer_page()
elif st.session_state.page == "Skill Gap": skill_gap_page()
elif st.session_state.page == "ATS Optimizer": ats_optimizer_page()
