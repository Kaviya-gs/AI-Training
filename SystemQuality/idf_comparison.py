
import streamlit as st
import pandas as pd
import numpy as np

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# ==========================================
# APPLICATION TITLE
# ==========================================

st.set_page_config(
    page_title="TF-IDF Document Search",
    page_icon="📄",
    layout="wide"
)

st.title("TF-IDF Document Search System")

st.write(
    "Search relevant documents using TF-IDF, "
    "Cosine Similarity and Information Retrieval."
)

# ==========================================
# DOCUMENT COLLECTION
# ==========================================

documents = [
    "Students must maintain 80% attendance to become eligible for examinations.",
    "The examination fee is Rs. 2000.",
    "Employees receive 12 casual leave days every year.",
    "The college library opens at 9 AM and closes at 5 PM.",
    "The semester examination starts on June 30.",
    "Students must submit assignments before the deadline.",
    "The admission fee is Rs. 5000.",
    "The college provides computer science and information technology courses.",
    "Students must follow attendance rules.",
    "The library provides books and digital resources."
]

# ==========================================
# TF-IDF MODEL
# ==========================================

vectorizer = TfidfVectorizer(
    lowercase=True,
    stop_words="english"
)

tfidf_matrix = vectorizer.fit_transform(documents)

# ==========================================
# CREATE TABS
# ==========================================

tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
    "Document Search",
    "IDF Comparison",
    "Text Preprocessing",
    "Top-K Results",
    "Recall Calculation",
    "Medical Policy Search"
])

# ==========================================
# QUESTION 1
# WHY IDF VALUES CHANGE
# ==========================================

with tab1:

    st.header("Question 1: IDF Value Changes")

    st.write(
        "Adding 500 new documents can change IDF values "
        "because the total document count and document frequency change."
    )

    if st.button("Add 500 New Documents"):

        new_documents = [
            "Students must maintain attendance every day."
            for i in range(500)
        ]

        updated_documents = documents + new_documents

        old_vectorizer = TfidfVectorizer(
            lowercase=True,
            stop_words="english"
        )

        old_vectorizer.fit(documents)

        new_vectorizer = TfidfVectorizer(
            lowercase=True,
            stop_words="english"
        )

        new_vectorizer.fit(updated_documents)

        old_idf = dict(zip(
            old_vectorizer.get_feature_names_out(),
            old_vectorizer.idf_
        ))

        new_idf = dict(zip(
            new_vectorizer.get_feature_names_out(),
            new_vectorizer.idf_
        ))

        comparison = pd.DataFrame({
            "Word": list(old_idf.keys()),
            "Old IDF": list(old_idf.values()),
            "New IDF": [
                new_idf[word] for word in old_idf
            ]
        })

        comparison["Old IDF"] = comparison["Old IDF"].round(4)
        comparison["New IDF"] = comparison["New IDF"].round(4)

        st.success("500 documents added successfully!")

        st.write("Old document count:", len(documents))
        st.write("New document count:", len(updated_documents))

        st.dataframe(comparison, hide_index=True)

        st.info(
            "Words appearing in the new documents have a higher "
            "document frequency, so their IDF values decrease."
        )

# ==========================================
# QUESTION 2
# DOCUMENT SEARCH AND PREPROCESSING
# ==========================================

with tab2:

    st.header("Question 2: Case Normalization")

    st.write(
        "Convert uppercase and lowercase text into a consistent format "
        "to improve matching."
    )

    query = st.text_input(
        "Enter your search query:",
        placeholder="Example: ATTENDANCE REQUIREMENT"
    )

    if st.button("Search Documents", key="search1"):

        if query.strip():

            # TF-IDF automatically converts text to lowercase
            query_vector = vectorizer.transform([query])

            scores = cosine_similarity(
                query_vector,
                tfidf_matrix
            )[0]

            results = pd.DataFrame({
                "Document": documents,
                "Similarity Score": scores
            })

            results = results.sort_values(
                by="Similarity Score",
                ascending=False
            )

            st.subheader("Search Results")

            for _, row in results.head(3).iterrows():

                st.write("Document:", row["Document"])

                st.progress(float(row["Similarity Score"]))

                st.write(
                    "Similarity Score:",
                    round(row["Similarity Score"], 4)
                )

                st.divider()

        else:
            st.warning("Please enter a search query.")

    st.write("**Preprocessing steps:**")
    st.write("1. Convert text to lowercase.")
    st.write("2. Remove unnecessary punctuation.")
    st.write("3. Remove stop words when appropriate.")
    st.write("4. Tokenize the text.")
    st.write("5. Apply stemming or lemmatization when needed.")

# ==========================================
# QUESTION 3
# INTERPRET SIMILARITY SCORES
# ==========================================

