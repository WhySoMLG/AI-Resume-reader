import streamlit as st
import PyPDF2
import google.generativeai as genai

st.set_page_config(page_title="AI Resume Screener", layout="wide")

st.title("AI Resume Screener & Scorer")
st.write("Automated Candidate Evaluation Dashboard")

api_key = st.text_input("Enter Google Gemini API Key:", type="password")

col1, col2 = st.columns(2)

with col1:
    st.subheader("Job Description")
    jd_text = st.text_area("Paste the job description here...", height=300)

with col2:
    st.subheader("Candidate Resume")
    uploaded_file = st.file_uploader("Upload CV (PDF format)", type="pdf")

if st.button("Analyze Candidate Fit"):
    if not api_key:
        st.error("Please provide a Gemini API Key.")
    elif not jd_text:
        st.error("Please provide a Job Description.")
    elif not uploaded_file:
        st.error("Please upload a CV.")
    else:
        with st.spinner("Analyzing document and generating score..."):
            try:
                genai.configure(api_key=api_key)
                available_models = [m.name for m in genai.list_models() if 'generateContent' in m.supported_generation_methods]
                best_model = next((m for m in available_models if "flash" in m), available_models[0])
                model = genai.GenerativeModel(best_model)
                
                pdf_reader = PyPDF2.PdfReader(uploaded_file)
                cv_text = ""
                for page in pdf_reader.pages:
                    cv_text += page.extract_text()
                    
                prompt = f"""
                You are an expert HR technical recruiter. Evaluate the following candidate CV against the Job Description.
                First, provide a precise match score out of 100. 
                Then, provide a brief summary of the candidate's strengths.
                Finally, list any missing requirements or weaknesses.
                
                Job Description:
                {jd_text}
                
                Candidate CV:
                {cv_text}
                """
                
                response = model.generate_content(prompt)
                
                st.subheader("Evaluation Results")
                st.write(response.text)
                
            except Exception as e:
                st.error(f"An API or processing error occurred: {e}")