# pages/3_Review_Checker.py
import streamlit as st
import pandas as pd
import os
from models.fake_reviews import check_reviews

st.set_page_config(page_title="Review Checker", page_icon="🔍", layout="wide")
st.title("🔍 Fake Review Detector")
st.write("Paste reviews from any product on any platform. Our AI will tell you which ones look fake.")
st.divider()

# Check if model is trained
if not os.path.exists('models/saved_model.pkl'):
    st.error("⚠️ Model not trained yet!")
    st.code("python models/fake_reviews.py", language="bash")
    st.info("Run the above command in your terminal first, then come back here.")
    st.stop()

# Input
reviews_text = st.text_area(
    "Paste product reviews here — one review per line:",
    height=220,
    placeholder=(
        "Very good product! Quality is excellent. Highly recommend.\n"
        "Best product ever!! Must buy!! 5 stars!! \n"
        "I bought this 2 weeks ago. The material is comfortable and fits well. Delivery was on time.\n"
        "Superb superb superb!! Amazing!! Buy it now!!"
    )
)

col1, col2 = st.columns([2,1])
with col1:
    analyze_btn = st.button("🔍 Detect Fake Reviews", type="primary", use_container_width=True)
with col2:
    st.caption("Powered by TF-IDF + Logistic Regression ML model")

if analyze_btn:
    if not reviews_text.strip():
        st.error("Please paste some reviews first!")
    else:
        reviews = [r.strip() for r in reviews_text.strip().split('\n') if r.strip()]
        st.info(f"Analyzing {len(reviews)} reviews...")

        with st.spinner("Running AI analysis..."):
            results, trust_score = check_reviews(reviews)

        # Trust Score display
        st.divider()
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Reviews Analyzed", len(reviews))
        with col2:
            st.metric("Review Trust Score", f"{trust_score} / 100")
        with col3:
            real_count = sum(1 for r in results if 'REAL' in r['verdict'])
            st.metric("Real Reviews", f"{real_count} / {len(reviews)}")

        st.progress(trust_score / 100)

        if trust_score >= 75:
            st.success("✅ Reviews look mostly genuine. Product ratings are trustworthy.")
        elif trust_score >= 50:
            st.warning("⚠️ Some reviews look suspicious. Take ratings with a grain of salt.")
        else:
            st.error("🚨 Many reviews appear fake! Seller may be buying fake reviews. Be careful!")

        # Individual results
        st.divider()
        st.subheader("Individual Review Analysis")
        df = pd.DataFrame(results)
        st.dataframe(df, use_container_width=True, hide_index=True)