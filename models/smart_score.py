import pandas as pd


def clean_price(p):
    try:
        p = str(p)
        p = p.replace("₹", "")
        p = p.replace("Rs.", "")
        p = p.replace("Rs", "")
        p = p.replace(",", "")
        p = p.replace(" ", "")
        p = p.split("-")[0].strip()
        return float(p)
    except:
        return None


def clean_rating(r):
    try:
        r = str(r).strip()
        if "%" in r:
            return round(
                float(r.replace("%", "")) / 20, 1
            )
        if "/" in r:
            a, b = r.split("/")
            return round(float(a) / float(b) * 5, 1)
        v = float(r)
        if v > 5:
            return round(v / 20, 1)
        return v
    except:
        return None


def calculate_smart_score(products_list):
    if not products_list:
        return pd.DataFrame()

    df = pd.DataFrame(products_list)

    df["price_clean"] = df["price"].apply(clean_price)
    df["rating_clean"] = df["rating"].apply(clean_rating)

    df = df[df["price_clean"].notna()]
    df = df[df["rating_clean"].notna()]
    df = df[df["price_clean"] > 0]
    df = df[df["rating_clean"] > 0]

    if df.empty:
        return pd.DataFrame()

    df = df.reset_index(drop=True)

    mn = df["price_clean"].min()
    mx = df["price_clean"].max()

    if mx != mn:
        df["price_score"] = (
            (mx - df["price_clean"])
            / (mx - mn) * 100
        )
    else:
        df["price_score"] = 50.0

    df["rating_score"] = (
        df["rating_clean"] / 5.0 * 100
    ).clip(upper=100)

    trust = {
        "Flipkart": 85,
        "Myntra": 85,
        "Meesho": 70,
        "Snapdeal": 75
    }
    df["trust_score"] = (
        df["platform"].map(trust).fillna(70)
    )

    df["smart_score"] = (
        df["price_score"] * 0.40
        + df["rating_score"] * 0.40
        + df["trust_score"] * 0.20
    ).round(1)

    df = df.sort_values(
        "smart_score", ascending=False
    ).reset_index(drop=True)

    df["badge"] = ""
    df.at[0, "badge"] = "Best Buy"

    c = df["price_clean"].idxmin()
    if df.at[c, "badge"] == "":
        df.at[c, "badge"] = "Lowest Price"

    b = df["rating_clean"].idxmax()
    if df.at[b, "badge"] == "":
        df.at[b, "badge"] = "Top Rated"

    return df