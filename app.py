import streamlit as st
import google.generativeai as genai

# ----------------------------
# PAGE CONFIG
# ----------------------------
st.set_page_config(
    page_title="AI Academic Citation Verifier",
    page_icon="📚",
    layout="wide"
)

# ----------------------------
# STYLING (NO BG CHANGE)
# ----------------------------
st.markdown("""
<style>
button {
    border-radius: 10px !important;
    transition: all 0.3s ease-in-out !important;
}
button:hover {
    transform: scale(1.05);
    box-shadow: 0px 0px 12px rgba(0, 80, 200, 0.6);
}
.fade-in {
    animation: fadeIn 0.8s ease-in;
}
@keyframes fadeIn {
    from {opacity: 0;}
    to {opacity: 1;}
}
</style>
""", unsafe_allow_html=True)

# ----------------------------
# LOAD GEMINI
# ----------------------------
try:
    GEMINI_API_KEY = st.secrets["GEMINI_API_KEY"]
except:
    st.error("Add GEMINI_API_KEY in Streamlit Cloud → Settings → Secrets")
    st.stop()

genai.configure(api_key=GEMINI_API_KEY)
model = genai.GenerativeModel("models/gemini-2.5-flash")

# ----------------------------
# HEADER
# ----------------------------
st.markdown("<h1 class='fade-in'>📚 AI Academic Citation Verifier</h1>", unsafe_allow_html=True)
st.markdown("Analyze research paragraphs and evaluate citation support strength.")

# ----------------------------
# INPUT SECTION
# ----------------------------
col1, col2 = st.columns([1, 1.6])

with col1:
    discipline = st.selectbox(
        "Discipline",
        ["Medicine", "Psychology", "Engineering", "Computer Science", "Economics", "Social Sciences"]
    )

    paragraph = st.text_area(
        "Research Paragraph",
        height=200,
        placeholder="Paste paragraph with citations here..."
    )

    references = st.text_area(
        "Cited References (Optional)",
        height=120,
        placeholder="Paste reference list if available..."
    )

    include_rewrite = st.checkbox("Suggest Improved Academic Rewrite")

    analyze_btn = st.button("🔍 Verify Citations")

# ----------------------------
# GENERATION
# ----------------------------
if analyze_btn:

    if not paragraph:
        st.warning("Please paste a research paragraph.")
        st.stop()

    with st.spinner("Analyzing citation support..."):

        prompt = f"""
You are an academic integrity reviewer.

Discipline: {discipline}

Paragraph:
{paragraph}

References:
{references}

Analyze whether cited claims are properly supported.

Check for:
- Unsupported claims
- Overgeneralization
- Citation-claim mismatch
- Weak citation phrasing
- Missing citations

Structure EXACTLY like this:

SUPPORTED CLAIMS:

UNSUPPORTED OR WEAKLY SUPPORTED CLAIMS:

CITATION-CLAIM ALIGNMENT ANALYSIS:

MISSING CITATION FLAGS:

CITATION STRENGTH SCORE (0-100):

RISK LEVEL:
(Low / Moderate / High)

SUGGESTED STRONGER EVIDENCE TYPES:

IMPROVED ACADEMIC VERSION:
(Only if rewrite enabled)

CONFIDENCE SCORE (0-100):
"""

        response = model.generate_content(prompt)
        report = response.text

    with col2:
        st.markdown("<div class='fade-in'>", unsafe_allow_html=True)

        st.subheader("📊 Citation Verification Report")
        st.markdown(report)

        strength_score = min(len(paragraph) // 8, 100)

        st.subheader("📈 Citation Strength Indicator")
        st.progress(strength_score)

        st.download_button(
            "⬇ Download Citation Report",
            report,
            file_name="citation_verification_report.txt",
            mime="text/plain"
        )

        if st.button("🔄 Reanalyze"):
            st.rerun()

        st.markdown("</div>", unsafe_allow_html=True)