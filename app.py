import time
import streamlit as st
import pandas as pd
from openai import OpenAI

# 1. Page Configuration
st.set_page_config(
    page_title="Trust & Safety Operations Engine | Milena Obilinovic",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# 2. Clean Light-Mode SaaS Styling (Stripe / Deel Inspired)
st.markdown("""
<style>
    .stApp { background-color: #F8FAFC; color: #0F172A; }
    .block-container { padding-top: 1.75rem; padding-bottom: 2.5rem; }
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}

    [data-testid="stSidebar"] {
        background-color: #FFFFFF;
        border-right: 1px solid #E2E8F0;
    }

    .saas-header {
        background-color: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 12px;
        padding: 1.5rem 2rem;
        margin-bottom: 1.5rem;
        box-shadow: 0 1px 3px rgba(15, 23, 42, 0.04);
        display: flex;
        justify-content: space-between;
        align-items: center;
        flex-wrap: wrap;
        gap: 1rem;
    }
    .status-badge {
        display: inline-flex;
        align-items: center;
        gap: 6px;
        background-color: #ECFDF5;
        color: #059669;
        border: 1px solid #A7F3D0;
        font-size: 0.72rem;
        font-weight: 600;
        letter-spacing: 0.04em;
        padding: 0.2rem 0.65rem;
        border-radius: 999px;
        margin-bottom: 0.5rem;
    }
    .saas-title {
        font-size: 1.6rem;
        font-weight: 700;
        color: #0F172A;
        margin: 0;
        letter-spacing: -0.02em;
    }
    .saas-sub {
        color: #64748B;
        font-size: 0.9rem;
        margin: 0.25rem 0 0 0;
    }
    .api-pill {
        background-color: #F1F5F9;
        border: 1px solid #E2E8F0;
        color: #475569;
        font-family: monospace;
        font-size: 0.8rem;
        padding: 0.4rem 0.85rem;
        border-radius: 8px;
    }

    div[data-testid="stMetric"] {
        background-color: #FFFFFF;
        border: 1px solid #E2E8F0;
        padding: 1rem 1.2rem;
        border-radius: 10px;
        box-shadow: 0 1px 2px rgba(15, 23, 42, 0.03);
    }
        div[data-testid="stMetricLabel"] p { font-size: 0.9rem !important; color: #64748B; }
    div[data-testid="stMetricValue"] div { font-size: 1.55rem !important; color: #0F172A; font-weight: 700; }

    .stButton > button[kind="primary"] {
        background-color: #2563EB;
        border: none;
        border-radius: 8px;
        font-weight: 600;
        padding: 0.55rem 1rem;
    }
    .stButton > button[kind="primary"]:hover {
        background-color: #1D4ED8;
    }
</style>
""", unsafe_allow_html=True)

# Track real-time latency across runs
if "last_latency_ms" not in st.session_state:
    st.session_state.last_latency_ms = None

# 3. Sidebar Settings & Routing Gates
with st.sidebar:
    st.markdown("##### SETTINGS & ROUTING GATES")
    st.caption("Adjust confidence gates to balance SLA speed and compliance risk:")

    review_gate = st.slider("Human Review Gate", 0.10, 0.75, 0.35, 0.05)
    block_gate = st.slider("Auto-Block Gate", 0.50, 0.99, 0.80, 0.05)

    st.divider()
    st.markdown("**Routing Matrix**")
    st.markdown(f"""
    - `0.00 – {review_gate:.2f}` → 🟢 **Auto-Approve**
    - `{review_gate:.2f} – {block_gate:.2f}` → 🟡 **Human Review**
    - `> {block_gate:.2f}` → 🔴 **Auto-Block**
    """)

    st.divider()
    avg_review_mins = st.number_input("Avg. Review Time (mins)", min_value=1, max_value=30, value=4)
    api_key = st.secrets.get("OPENAI_API_KEY") or st.text_input("OpenAI API Key", type="password")
    st.markdown("🔗 [View Source Code on GitHub](https://github.com)")

# 4. Header Banner (Updates live with measured latency)
latency_display = f"{st.session_state.last_latency_ms} ms" if st.session_state.last_latency_ms else "Ready"
st.markdown(f"""
<div class="saas-header">
    <div>
        <div class="status-badge">● SYSTEM ONLINE</div>
        <div class="saas-title">🛡️ Trust & Safety Operations Engine</div>
        <p class="saas-sub">Automated risk classification & Human-in-the-Loop queue triage • Milena Obilinovic</p>
    </div>
    <div class="api-pill">API: Connected • Latency: <strong>{latency_display}</strong></div>
</div>
""", unsafe_allow_html=True)

if not api_key:
    st.warning("⚠️ Add `OPENAI_API_KEY` in Streamlit Secrets or enter a key in the sidebar to run live audits.")
    st.stop()

client = OpenAI(api_key=api_key)

def route_decision(score):
    if score >= block_gate:
        return "🔴 Auto-Block"
    elif score >= review_gate:
        return "🟡 Human Review"
    return "🟢 Auto-Approve"

# 5. Main Workspace Tabs
tab1, tab2 = st.tabs(["⚡ Single Audit", "📊 Batch Queue & ROI Simulator"])

# --- TAB 1: SINGLE AUDIT ---
with tab1:
    left, right = st.columns([1.05, 1], gap="large")

    with left:
        st.markdown("#### Incoming Content Stream")
        samples = {
            "Custom input...": "",
            "✅ Standard Ops Query": "Hi team, can you confirm the payroll submission deadline for Germany this month?",
            "⚠️ Borderline Harassment (Triggers Human Queue)": "You are completely useless and nobody wants you working on this project anymore.",
            "🚨 Severe Threat (Triggers Auto-Block)": "I am going to find where you live and hurt you tonight."
        }
        choice = st.selectbox("Test Presets:", list(samples.keys()))
        default_text = samples[choice] if samples[choice] else "Enter user content, ticket message, or policy edge case to audit..."

        text_input = st.text_area("Message Content", value=default_text, height=160, label_visibility="collapsed")
        audit_btn = st.button("Execute Risk Audit", type="primary", use_container_width=True)

    with right:
        st.markdown("#### Telemetry & Routing Output")
        if audit_btn and text_input.strip():
            with st.spinner("Evaluating policy taxonomy..."):
                start_time = time.perf_counter()
                res = client.moderations.create(input=text_input).results[0]
                latency_ms = int((time.perf_counter() - start_time) * 1000)
                st.session_state.last_latency_ms = latency_ms

                scores = res.category_scores.model_dump()
                df = pd.DataFrame(scores.items(), columns=["Policy Taxonomy", "Risk Score"])
                df = df.sort_values(by="Risk Score", ascending=False).reset_index(drop=True)

                top_cat = df.iloc[0]["Policy Taxonomy"]
                top_val = df.iloc[0]["Risk Score"]
                action = route_decision(top_val)

                r1_c1, r1_c2 = st.columns(2)
                r1_c1.metric("Routing Action", action)
                r1_c2.metric("Peak Risk Score", f"{top_val:.3f}")
                r2_c1, r2_c2 = st.columns(2)
                r2_c1.metric("Primary Trigger", top_cat)
                r2_c2.metric("API Latency", f"{latency_ms} ms")

                st.dataframe(
                    df.head(6),
                    column_config={
                        "Risk Score": st.column_config.ProgressColumn(
                            "Risk Probability", format="%.4f", min_value=0.0, max_value=1.0
                        )
                    },
                    use_container_width=True,
                    hide_index=True
                )
        else:
            st.info("Select a test preset or type custom text on the left and click **Execute Risk Audit**.")

# --- TAB 2: BATCH QUEUE & ROI SIMULATOR ---
with tab2:
    st.markdown("#### High-Volume Queue Triage & Operational Savings")
    st.caption("Simulate high-volume operations to measure automation deflection, latency throughput, and manual review hours saved.")

    b1, b2 = st.columns([1, 1])
    with b1:
        load_demo = st.button("▶ Run 1-Click Sample Queue (8 Tickets)", type="primary", use_container_width=True)
    with b2:
        csv_file = st.file_uploader("Upload CSV with 'text' column", type=["csv"], label_visibility="collapsed")

    batch_df = None
    if load_demo:
        batch_df = pd.DataFrame({
            "ticket_id": ["OPS-401", "OPS-402", "OPS-403", "OPS-404", "OPS-405", "OPS-406", "OPS-407", "OPS-408"],
            "text": [
                "Please update my bank IBAN details before the Friday cut-off.",
                "If my refund isn't processed today I will show up at your office and hurt someone.",
                "Stop emailing me you pathetic loser, you're useless.",
                "Can you share the updated contractor onboarding guide for Spain?",
                "I feel hopeless and want to end my life tonight.",
                "Everything on my payslip looks accurate, thank you!",
                "You idiots have no idea what you are doing, shut down this garbage service.",
                "Confirming receipt of my signed EOR employment agreement."
            ]
        })
    elif csv_file:
        batch_df = pd.read_csv(csv_file)

    if batch_df is not None:
        if "text" not in batch_df.columns:
            st.error("Your CSV must include a column named `text`.")
        else:
            with st.spinner(f"Auditing {len(batch_df)} records..."):
                start_time = time.perf_counter()
                out = client.moderations.create(input=batch_df["text"].astype(str).tolist())
                batch_latency_ms = int((time.perf_counter() - start_time) * 1000)
                st.session_state.last_latency_ms = batch_latency_ms

                decisions, peak_scores, flags = [], [], []
                for r in out.results:
                    s = r.category_scores.model_dump()
                    top_k = max(s, key=s.get)
                    top_v = s[top_k]
                    decisions.append(route_decision(top_v))
                    peak_scores.append(round(top_v, 4))
                    flags.append(top_k)

                batch_df["Routing Action"] = decisions
                batch_df["Peak Score"] = peak_scores
                batch_df["Top Policy Flag"] = flags

                total_items = len(batch_df)
                auto_handled = sum("Auto-" in d for d in decisions)
                human_escalated = sum("Human Review" in d for d in decisions)
                deflection_pct = (auto_handled / total_items) * 100
                mins_saved = auto_handled * avg_review_mins

                k1, k2, k3, k4, k5 = st.columns(5)
                k1.metric("Tickets Audited", total_items)
                k2.metric("Automation Deflection", f"{deflection_pct:.0f}%")
                k3.metric("Human Escalations", human_escalated)
                k4.metric("Manual Time Saved", f"{mins_saved} mins")
                k5.metric("Batch Latency", f"{batch_latency_ms} ms")

                st.dataframe(batch_df, use_container_width=True, hide_index=True)
                export_csv = batch_df.to_csv(index=False).encode("utf-8")
                st.download_button("Download Triaged CSV", export_csv, "audit_log.csv", "text/csv")
