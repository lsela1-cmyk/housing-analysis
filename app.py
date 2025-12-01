import streamlit as st
import pandas as pd
import plotly.express as px

# ---------- PAGE SETUP ----------
st.set_page_config(
    page_title="Housing Prices Dashboard",
    layout="wide"
)

st.title("🏠 Housing Prices Dashboard")
st.write("Use the filters on the left to explore the housing dataset.")

# ---------- LOAD DATA ----------
@st.cache_data
def load_data():
    # Make sure Housing.csv is in the same folder as this app.py file
    df = pd.read_csv("Housing.csv")
    return df

df = load_data()

# ---------- SIDEBAR FILTERS ----------
st.sidebar.header("Filters")

# Price range filter
price_min = int(df["price"].min())
price_max = int(df["price"].max())
selected_price = st.sidebar.slider(
    "Price range",
    min_value=price_min,
    max_value=price_max,
    value=(price_min, price_max),
    step=50000
)

# Bedrooms filter
bedroom_options = sorted(df["bedrooms"].unique())
selected_bedrooms = st.sidebar.multiselect(
    "Bedrooms",
    options=bedroom_options,
    default=bedroom_options
)

# Bathrooms filter
bathroom_options = sorted(df["bathrooms"].unique())
selected_bathrooms = st.sidebar.multiselect(
    "Bathrooms",
    options=bathroom_options,
    default=bathroom_options
)

# Stories filter
stories_options = sorted(df["stories"].unique())
selected_stories = st.sidebar.multiselect(
    "Stories",
    options=stories_options,
    default=stories_options
)

# Furnishing status filter
furnish_options = df["furnishingstatus"].unique()
selected_furnish = st.sidebar.multiselect(
    "Furnishing Status",
    options=furnish_options,
    default=list(furnish_options)
)

# Main road (yes/no)
mainroad_options = df["mainroad"].unique()
selected_mainroad = st.sidebar.multiselect(
    "On main road?",
    options=mainroad_options,
    default=list(mainroad_options)
)

# Air conditioning (yes/no)
ac_options = df["airconditioning"].unique()
selected_ac = st.sidebar.multiselect(
    "Air conditioning?",
    options=ac_options,
    default=list(ac_options)
)

# ---------- APPLY FILTERS ----------
filtered_df = df[
    (df["price"] >= selected_price[0]) &
    (df["price"] <= selected_price[1]) &
    (df["bedrooms"].isin(selected_bedrooms)) &
    (df["bathrooms"].isin(selected_bathrooms)) &
    (df["stories"].isin(selected_stories)) &
    (df["furnishingstatus"].isin(selected_furnish)) &
    (df["mainroad"].isin(selected_mainroad)) &
    (df["airconditioning"].isin(selected_ac))
]

# ---------- TOP METRICS ----------
st.subheader("Summary (Filtered Data)")

if filtered_df.empty:
    st.warning("No houses match your filters. Try relaxing some filters on the left.")
else:
    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Average Price",
        f"{filtered_df['price'].mean():,.0f}"
    )
    col2.metric(
        "Average Area (sq ft)",
        f"{filtered_df['area'].mean():,.0f}"
    )
    col3.metric(
        "Number of Houses",
        len(filtered_df)
    )

    # ---------- CHART 1: PRICE vs AREA ----------
    st.subheader("Price vs Area")
    fig_scatter = px.scatter(
        filtered_df,
        x="area",
        y="price",
        color="furnishingstatus",
        hover_data=["bedrooms", "bathrooms", "stories", "parking"],
        title="Price vs Area (colored by furnishing status)"
    )
    st.plotly_chart(fig_scatter, use_container_width=True)

    # ---------- CHART 2: AVERAGE PRICE BY BEDROOMS ----------
    st.subheader("Average Price by Number of Bedrooms")
    avg_price_bed = (
        filtered_df.groupby("bedrooms", as_index=False)["price"]
        .mean()
        .sort_values("bedrooms")
    )
    fig_bed = px.bar(
        avg_price_bed,
        x="bedrooms",
        y="price",
        title="Average Price by Bedrooms"
    )
    st.plotly_chart(fig_bed, use_container_width=True)

    # ---------- CHART 3: AVERAGE PRICE BY FURNISHING STATUS ----------
    st.subheader("Average Price by Furnishing Status")
    avg_price_furnish = (
        filtered_df.groupby("furnishingstatus", as_index=False)["price"]
        .mean()
    )
    fig_furnish = px.bar(
        avg_price_furnish,
        x="furnishingstatus",
        y="price",
        title="Average Price by Furnishing Status"
    )
    st.plotly_chart(fig_furnish, use_container_width=True)

# ---------- TABLE + DOWNLOAD ----------
st.subheader("Filtered Data Table")
st.dataframe(filtered_df)

csv = filtered_df.to_csv(index=False).encode("utf-8")
st.download_button(
    label="Download filtered data as CSV",
    data=csv,
    file_name="filtered_housing_data.csv",
    mime="text/csv",
)
