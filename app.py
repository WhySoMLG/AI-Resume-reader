import streamlit as st
import PyPDF2
import requests

st.set_page_config(page_title="AI Resume Screener", layout="wide")

st.title("AI Resume Screener & Scorer")
st.write("Automated Candidate Evaluation Dashboard")

try:
    api_key = st.secrets["MISTRAL_API_KEY"]
except KeyError:
    st.error("API Key missing. Please configure your secrets.")
    st.stop()

col1, col2 = st.columns(2)

with col1:
    st.subheader("Job Description")
    jd_text = st.text_area("Paste the job description here...", height=300)

with col2:
    st.subheader("Candidate Resume")
    uploaded_file = st.file_uploader("Upload CV (PDF format)", type="pdf")

if st.button("Analyze Candidate Fit"):
    if not jd_text:
        st.error("Please provide a Job Description.")
    elif not uploaded_file:
        st.error("Please upload a CV.")
    else:
        with st.spinner("Analyzing document and generating score..."):
            try:
                pdf_reader = PyPDF2.PdfReader(uploaded_file)
                cv_text = ""
                for page in pdf_reader.pages:
                    cv_text += page.extract_text()

                prompt = f"""
                You are an expert HR technical recruiter. Evaluate the following candidate CV against the Job Description.
                First, provide a precise match score out of 100. 
                Then, provide a brief summary of the candidate's strengths.
                Finally, list any missing requirements or weaknesses.
                Do not include any other text in your response, or any type of recommendations or follow up questions.
                
                Job Description:
                {jd_text}
                
                Candidate CV:
                {cv_text}
                """

                response = requests.post(
                    "https://api.mistral.ai/v1/chat/completions",
                    headers={
                        "Authorization": f"Bearer {api_key}",
                        "Content-Type": "application/json"
                    },
                    json={
                        "model": "mistral-large-latest",
                        "messages": [{"role": "user", "content": prompt}]
                    }
                )
                response.raise_for_status()
                result = response.json()

                st.subheader("Evaluation Results")
                st.write(result["choices"][0]["message"]["content"])

            except Exception as e:
                st.error(f"An error occurred: {e}")