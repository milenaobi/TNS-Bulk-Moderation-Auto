import streamlit as st
import pandas as pd
from openai import OpenAI

st.set_page_config(page_title="T&S Bulk Moderation Pipeline", page_icon="🛡️", layout="wide")
st.title("🛡️ Automated Trust & Safety Moderation Pipeline")
st.caption("Built with Python, Pandas & OpenAI Moderation API | Demo by Milena Obilinovic")

# Initialize client securely using Streamlit Secrets (with fallback so recruiters can also use their own key)
api_key = st.secrets.get("OPENAI_API_KEY") or st.sidebar.text_input("OpenAI API Key", type="password")

if not api_key:
    st.warning("Please configure the API key in Streamlit Secrets or enter one in the sidebar to run live checks.")
    st.stop()

client = OpenAI(api_key=api_key)

tab1, tab2 = st.tabs(["⚡ Live Single Text Check", "📂 Bulk CSV Moderation"])

with tab1:
    user_text = st.text_area("Enter sample text to moderate:", "Test message to check policy compliance...")
    if st.button("Run Moderation Check"):
        res = client.moderations.create(input=user_text).results[0]
        if res.flagged:
            st.error("🚨 Flagged for Policy Violation")
        else:
            st.success("✅ Passed — Safe Content")
        
        scores = pd.DataFrame(res.category_scores.model_dump().items(), columns=["Category", "Risk Score"])
        st.dataframe(scores.sort_values(by="Risk Score", ascending=False), use_container_width=True)

with tab2:
    uploaded_file = st.file_uploader("Upload a CSV with a 'text' column for bulk triage", type=["csv"])
    if uploaded_file:
        df = pd.read_csv(uploaded_file)
        st.write("Preview:", df.head())
        # Connect your existing Pandas batch-processing function here
