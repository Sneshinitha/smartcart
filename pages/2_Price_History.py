# pages/2_Price_History.py
import streamlit as st
from models.price_history import get_history, get_all_products
from models.price_predict  import predict_price

st.set_page_config(page_title="Price History", page_icon="📈", layout="wide")
st.title("📈 Price History & Prediction")
st.write("Track how prices change over time. Predict if price will rise or drop.")
st.divider()

# Show all tracked products
tracked = get_all_products()
if tracked:
    st.info(f"Currently tracking **{len(tracked)}** product-platform combinations")

col1, col2 = st.columns(2)
with col1:
    product = st.text_input("Product name:", placeholder="nike shoes")
with col2:
    platform = st.selectbox("Platform:", ["Flipkart", "Meesho", "Myntra", "Snapdeal"])

if st.button("📈 Show Price History & Prediction", type="primary") and product:
    history = get_history(product.strip(), platform)

    if not history:
        st.warning(f"No price history found for '{product}' on {platform}.")
        st.info("💡 Search for this product on the main page first. Prices are saved automatically every time you search.")
    else:
        st.success(f"Found **{len(history)} days** of price data for '{product}' on {platform}")

        # Show chart and prediction
        fig, advice = predict_price(history)

        if fig:
            st.plotly_chart(fig, use_container_width=True)

        # Show advice with color
        if "WAIT" in advice:
            st.warning(f"💡 **Buy Advice:** {advice}")
        elif "BUY NOW" in advice:
            st.error(f"⚡ **Buy Advice:** {advice}")
        else:
            st.success(f"✅ **Buy Advice:** {advice}")

        # Show raw data table
        with st.expander("View raw price data"):
            import pandas as pd
            df = pd.DataFrame(history)
            df['price'] = df['price'].apply(lambda x: f"₹{x:,.0f}")
            st.dataframe(df, use_container_width=True, hide_index=True)