
import streamlit as st
import pandas as pd
import numpy as np
import datetime
import plotly.express as px

st.set_page_config(page_title="Analytics Dashboard", layout="wide", initial_sidebar_state="expanded")

# ---------- Data (use provided CSV or generate sample data) ----------
@st.cache_data
def load_data(path=None, days=90, seed=42):
    if path:
        try:
            df = pd.read_csv(path, parse_dates=["date"])
            return df
        except Exception:
            pass
    np.random.seed(seed)
    dates = pd.date_range(end=datetime.date.today(), periods=days)
    sources = ["Organic", "Referral", "Social", "Paid", "Direct"]
    users = np.random.poisson(lam=120, size=len(dates))
    session_time = np.round(np.random.normal(loc=3.5, scale=0.9, size=len(dates)), 2).clip(0.5, 10)
    bounce_rate = np.round(np.random.normal(loc=45, scale=10, size=len(dates)), 2).clip(5, 95)
    conversions = np.random.binomial(n=users, p=0.05)
    traffic_source = np.random.choice(sources, size=len(dates), p=[0.35,0.2,0.18,0.12,0.15])
    df = pd.DataFrame({
        "date": dates,
        "users": users,
        "session_time": session_time,
        "bounce_rate": bounce_rate,
        "conversions": conversions,
        "traffic_source": traffic_source
    })
    return df

df = load_data()

# ---------- Sidebar / Filters ----------
st.sidebar.header("Filters")
date_range_option = st.sidebar.selectbox("Date range", ["Last 7 days", "Last 30 days", "Last 90 days", "Custom"])
if date_range_option == "Custom":
    start_date, end_date = st.sidebar.date_input("Select date range", [df["date"].min().date(), df["date"].max().date()])
else:
    today = df["date"].max().date()
    if date_range_option == "Last 7 days":
        start_date = today - datetime.timedelta(days=6)
    elif date_range_option == "Last 30 days":
        start_date = today - datetime.timedelta(days=29)
    else:
        start_date = today - datetime.timedelta(days=89)
    end_date = today

traffic_filter = st.sidebar.multiselect("Traffic sources", options=df["traffic_source"].unique().tolist(), default=df["traffic_source"].unique().tolist())

# ---------- Data filtering ----------
mask = (df["date"].dt.date >= start_date) & (df["date"].dt.date <= end_date) & (df["traffic_source"].isin(traffic_filter))
filtered = df.loc[mask].copy()

if filtered.empty:
    st.warning("No data for selected filters. Try a wider date range or different traffic sources.")
    st.stop()

# ---------- KPI Row ----------
st.title("Analytics Dashboard")
st.markdown("Professional-looking dashboard suitable for internship/demo. Shows KPIs, interactive charts, and short insights.")

kpi1, kpi2, kpi3, kpi4 = st.columns(4)
total_users = int(filtered["users"].sum())
avg_session = round(filtered["session_time"].mean(), 2)
avg_bounce = round(filtered["bounce_rate"].mean(), 2)
total_conversions = int(filtered["conversions"].sum())
conversion_rate_pct = round((total_conversions / total_users * 100) if total_users>0 else 0, 2)

kpi1.metric(label="Total Users (selected period)", value=f"{total_users:,}")
kpi2.metric(label="Avg. Session Time (min)", value=f"{avg_session}")
kpi3.metric(label="Bounce Rate (%)", value=f"{avg_bounce}")
kpi4.metric(label="Conversion Rate (%)", value=f"{conversion_rate_pct}")

# ---------- Charts ----------
st.markdown("### Trends")
col1, col2 = st.columns([2,1])

with col1:
    fig_users = px.line(filtered, x="date", y="users", title="Users Over Time", markers=True)
    st.plotly_chart(fig_users, use_container_width=True)
    fig_session = px.area(filtered, x="date", y="session_time", title="Avg Session Time Over Time")
    st.plotly_chart(fig_session, use_container_width=True)

with col2:
    # Traffic source breakdown
    src_counts = filtered.groupby("traffic_source").users.sum().reset_index().sort_values("users", ascending=False)
    fig_bar = px.bar(src_counts, x="users", y="traffic_source", orientation="h", title="Users by Traffic Source", text="users")
    st.plotly_chart(fig_bar, use_container_width=True)
    # Conversion share
    conv_share = filtered.groupby("traffic_source").conversions.sum().reset_index()
    fig_pie = px.pie(conv_share, values="conversions", names="traffic_source", title="Conversions by Source", hole=0.4)
    st.plotly_chart(fig_pie, use_container_width=True)

# ---------- Insights ----------
st.markdown("### Insights")
top_source = src_counts.iloc[0]["traffic_source"]
st.write(f"- Top traffic source by users: **{top_source}**.")
st.write(f"- Total conversions in the period: **{total_conversions}** (Conversion Rate: **{conversion_rate_pct}%**).")
st.write(f"- Average session time is **{avg_session} minutes**; consider A/B testing landing pages if this drops below your target.")
if avg_bounce > 50:
    st.write(f"- Bounce rate is relatively high (**{avg_bounce}%**) — investigate page speed or irrelevant landing content.")
else:
    st.write(f"- Bounce rate is healthy (**{avg_bounce}%**).")

# ---------- Download Sample Data ----------
st.markdown("---")
st.markdown("#### Download data used for this demo")
csv = filtered.to_csv(index=False).encode('utf-8')
st.download_button("Download CSV", data=csv, file_name="analytics_sample.csv", mime="text/csv")