with tab3:

    st.header("Question 3: Similarity Score Interpretation")

    st.write(
        "Example: Search for library opening time."
    )

    sample_results = pd.DataFrame({
        "Document": [
            "The library opens at 9 AM.",
            "The college library closes at 5 PM.",
            "The examination fee is Rs. 2000."
        ],
        "Similarity Score": [0.85, 0.62, 0.15]
    })

    sample_results = sample_results.sort_values(
        by="Similarity Score",
        ascending=False
    )

    st.dataframe(sample_results, hide_index=True)

    for _, row in sample_results.iterrows():

        st.write(row["Document"])

        st.progress(float(row["Similarity Score"]))

        score = row["Similarity Score"]

        if score >= 0.7:
            st.success("Highly relevant document")

        elif score >= 0.4:
            st.info("Moderately relevant document")

        else:
            st.warning("Low relevance document")

# ==========================================
# QUESTION 4
# TOP 5 AND TOP 10 RESULTS
# ==========================================

with tab4:

    st.header("Question 4: Top-K Document Retrieval")

    st.write(
        "Users can select how many relevant documents "
        "they want to display."
    )

    top_k = st.selectbox(
        "Select number of results:",
        [3, 5, 10]
    )

    search_query = st.text_input(
        "Enter your search query:",
        placeholder="Example: student attendance"
    )

    if st.button("Retrieve Documents", key="topk"):

        if search_query.strip():

            query_vector = vectorizer.transform([search_query])

            scores = cosine_similarity(
                query_vector,
                tfidf_matrix
            )[0]

            results = pd.DataFrame({
                "Document": documents,
                "Similarity Score": scores
            })

            results = results.sort_values(
                by="Similarity Score",
                ascending=False
            )

            st.subheader(f"Top {top_k} Results")

            for rank, (_, row) in enumerate(
                results.head(top_k).iterrows(),
                start=1
            ):

                st.write(f"Rank {rank}: {row['Document']}")

                st.progress(float(row["Similarity Score"]))

                st.write(
                    "Score:",
                    round(row["Similarity Score"], 4)
                )

                st.divider()

        else:
            st.warning("Please enter a search query.")

# ==========================================
# QUESTION 5
# RECALL CALCULATION
# ==========================================

with tab5:

    st.header("Question 5: Recall Calculation")

    st.write(
        "Recall measures how many relevant documents "
        "were successfully retrieved."
    )

    total_relevant = st.number_input(
        "Total relevant documents available:",
        min_value=1,
        value=10
    )

    retrieved_relevant = st.number_input(
        "Relevant documents retrieved:",
        min_value=0,
        value=8
    )

    if st.button("Calculate Recall"):

        if retrieved_relevant <= total_relevant:

            recall = retrieved_relevant / total_relevant

            st.metric(
                "Recall",
                f"{recall * 100:.2f}%"
            )

            st.write(
                f"Recall = {retrieved_relevant} / {total_relevant}"
            )

            st.progress(float(recall))

            st.success(
                f"The system retrieved {retrieved_relevant} "
                f"out of {total_relevant} relevant documents."
            )

        else:
            st.error(
                "Retrieved relevant documents cannot exceed "
                "the total relevant documents."
            )

# ==========================================
# QUESTION 6
# MEDICAL POLICY DOCUMENT SEARCH
# ==========================================

with tab6:

    st.header("Question 6: Medical Policy Search")

    st.write(
        "Example of a hospital document search system "
        "using TF-IDF and Cosine Similarity."
    )

    medical_documents = [

        "Patients must register at the hospital reception before consultation.",

        "Emergency patients receive immediate medical attention.",

        "Doctors must maintain accurate patient medical records.",

        "Patients must follow prescribed medication instructions.",

        "Hospital visitors must follow infection control guidelines.",

        "Medical staff must maintain patient confidentiality.",

        "Patients should attend regular health checkups.",

        "The hospital provides health insurance and billing services.",

        "Doctors must obtain patient consent before surgery.",

        "Hospital staff must follow medical safety policies."
    ]

    medical_vectorizer = TfidfVectorizer(
        lowercase=True,
        stop_words="english"
    )

    medical_matrix = medical_vectorizer.fit_transform(
        medical_documents
    )

    medical_query = st.text_input(
        "Enter a medical policy query:",
        placeholder="Example: patient confidentiality"
    )

    if st.button("Search Medical Policies"):

        if medical_query.strip():

            query_vector = medical_vectorizer.transform(
                [medical_query]
            )

            scores = cosine_similarity(
                query_vector,
                medical_matrix
            )[0]

            results = pd.DataFrame({
                "Medical Policy": medical_documents,
                "Similarity Score": scores
            })

            results = results.sort_values(
                by="Similarity Score",
                ascending=False
            )

            st.subheader("Relevant Medical Policies")

            for rank, (_, row) in enumerate(
                results.head(3).iterrows(),
                start=1
            ):

                st.write(
                    f"Rank {rank}: {row['Medical Policy']}"
                )

                st.progress(float(row["Similarity Score"]))

                st.write(
                    "Similarity:",
                    round(row["Similarity Score"], 4)
                )

                st.divider()

        else:
            st.warning("Please enter a medical policy query.")

    st.info(
        "This is a demonstration using sample policies. "
        "A real hospital system should use verified policy documents "
        "and protect confidential patient information."
    )

# ==========================================
# FOOTER
# ==========================================

st.divider()

st.caption(
    "TF-IDF Document Search | "
    "Cosine Similarity | Information Retrieval"
)
