import os
import re
import streamlit as st
from dotenv import load_dotenv
import google.generativeai as genai

load_dotenv()
api_key = os.getenv("GOOGLE_API_KEY")

st.set_page_config(
    page_title="GramaCredit AI",
    page_icon="🏦",
    layout="wide"
)

st.title("🏦 GramaCredit AI")

st.markdown("""
### Explainable Credit Appraisal Assistant for Rural & Co-operative Banks

GramaCredit AI helps loan officers analyze borrower profiles, evaluate repayment capacity, identify missing documents, and generate explainable AI-assisted credit appraisal reports using Gemma 4.
""")

st.warning(
    "⚠️ GramaCredit AI is an AI-assisted decision-support system. "
    "Final approval or rejection must always be performed by a human loan officer."
)

if not api_key:
    st.error("API key not found. Please add GOOGLE_API_KEY in your .env file.")
    st.stop()

genai.configure(api_key=api_key)
model = genai.GenerativeModel("models/gemma-4-26b-a4b-it")


def clean_ai_output(text):
    text = text.strip()
    text = text.replace("**", "").replace("*", "")

    start = text.find("1. Borrower Summary")
    if start != -1:
        text = text[start:]

    stop_words = [
        "Format check:",
        "Check against",
        "Check section",
        "Ensure no extra text",
        "Human Review Checklist"
    ]

    for word in stop_words:
        pos = text.find(word)
        if pos != -1:
            text = text[:pos].strip()

    text = re.sub(r"\s+(\d+\.)", r"\n\n\1", text)
    return text.strip()


tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📄 Borrower Details",
    "📑 Document Checklist",
    "🤖 AI Credit Analysis",
    "📊 Explainability",
    "📥 Final Report"
])

with tab1:
    st.header("Borrower Details")

    col1, col2 = st.columns(2)

    with col1:
        borrower_name = st.text_input("Borrower Name", value="Ravi Kumar")
        age = st.number_input("Age", min_value=18, max_value=100, value=30)
        occupation = st.text_input("Occupation", value="Farmer")
        monthly_income = st.number_input("Monthly Income ₹", min_value=0, value=30000)
        monthly_expenses = st.number_input("Monthly Expenses ₹", min_value=0, value=15000)

    with col2:
        existing_emi = st.number_input("Existing EMI ₹", min_value=0, value=4000)
        loan_amount = st.number_input("Requested Loan Amount ₹", min_value=0, value=100000)
        loan_purpose = st.text_input("Loan Purpose", value="Crop loan for fertilizer and seeds")
        collateral = st.text_input("Collateral Details", value="Land document")
        repayment_history = st.selectbox(
            "Repayment History",
            ["Good", "Average", "Weak", "No previous loan"]
        )

    language = st.selectbox(
        "Report Language",
        ["Simple English", "Kannada", "Hindi"]
    )

    st.success("Borrower details entered successfully.")

with tab2:
    st.header("Document Checklist")

    id_proof = st.checkbox("ID Proof", value=True)
    address_proof = st.checkbox("Address Proof", value=True)
    income_proof = st.checkbox("Income Proof", value=False)
    bank_statement = st.checkbox("Bank Statement", value=False)
    collateral_doc = st.checkbox("Collateral Document", value=True)
    previous_loan_statement = st.checkbox("Previous Loan Statement", value=True)

    documents = {
        "ID Proof": id_proof,
        "Address Proof": address_proof,
        "Income Proof": income_proof,
        "Bank Statement": bank_statement,
        "Collateral Document": collateral_doc,
        "Previous Loan Statement": previous_loan_statement
    }

    missing_documents = [doc for doc, status in documents.items() if not status]

    if missing_documents:
        st.error("Missing Documents:")
        for doc in missing_documents:
            st.write("- " + doc)
    else:
        st.success("All required documents are available.")

