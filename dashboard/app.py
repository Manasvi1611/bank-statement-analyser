import os

import httpx
import pandas as pd
import plotly.express as px
import streamlit as st

API_URL = os.getenv("API_URL", "http://localhost:8000")

st.set_page_config(page_title="Bank Statement Analyser", page_icon="💳", layout="wide")
st.title("💳 Bank Statement Analyser")

# ── Upload ─────────────────────────────────────────────────────────────────────

st.header("Upload Bank Statement")
uploaded_file = st.file_uploader("Choose a PDF file", type=["pdf"])

if uploaded_file is not None:
    with st.spinner("Extracting and categorising transactions…"):
        try:
            response = httpx.post(
                f"{API_URL}/upload",
                files={"file": (uploaded_file.name, uploaded_file.getvalue(), "application/pdf")},
                timeout=120,
            )
            response.raise_for_status()
        except httpx.HTTPStatusError as e:
            st.error(f"Upload failed: {e.response.text}")
            st.stop()
        except httpx.RequestError as e:
            st.error(f"Could not reach API at {API_URL}: {e}")
            st.stop()

    data = response.json()
    statement_id = data["statement_id"]
    transactions = data["transactions"]
    st.success(f"Extracted **{len(transactions)}** transactions  —  statement ID: `{statement_id}`")

    df = pd.DataFrame(transactions)
    df["date"] = pd.to_datetime(df["date"])

    # ── Charts ─────────────────────────────────────────────────────────────────

    debits = df[df["is_debit"]]

    st.header("Spend Breakdown")
    col1, col2 = st.columns(2)

    with col1:
        cat_spend = debits.groupby("category")["amount"].sum().reset_index()
        fig_pie = px.pie(cat_spend, values="amount", names="category", title="By Category")
        st.plotly_chart(fig_pie, use_container_width=True)

    with col2:
        fig_bar = px.bar(
            cat_spend.sort_values("amount", ascending=False),
            x="category", y="amount", title="Spend by Category",
        )
        st.plotly_chart(fig_bar, use_container_width=True)

    st.header("Daily Spend Timeline")
    daily = debits.groupby("date")["amount"].sum().reset_index()
    fig_line = px.line(daily, x="date", y="amount", title="Daily Spend", markers=True)
    st.plotly_chart(fig_line, use_container_width=True)

    st.header("Top Merchants")
    top_merchants = (
        debits.groupby("description")["amount"]
        .sum()
        .sort_values(ascending=False)
        .head(10)
        .reset_index()
    )
    st.dataframe(top_merchants, use_container_width=True)

    # ── Anomalies ──────────────────────────────────────────────────────────────

    st.header("Anomaly Flags")
    try:
        anom_resp = httpx.get(
            f"{API_URL}/transactions",
            params={"statement_id": statement_id},
            timeout=30,
        )
        anom_resp.raise_for_status()
        all_tx = anom_resp.json()

        import statistics
        debit_amounts = [t["amount"] for t in all_tx if t["is_debit"]]
        if len(debit_amounts) >= 2:
            mean = statistics.mean(debit_amounts)
            stdev = statistics.stdev(debit_amounts)
            anomalies = [
                t for t in all_tx
                if t["is_debit"] and stdev > 0 and (t["amount"] - mean) / stdev > 2.0
            ]
            if anomalies:
                st.warning(f"Found {len(anomalies)} unusual transaction(s):")
                st.dataframe(pd.DataFrame(anomalies), use_container_width=True)
            else:
                st.info("No anomalies detected.")
        else:
            st.info("Not enough data to detect anomalies.")
    except Exception as e:
        st.warning(f"Could not load anomaly data: {e}")

    # ── Chat ───────────────────────────────────────────────────────────────────

    st.header("Ask About Your Finances")
    question = st.text_input("e.g. How much did I spend on food? What was my biggest transaction?")
    if question:
        with st.spinner("Thinking…"):
            try:
                chat_resp = httpx.post(
                    f"{API_URL}/chat",
                    json={"question": question, "statement_id": statement_id},
                    timeout=60,
                )
                chat_resp.raise_for_status()
                st.write(chat_resp.json()["answer"])
            except httpx.HTTPStatusError as e:
                st.error(f"Chat error: {e.response.text}")
            except httpx.RequestError as e:
                st.error(f"Could not reach API: {e}")
