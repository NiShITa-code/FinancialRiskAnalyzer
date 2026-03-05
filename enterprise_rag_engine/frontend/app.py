import streamlit as st
import requests

# Constants
API_BASE_URL = "http://localhost:8000/api/v1"

st.set_page_config(
    page_title="Enterprise RAG: SEC Analyzer",
    page_icon="📈",
    layout="wide"
)

# Custom CSS for a professional enterprise look
st.markdown("""
    <style>
    .stApp {
        background-color: #0E1117;
        color: #FAFAFA;
    }
    .source-box {
        background-color: #1E2127;
        padding: 20px;
        border-radius: 8px;
        border-left: 4px solid #00A67E;
        margin-bottom: 20px;
    }
    h1, h2, h3 {
        color: #FFFFFF;
        font-family: 'Inter', sans-serif;
    }
    .metric-value {
        font-size: 24px;
        font-weight: bold;
        color: #00A67E;
    }
    </style>
""", unsafe_allow_html=True)

st.title("📊 Enterprise Algorithmic Risk Analyzer")
st.markdown("Query the vector database of SEC 10-K filings using Retrieval-Augmented Generation (RAG).")

# Sidebar for configuration
with st.sidebar:
    st.header("⚙️ Configuration")
    ticker = st.text_input("Ticker Symbol Filter (Optional)", placeholder="e.g. AAPL").upper()
    n_results = st.slider("Document Chunks to Retrieve", min_value=1, max_value=10, value=3)
    st.markdown("---")
    
    st.header("📡 Dynamic Data Ingestion")
    st.markdown("Add a new company to the Vector Database on the fly.")
    new_ticker = st.text_input("Ticker to Index", placeholder="e.g. GOOGL").upper()
    if st.button("Index SEC 10-K", type="secondary"):
        if not new_ticker:
            st.warning("Please enter a ticker symbol.")
        else:
            with st.spinner(f"Downloading, cleaning, and indexing {new_ticker} 10-K... This may take a minute."):
                try:
                    response = requests.post(f"{API_BASE_URL}/ingest", json={"ticker": new_ticker})
                    if response.status_code == 200:
                        data = response.json()
                        st.success(f"Success! Indexed {data['chunks_created']} semantic chunks for {new_ticker}.")
                    else:
                        st.error(f"Failed to index: {response.text}")
                except requests.exceptions.ConnectionError:
                    st.error("Cannot connect to the FastAPI backend.")
                except Exception as e:
                    st.error(f"An error occurred: {e}")
                    
    st.markdown("---")
    st.markdown("**Status:** Backend Connected 🟢")

# Main Interface
tab1, tab2, tab3 = st.tabs(["📊 Executive Risk Dashboard", "💬 Custom Analyst Q&A", "📈 Competitor Benchmarking"])

with tab1:
    st.header("Executive Analyst Dashboard")
    st.markdown("Automated risk extraction, severity scoring, and strategic insights.")
    
    if not ticker:
        st.info("Please enter a Ticker Symbol in the sidebar configuration to generate an analysis.")
    else:
        if st.button(f"Generate Comprehensive Analysis for {ticker}", type="primary"):
            with st.spinner(f"Synthesizing massive volumes of SEC data for {ticker}..."):
                try:
                    response = requests.post(f"{API_BASE_URL}/analyze", json={"ticker": ticker})
                    
                    if response.status_code == 200:
                        data = response.json()
                        st.success("Analysis Complete.")
                        
                        st.subheader("📝 Executive Summary")
                        st.info(data.get("executive_summary", "No summary available."))
                        
                        st.markdown("---")
                        st.subheader("⚠️ Core Risk Factors")
                        
                        risks = data.get("risk_factors", [])
                        if not risks:
                            st.write("No risk factors identified.")
                        else:
                            # Display risks in 3 columns
                            cols = st.columns(3)
                            for i, risk in enumerate(risks):
                                with cols[i % 3]:
                                    severity_color = "red" if risk["severity"] == "High" else "orange" if risk["severity"] == "Medium" else "green"
                                    st.markdown(f"""
                                    <div style="background-color:#1E2127; padding:15px; border-radius:8px; border-top:4px solid {severity_color}; height: 100%;">
                                        <h4 style="margin-top:0;">{risk['category']}</h4>
                                        <span style="color:{severity_color}; font-weight:bold;">Severity: {risk['severity']} ({risk.get('quantitative_score', 'N/A')}/10)</span>
                                        <p style="font-size:0.9em; margin-top:10px;">{risk['summary']}</p>
                                    </div>
                                    <br>
                                    """, unsafe_allow_html=True)
                        
                        st.markdown("---")
                        st.subheader("🚀 Strategic Growth Initiatives")
                        for initiative in data.get("strategic_initiatives", []):
                            st.markdown(f"- {initiative}")
                            
                    else:
                        st.error(f"Failed to generate analysis: {response.text}")
                        
                except requests.exceptions.ConnectionError:
                    st.error("Cannot connect to the FastAPI backend. Is server.py running?")
                except Exception as e:
                    st.error(f"An error occurred: {e}")