with tab3:
    st.header("Gemma 4 Credit Analysis")

    available_income = monthly_income - monthly_expenses - existing_emi

    col_metric1, col_metric2, col_metric3 = st.columns(3)
    col_metric1.metric("Available Monthly Income", f"₹{available_income}")
    col_metric2.metric("Requested Loan", f"₹{loan_amount}")
    col_metric3.metric("Existing EMI", f"₹{existing_emi}")

    prompt = f"""
Create a clean credit appraisal report for a rural co-operative bank loan officer.

Borrower:
- Name: {borrower_name}
- Age: {age}
- Occupation: {occupation}
- Monthly Income: ₹{monthly_income}
- Monthly Expenses: ₹{monthly_expenses}
- Existing EMI: ₹{existing_emi}
- Available Monthly Income: ₹{available_income}
- Requested Loan Amount: ₹{loan_amount}
- Loan Purpose: {loan_purpose}
- Collateral: {collateral}
- Repayment History: {repayment_history}
- Missing Documents: {missing_documents}

Write only the final report. Do not include notes, checks, hidden reasoning, prompt instructions, or repeated answers.

Use exactly this format:

1. Borrower Summary:
2. Repayment Capacity:
3. Debt Burden:
4. Risk Level:
5. Red Flags:
6. Positive Factors:
7. Missing Documents:
8. Suggested Decision:
9. Reason for Suggestion:
10. Loan Officer Explanation:
11. Borrower-Friendly Explanation in {language}:
12. Fairness Warning:
"""

    if st.button("Generate Credit Analysis"):
        with st.spinner("Gemma 4 is analyzing the borrower profile..."):
            response = model.generate_content(prompt)
            cleaned_output = clean_ai_output(response.text)
            st.session_state["analysis"] = cleaned_output

    if "analysis" in st.session_state:
        st.markdown(st.session_state["analysis"])

with tab4:
    st.header("📊 Explainability")

    st.markdown("""
This section helps the loan officer understand **why** the AI gave its suggestion.

GramaCredit AI does not simply say Approve/Reject. It explains the financial and document-based reasons behind the risk level.
""")

    if "analysis" in st.session_state:
        st.subheader("AI Reasoning Summary")
        st.markdown(st.session_state["analysis"])

        st.subheader("Human Review Checklist")
        check1 = st.checkbox("Income proof verified")
        check2 = st.checkbox("Bank statement checked")
        check3 = st.checkbox("Collateral document reviewed")
        check4 = st.checkbox("Loan purpose confirmed")
        check5 = st.checkbox("Final decision taken by human loan officer")

        if all([check1, check2, check3, check4, check5]):
            st.success("Human review checklist completed.")
        else:
            st.info("Complete all checklist items before final human decision.")

    else:
        st.info("Generate credit analysis first.")

with tab5:
    st.header("📥 Final Credit Appraisal Report")

    if "analysis" in st.session_state:
        available_income = monthly_income - monthly_expenses - existing_emi

        report = f"""
==================================================
            GRAMACREDIT AI REPORT
==================================================

Borrower Information
--------------------------------------------------
Name: {borrower_name}
Age: {age}
Occupation: {occupation}

Financial Summary
--------------------------------------------------
Monthly Income: ₹{monthly_income}
Monthly Expenses: ₹{monthly_expenses}
Existing EMI: ₹{existing_emi}
Available Monthly Income: ₹{available_income}

Loan Details
--------------------------------------------------
Requested Loan Amount: ₹{loan_amount}
Loan Purpose: {loan_purpose}
Collateral: {collateral}
Repayment History: {repayment_history}

Missing Documents
--------------------------------------------------
{missing_documents}

AI Credit Assessment
==================================================

{st.session_state["analysis"]}

==================================================
DISCLAIMER
==================================================

This report is generated by GramaCredit AI using Gemma 4
for AI-assisted decision support.

Final approval or rejection must always be performed
by a human loan officer.

This system avoids personal or demographic bias and
focuses only on financial and documentation factors.

==================================================
"""

        st.text_area("Report Preview", report, height=500)

        st.download_button(
            label="📥 Download Report",
            data=report,
            file_name="gramacredit_report.txt",
            mime="text/plain"
        )

    else:
        st.info("Generate credit analysis first.")