import streamlit as st
import pandas as pd
from scrapers.flipkart import scrape_flipkart
from scrapers.snapdeal import scrape_snapdeal
from scrapers.meesho import scrape_meesho
from scrapers.myntra import scrape_myntra
from models.smart_score import calculate_smart_score
from models.price_history import save_price

st.set_page_config(
    page_title="SmartCart",
    page_icon="🛒",
    layout="wide"
)

st.title("🛒 SmartCart")
st.caption("Search once. Compare everywhere. Buy smart.")
st.divider()

query = st.text_input(
    "🔍 Search for any product",
    placeholder="e.g. Nike shoes, boAt earphones..."
)

st.write("**Select platforms:**")
c1, c2, c3, c4 = st.columns(4)
with c1:
    use_fk = st.checkbox("🛒 Flipkart", value=True)
with c2:
    use_sd = st.checkbox("⚡ Snapdeal", value=True)
with c3:
    use_ms = st.checkbox("🛍️ Meesho", value=False)
with c4:
    use_mn = st.checkbox("👗 Myntra", value=False)

if st.button("🔍 Search", type="primary") and query:

    all_products = []

    if use_fk:
        with st.spinner("Searching Flipkart..."):
            fk = scrape_flipkart(query)
            all_products.extend(fk)
            st.info(f"Flipkart: {len(fk)} products found")

    if use_sd:
        with st.spinner("Searching Snapdeal..."):
            sd = scrape_snapdeal(query)
            all_products.extend(sd)
            st.info(f"Snapdeal: {len(sd)} products found")

    if use_ms:
        with st.spinner("Searching Meesho..."):
            ms = scrape_meesho(query)
            all_products.extend(ms)
            st.info(f"Meesho: {len(ms)} products found")

    if use_mn:
        with st.spinner("Searching Myntra (30 secs)..."):
            mn = scrape_myntra(query)
            all_products.extend(mn)
            st.info(f"Myntra: {len(mn)} products found")

    if not all_products:
        st.error("No products found. Try different keywords.")
        st.stop()

    df = calculate_smart_score(all_products)

    if df.empty:
        st.warning("Could not score products. Try again.")
        st.stop()

    for _, row in df.iterrows():
        if row.get("price_clean"):
            save_price(
                query,
                row["platform"],
                row["price_clean"]
            )

    st.success(f"✅ Found {len(df)} products!")
    st.divider()

    st.subheader("🏆 Top Picks")
    top3 = df.head(3)
    cols = st.columns(min(3, len(top3)))

    for i, (_, row) in enumerate(top3.iterrows()):
        with cols[i]:
            badge = row.get("badge", "")
            st.markdown(f"### {badge}")
            st.metric(
                label=row["platform"],
                value=row["price"],
                delta=f"Score: {row['smart_score']}/100"
            )
            st.write(f"⭐ Rating: {row['rating']}")
            name = str(row["name"])
            st.write(f"📦 {name[:50]}...")
            st.link_button(
                "View Product →",
                str(row["link"])
            )

    st.divider()

    st.subheader("📊 All Results")
    show = [
        "badge", "platform", "name",
        "price", "rating", "smart_score"
    ]
    show = [c for c in show if c in df.columns]
    st.dataframe(
        df[show],
        use_container_width=True,
        hide_index=True
    )