with tab2:
    st.header("Custom Analyst Q&A")
    query = st.text_area("Financial Analyst Query", placeholder="What are the primary geopolitical and supply chain risks mentioned in the latest 10-K?")
    
    if st.button("Generate Custom Risk Report", type="primary"):
        if not query:
            st.warning("Please enter a query.")
        else:
            with st.spinner("Searching Vector Database & Generating Report..."):
                try:
                    payload = {
                        "query": query,
                        "ticker": ticker if ticker else None,
                        "n_results": n_results
                    }
                    
                    response = requests.post(f"{API_BASE_URL}/generate", json=payload)
                    response.raise_for_status()
                    data = response.json()
                    
                    st.success("Custom Analysis Complete.")
                    
                    col1, col2 = st.columns([1.5, 1])
                    
                    with col1:
                        st.subheader("🤖 AI Risk Report")
                        st.markdown(data['report'])
                    
                    retrieve_response = requests.post(f"{API_BASE_URL}/retrieve", json=payload)
                    sources_data = retrieve_response.json()
                    
                    with col2:
                        st.subheader(f"📚 Exact Source Documents (Top {n_results})")
                        for i, source in enumerate(sources_data['context']):
                            with st.container():
                                st.markdown(f'''
                                <div class="source-box">
                                    <strong>Source {i+1}</strong>: {source.get('ticker','')} {source.get('doc_type','')} | Section: <em>{source.get('section','')}</em><br>
                                    <small>Similarity Score: {source.get('distance_score','')}</small>
                                    <hr>
                                    <p style="font-size: 0.9em; opacity: 0.9;">{source.get('text','')[:400]}...</p>
                                </div>
                                ''', unsafe_allow_html=True)
                                
                except requests.exceptions.ConnectionError:
                    st.error("Cannot connect to the FastAPI backend.")
                except Exception as e:
                    st.error(f"An error occurred: {e}")

import plotly.express as px
import pandas as pd

with tab3:
    st.header("📈 Competitor Benchmarking Matrix")
    st.markdown("Compare quantitative risk exposure across multiple domain categories simultaneously.")
    
    compare_tickers = st.multiselect(
        "Select Competitors for Analysis",
        options=["AAPL", "MSFT", "GOOGL", "TSLA", "NVDA", "AMZN", "META", "NFLX"],
        default=["AAPL", "MSFT"]
    )
    
    if st.button("Run Market Benchmark", type="primary"):
        if len(compare_tickers) < 2:
            st.warning("Please select at least 2 competitors to run a benchmark.")
        else:
            with st.spinner(f"Orchestrating parallel RAG extractions for {', '.join(compare_tickers)}..."):
                try:
                    res = requests.post(f"{API_BASE_URL}/compare", json={"tickers": compare_tickers})
                    if res.status_code == 200:
                        compare_data = res.json().get("comparisons", [])
                        
                        if not compare_data:
                            st.warning("No data retrieved.")
                        else:
                            st.success("Benchmarking Complete.")
                            
                            # Prepare data for Plotly Radar Chart
                            radar_data = []
                            for company in compare_data:
                                tick = company["ticker"]
                                for risk in company.get("risk_factors", []):
                                    radar_data.append({
                                        "Competitor": tick,
                                        "Risk Category": risk["category"],
                                        # Use the new embedded quantitative metric
                                        "Severity Score": risk.get("quantitative_score", 5) 
                                    })
                                    
                            df = pd.DataFrame(radar_data)
                            
                            if not df.empty:
                                fig = px.line_polar(
                                    df, 
                                    r="Severity Score", 
                                    theta="Risk Category", 
                                    color="Competitor", 
                                    line_close=True,
                                    template="plotly_dark",
                                    title="Comparative Risk Fingerprint"
                                )
                                fig.update_traces(fill='toself', opacity=0.4)
                                st.plotly_chart(fig, use_container_width=True)
                                
                                st.markdown("### Executive Breakdowns")
                                for company in compare_data:
                                    with st.expander(f"View {company['ticker']} Details"):
                                        st.write(company["executive_summary"])
                            else:
                                st.info("Not enough quantitative data to plot.")
                                
                    else:
                        st.error(f"Failed to run benchmark: {res.text}")
                except Exception as e:
                    st.error(f"An error occurred: {e}")
