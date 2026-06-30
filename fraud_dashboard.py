import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="Bank Fraud Monitoring System",
    page_icon="🏦",
    layout="wide"
)

df = pd.read_csv("enhanced_banking_transactions.csv")

df["Transaction_Timestamp"] = pd.to_datetime(df["Transaction_Timestamp"])
df["Risk_Score"] = 0

df.loc[df["Amount"] > 1000, "Risk_Score"] += 30
df.loc[df["Distance_From_Home_Miles"] > 500, "Risk_Score"] += 40
df.loc[df["Transaction_Status"] == "Declined", "Risk_Score"] += 15
df.loc[df["Transaction_Type"] == "ATM", "Risk_Score"] += 10
df.loc[df["Merchant_Category"] == "E-Commerce", "Risk_Score"] += 10

df["Risk_Level"] = pd.cut(
    df["Risk_Score"],
    bins=[-1, 30, 60, 100],
    labels=["Low", "Medium", "High"]
)

st.title("🏦 Bank Fraud Monitoring System")
st.caption("Synthetic banking fraud detection dashboard using Python, Pandas, and Streamlit.")

st.sidebar.title("Navigation")
page = st.sidebar.radio(
    "Choose a page",
    ["Executive Overview", "Live Fraud Alerts", "Transaction Explorer", "Merchant Risk", "Customer Lookup", "Fraud Route Leaderboard"]
)

st.sidebar.divider()

risk_filter = st.sidebar.multiselect(
    "Risk Level",
    options=["Low", "Medium", "High"],
    default=["Low", "Medium", "High"]
)

filtered_df = df[df["Risk_Level"].astype(str).isin(risk_filter)]

if page == "Executive Overview":
    total = len(filtered_df)
    high_risk = len(filtered_df[filtered_df["Risk_Level"] == "High"])
    medium_risk = len(filtered_df[filtered_df["Risk_Level"] == "Medium"])
    low_risk = len(filtered_df[filtered_df["Risk_Level"] == "Low"])
    fraud_rate = round((high_risk / total) * 100, 2) if total > 0 else 0

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Transactions", f"{total:,}")
    col2.metric("High Risk Alerts", f"{high_risk:,}")
    col3.metric("Medium Risk", f"{medium_risk:,}")
    col4.metric("High Risk Rate", f"{fraud_rate}%")

    st.divider()

    left, right = st.columns(2)

    with left:
        st.subheader("Risk Level Breakdown")
        fig = px.pie(filtered_df, names="Risk_Level", hole=0.45)
        st.plotly_chart(fig, use_container_width=True)

    with right:
        st.subheader("Transactions by Type")
        fig = px.histogram(filtered_df, x="Transaction_Type", color="Risk_Level")
        st.plotly_chart(fig, use_container_width=True)

    st.subheader("Transaction Map")
    map_df = filtered_df.rename(columns={
        "Transaction_Latitude": "lat",
        "Transaction_Longitude": "lon"
    })
    st.map(map_df[["lat", "lon"]])

elif page == "Live Fraud Alerts":
    st.header("🚨 Live Fraud Alerts")

    alerts = filtered_df.sort_values("Risk_Score", ascending=False).head(25)

    for _, row in alerts.iterrows():
        with st.expander(f"{row['Risk_Level']} Risk | {row['Transaction_ID']} | ${row['Amount']} at {row['Merchant_Name']}"):
            st.write(f"**Customer:** {row['Customer_Name']} ({row['Customer_ID']})")
            st.write(f"**Transaction Type:** {row['Transaction_Type']}")
            st.write(f"**Merchant Category:** {row['Merchant_Category']}")
            st.write(f"**Distance From Home:** {row['Distance_From_Home_Miles']} miles")
            st.write(f"**Risk Score:** {row['Risk_Score']}/100")
            st.write(f"**Status:** {row['Transaction_Status']}")

elif page == "Transaction Explorer":
    st.header("🔎 Transaction Explorer")

    st.dataframe(filtered_df, use_container_width=True)

    csv = filtered_df.to_csv(index=False).encode("utf-8")
    st.download_button(
        "Download Filtered Transactions",
        csv,
        "filtered_transactions.csv",
        "text/csv"
    )

elif page == "Merchant Risk":
    st.header("🏪 Merchant Risk Analysis")

    merchant_summary = filtered_df.groupby("Merchant_Name").agg(
        Total_Transactions=("Transaction_ID", "count"),
        Average_Amount=("Amount", "mean"),
        Average_Risk_Score=("Risk_Score", "mean"),
        High_Risk_Count=("Risk_Level", lambda x: (x == "High").sum())
    ).reset_index()

    merchant_summary["Average_Amount"] = merchant_summary["Average_Amount"].round(2)
    merchant_summary["Average_Risk_Score"] = merchant_summary["Average_Risk_Score"].round(2)

    st.dataframe(
        merchant_summary.sort_values("Average_Risk_Score", ascending=False),
        use_container_width=True
    )

    fig = px.bar(
        merchant_summary.sort_values("Average_Risk_Score", ascending=False),
        x="Merchant_Name",
        y="Average_Risk_Score",
        title="Average Risk Score by Merchant"
    )
    st.plotly_chart(fig, use_container_width=True)

elif page == "Customer Lookup":
    st.header("👤 Customer Lookup")

    search = st.text_input("Search by Customer ID, Customer Name, or Transaction ID")

    if search:
        results = df[
            df["Customer_ID"].astype(str).str.contains(search, case=False, na=False) |
            df["Customer_Name"].astype(str).str.contains(search, case=False, na=False) |
            df["Transaction_ID"].astype(str).str.contains(search, case=False, na=False)
        ]

        st.write(f"Found {len(results)} matching records.")
        st.dataframe(results, use_container_width=True)

elif page == "Fraud Route Leaderboard":
    st.header("🏆 Fraud Route Leaderboard")
    st.write("Ranks the most common home-to-transaction location pairs for theft/fraud cases.")

    zip_leaderboard = pd.read_csv("theft_zip_route_leaderboard.csv")
    county_leaderboard = pd.read_csv("theft_county_route_leaderboard.csv")

    tab1, tab2 = st.tabs(["ZIP Route Leaderboard", "County Route Leaderboard"])

    with tab1:
        st.subheader("Top ZIP-to-ZIP Theft Routes")
        st.dataframe(zip_leaderboard, use_container_width=True)

        fig_zip = px.bar(
            zip_leaderboard.head(15),
            x="Theft_Cases",
            y="Transaction_ZIP",
            orientation="h",
            title="Top Transaction ZIPs by Theft Cases"
        )
        st.plotly_chart(fig_zip, use_container_width=True)

    with tab2:
        st.subheader("Top County-to-County Theft Routes")
        st.dataframe(county_leaderboard, use_container_width=True)

        county_leaderboard["Route"] = (
            county_leaderboard["Home_County"].astype(str)
            + ", "
            + county_leaderboard["Home_State_Code"].astype(str)
            + " → "
            + county_leaderboard["Transaction_County"].astype(str)
            + ", "
            + county_leaderboard["Transaction_State_Code"].astype(str)
        )

        fig_county = px.bar(
            county_leaderboard.head(15),
            x="Theft_Cases",
            y="Route",
            orientation="h",
            title="Top County Routes by Theft Cases"
        )
        st.plotly_chart(fig_county, use_container_width=True)