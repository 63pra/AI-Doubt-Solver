import pandas as pd
import streamlit as st

import ai
import db

SUBJECTS = ["Mathematics", "Physics", "Chemistry", "Biology", "Computer Science", "Social Studies",
            "English", "Commerce", "Engineering", "Other"]
LEVELS = ["School (Class 6-10)", "School (Class 11-12)", "College", "Competitive Exam"]

st.set_page_config(page_title="AI Doubt Solver", page_icon="📘", layout="wide")
db.create_table()

page = st.sidebar.radio("Menu", ["Ask a Doubt", "My Doubts", "Practice Quiz", "Dashboard"])
st.title(page)

if page == "Ask a Doubt":
    with st.form("ask"):
        c1, c2 = st.columns(2)
        subject = c1.selectbox("Subject", SUBJECTS)
        level = c2.selectbox("Level", LEVELS)
        question = st.text_area("Type your doubt", height=120)
        image = st.file_uploader("Or upload a photo of the question", type=["png", "jpg", "jpeg"])
        submitted = st.form_submit_button("Solve")

    if submitted:
        if not question.strip() and not image:
            st.warning("Please type a doubt or upload a photo")
        else:
            with st.spinner("Solving..."):
                try:
                    answer = ai.solve_doubt(question, subject, level, image)
                    db.save_doubt(subject, level, question or "(photo question)", answer)
                    if image:
                        st.image(image, width=300)
                    st.markdown(answer)
                except Exception as e:
                    st.error(f"Could not get an answer: {e}")

elif page == "My Doubts":
    c1, c2, c3 = st.columns([2, 1, 1])
    search = c1.text_input("Search")
    subject = c2.selectbox("Subject", [""] + SUBJECTS)
    only_saved = c3.checkbox("Only bookmarked")
    doubts = db.get_doubts(search, subject, only_saved)
    st.write(f"{len(doubts)} doubts")

    for d in doubts:
        star = "⭐ " if d["bookmarked"] else ""
        with st.expander(f"{star}{d['subject']} | {d['question'][:80]}  ({d['created_at']})"):
            st.write(f"**Question:** {d['question']}")
            st.markdown(d["answer"])
            b1, b2 = st.columns(2)
            if b1.button("Remove bookmark" if d["bookmarked"] else "Bookmark", key=f"b{d['id']}"):
                db.toggle_bookmark(d["id"])
                st.rerun()
            if b2.button("Delete", key=f"d{d['id']}"):
                db.delete_doubt(d["id"])
                st.rerun()

elif page == "Practice Quiz":
    c1, c2 = st.columns(2)
    topic = c1.text_input("Topic (for example: Newton's laws)")
    level = c2.selectbox("Level", LEVELS)
    if st.button("Make Quiz") and topic:
        with st.spinner("Making questions..."):
            try:
                st.session_state.quiz = ai.make_quiz(topic, level)
            except Exception as e:
                st.error(f"Could not make the quiz: {e}")

    quiz = st.session_state.get("quiz", [])
    if quiz:
        with st.form("quiz_form"):
            picks = [st.radio(f"Q{i + 1}. {q['question']}", q["options"], index=None, key=f"q{i}")
                     for i, q in enumerate(quiz)]
            if st.form_submit_button("Check Answers"):
                score = sum(pick == q["answer"] for pick, q in zip(picks, quiz))
                st.subheader(f"Score: {score} / {len(quiz)}")
                for i, (pick, q) in enumerate(zip(picks, quiz)):
                    if pick == q["answer"]:
                        st.success(f"Q{i + 1}: Correct")
                    else:
                        st.error(f"Q{i + 1}: Answer is {q['answer']}. {q['explanation']}")

elif page == "Dashboard":
    df = pd.DataFrame(db.get_doubts())
    if df.empty:
        st.info("No doubts asked yet")
    else:
        c1, c2, c3 = st.columns(3)
        c1.metric("Total Doubts", len(df))
        c2.metric("Bookmarked", int(df["bookmarked"].sum()))
        c3.metric("Most Asked Subject", df["subject"].mode()[0])
        left, right = st.columns(2)
        left.subheader("Doubts by subject")
        left.bar_chart(df["subject"].value_counts())
        right.subheader("Doubts per day")
        right.bar_chart(df.groupby(df["created_at"].str[:10]).size())
