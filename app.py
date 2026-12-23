import streamlit as st
from core import answer, load_docs, DISCLAIMER

st.title("🩺 Healthcare Information Assistant")
st.warning(DISCLAIMER + " Do not enter personal details.")
q = st.text_input("Ask a health question or a medical term", placeholder="What is hypertension?")
if st.button("Ask") and q.strip():
    try:
        with st.spinner("Searching trusted documents..."):
            r = answer(q, load_docs())
        (st.error if r["status"] == "emergency" else st.write)(r["answer"])
        if r["check"]:
            (st.success if r["check"].upper().startswith("SUPPORTED") else st.warning)("Reliability check: " + r["check"])
        for s in r["sources"]:
            st.markdown(f"Source: {s}")
    except Exception as e:
        st.error(f"Could not get an answer: {e}")
