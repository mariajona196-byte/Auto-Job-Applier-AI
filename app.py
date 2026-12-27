
import streamlit as st
import PyPDF2
import re
from datetime import datetime

st.set_page_config(
    page_title="Auto Job Applier AI",
    page_icon="💼",
    layout="wide"
)
# st.markdown("""
# <style>
# .stApp {
#     background-color: #FFFFFF;
#     color: #222222;
# }

# h1, h2, h3, p, label, span {
#     color: #29213D;
# }

# .stButton > button {
#     background-color: #0A66C2;
#     color: white !important;
#     border-radius: 8px;
#     border: none;
#     padding: 10px 20px;
#     font-weight: bold;
# }
# .stButton > button:hover {
#     background-color: #004182;
#     color: white !important;
# }
# [data-testid="stMetric"] {
#     background-color: #F3EDFF;
#     color: #29213D;
#     padding: 18px;
#     border-radius: 12px;
# }
# input, textarea {
#     color: #222222 !important;
#     background-color: #FFFFFF !important;
#     caret-color: #222222 !important;
# }

# input::placeholder,
# textarea::placeholder {
#     color: #777777 !important;
#     opacity: 1 !important;
# }

# [data-baseweb="select"] * {
#     color: #222222 !important;
# }
# /* Dropdown & Input text fix */
# div[data-baseweb="select"] > div {
#     background-color: white !important;
#     color: black !important;
# }
# div[data-baseweb="select"] span {
#     color: black !important;
# }
# .stTextInput input, .stSelectbox div {
#     color: black !important;
# }

# /* Table / Dataframe fix */
# [data-testid="stDataFrame"] {
#     background-color: white !important;
#     color: black !important;
# }
# </style>
# """, unsafe_allow_html=True)

st.title("💼 Auto LinkedIn Job Applier")
st.subheader("Your AI-powered job search assistant")

st.write(
    "Upload your resume, discover matching jobs "
    "and prepare customized applications."
)

# Resume Upload
st.header("1. Upload Your Resume")

resume = st.file_uploader(
    "Upload your resume (PDF)",
    type=["pdf"]
)

resume_text = ""

if resume is not None:
    try:
        reader = PyPDF2.PdfReader(resume)

        for page in reader.pages:
            resume_text += page.extract_text() or ""

        st.success("Resume uploaded successfully!")

        with st.expander("View extracted resume text"):
            st.write(resume_text)

    except Exception:
        st.error("Unable to read this PDF.")

# Job Details
st.header("2. Enter Job Details")

job_title = st.text_input("Job Title")
company = st.text_input("Company Name")

job_description = st.text_area(
    "Paste the Job Description here"
)

# Job Matching
st.header("3. AI Job Matching")

if st.button("Find My Job Match"):

    if not resume_text:
        st.warning("Please upload your resume first.")

    elif not job_description.strip():
        st.warning("Please enter a job description.")

    else:
        resume_words = set(
            re.findall(r"\b[a-zA-Z0-9+#.]+\b",
                       resume_text.lower())
        )

        job_words = set(
            re.findall(r"\b[a-zA-Z0-9+#.]+\b",
                       job_description.lower())
        )

        stop_words = {
    "the", "and", "for", "with", "this", "that", "you", "are", "will", "have",
    "from", "your", "our", "job", "work", "a", "an", "we", "is", "in", "on",
    "to", "of", "as", "at", "by", "or", "be", "looking", "required", "responsibilities",
    "analyze", "create", "prepare", "identify", "solving", "problem", "reports",
    "dashboards", "datasets", "trends", "skills", "using", "use", "good", "strong",
    "experience", "knowledge", "ability", "team", "candidate", "role", "should",
    "must", "plus", "etc", "including", "related", "field", "degree"
    }

        job_keywords = job_words - stop_words

        if job_keywords:
            matched = resume_words.intersection(job_keywords)
            st.session_state["matched_skills"] = ", ".join(sorted(matched))
            score = round(
                len(matched) / len(job_keywords) * 100
            )

            st.metric("Job Match Percentage", f"{score}%")

            st.write("### Matching Keywords")
            st.write(", ".join(sorted(matched)) or "No matches found.")

            missing = job_keywords - resume_words

            st.write("### Skills or Keywords to Review")
            st.write(", ".join(sorted(missing)) or "No missing keywords.")

# Cover Letter
st.header("4. Generate Cover Letter")

if st.button("Create Cover Letter"):

    if not resume_text or not job_title:
        st.warning("Upload your resume and enter a job title.")

    else:
        skills = st.session_state.get("matched_skills", "python, excel, data analytics")
        cover_letter = f"""
Dear Hiring Manager,

I am interested in applying for the position of
{job_title} at {company}

My resume highlights my educational background,
skills and experience relevant to this opportunity.
My key skills include {skills}.

I would appreciate the opportunity to discuss
how my qualifications match your requirements.

Thank you for your time and consideration.

Sincerely,
Maria Jona G
"""

        st.text_area(
            "Generated Cover Letter",
             value=cover_letter,
             height=300,
             key=f"cover_{company}_{skills}"
        )
        
        st.download_button(
            label="Download Cover Letter",
            data=cover_letter,
            file_name="cover_letter.txt",
            mime="text/plain"
        )
# Application Tracker
st.header("5. Application Tracker")

if "applications" not in st.session_state:
    st.session_state.applications = []

with st.form("application_form"):
    track_company = st.text_input("Company")
    track_role = st.text_input("Position")

    status = st.selectbox(
        "Application Status",
        ["Interested", "Ready to Apply",
         "Applied", "Interview", "Rejected", "Offer"]
    )

    submitted = st.form_submit_button("Add Application")

    if submitted and track_company and track_role:
        st.session_state.applications.append({
            "Company": track_company,
            "Position": track_role,
            "Status": status,
            "Date": datetime.now().strftime("%Y-%m-%d")
        })


 # Search and Filter Applications

st.subheader("Search Your Applications")

search_company = st.text_input("Search Company Name")

filter_status = st.selectbox(
    "Filter by Status",
    ["All", "Interested", "Ready to Apply",
     "Applied", "Interview", "Rejected", "Offer"]
)

filtered_apps = [
    app for app in st.session_state.applications
    if search_company.lower() in app["Company"].lower()
    and (filter_status == "All" or app["Status"] == filter_status)
]

st.dataframe(
    filtered_apps,
    use_container_width=True
)
st.download_button(
    label="Download Applications",
    data=str(filtered_apps),
    file_name="job_applications.txt",
    mime="text/plain"
)
    # Delete Application

st.subheader("Delete an Application")

if st.session_state.applications:

    selected = st.selectbox(
        "Select application to delete",
        range(len(st.session_state.applications)),
        format_func=lambda i: (
            st.session_state.applications[i]["Company"]
            + " - "
            + st.session_state.applications[i]["Position"]
        )
    )

    if st.button("Delete Selected Application"):
        st.session_state.applications.pop(selected)
        st.success("Application deleted successfully!")
        st.rerun()
        # Update Application Status

st.subheader("Update Application Status")

if st.session_state.applications:

    selected_update = st.selectbox(
        "Select Company to Update",
        range(len(st.session_state.applications)),
        format_func=lambda i:
        st.session_state.applications[i]["Company"]
        + " - "
        + st.session_state.applications[i]["Position"],
        key="update_company"
    )

    new_status = st.selectbox(
        "New Application Status",
        ["Interested", "Ready to Apply",
         "Applied", "Interview", "Rejected", "Offer"],
        key="new_status"
    )

    if st.button("Update Status"):
        st.session_state.applications[selected_update]["Status"] = new_status
        st.success("Status Updated!")
        st.rerun()
    # Application Analytics Dashboard

st.header("6. Application Analytics Dashboard")

if st.session_state.applications:

    total = len(st.session_state.applications)

    applied = sum(
        1 for app in st.session_state.applications
        if app["Status"] == "Applied"
    )

    interested = sum(
        1 for app in st.session_state.applications
        if app["Status"] == "Interested"
    )

    interviews = sum(
        1 for app in st.session_state.applications
        if app["Status"] == "Interview"
    )

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Applications", total)
    col2.metric("Interested", interested)
    col3.metric("Applied", applied)
    col4.metric("Interviews", interviews)

    st.subheader("Application Status Chart")

    status_counts = {
        "Interested": interested,
        "Applied": applied,
        "Interview": interviews
    }

    st.bar_chart(status_counts)

else:
    st.info("Add applications to view analytics.")

st.divider()

st.caption(
    "Auto Job Applier AI | College Project Prototype"
)

st.info(
    "This prototype assists with job matching and "
    "application preparation. Users review and submit "
    "applications themselves."
)
