import streamlit as st
import pandas as pd
import plotly.express as px
import glob
import os

from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from io import BytesIO

# Page configuration
st.set_page_config(
    page_title="Global Cybersecurity Dashboard",
    page_icon="🛡️",
    layout="wide"
)

# Dashboard title
st.title("🌐 Global Cybersecurity Threat Intelligence Dashboard")
st.write("An interactive dashboard to analyze global cyber threats,financial losses, affected users, and incident response trends from 2015 to 2024.")

st.divider()

# Project Overview
with st.expander("📌 About This Project"):
    st.write("""
    **Project:** Global Cybersecurity Threat Intelligence Dashboard

    **Objective:** Analyze global cybersecurity incidents from 2015 to 2024.

    **Key Areas of Analysis:**
    - Cyberattack types and trends
    - Financial losses
    - Affected users and countries
    - Target industries
    - Security vulnerabilities
    - Defense mechanisms
    - Incident resolution time

    **Tools Used:** Python, Pandas, Streamlit, Plotly
    """)

# Load dataset
files = glob.glob("*.csv")

if not files:
    st.error("CSV file not found. Please keep your dataset in the project folder.")
    st.stop()

df = pd.read_csv(files[0])

# Clean column names
df.columns = df.columns.str.strip()

# Convert numeric columns
for col in df.columns:
    if col in ["Year", "Financial Loss (in Million $)",
               "Number of Affected Users"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")



# Sidebar filters
st.sidebar.header("Dashboard Filters")

if "Country" in df.columns:
    countries = st.sidebar.multiselect(
        "Select Country",
        sorted(df["Country"].dropna().unique()),
        default=sorted(df["Country"].dropna().unique())
    )
    df = df[df["Country"].isin(countries)]

if "Year" in df.columns:
    years = st.sidebar.multiselect(
        "Select Year",
        sorted(df["Year"].dropna().unique()),
        default=sorted(df["Year"].dropna().unique())
    )
    df = df[df["Year"].isin(years)]

if "Attack Type" in df.columns:
    attack_types = st.sidebar.multiselect(
        "Select Attack Type",
        sorted(df["Attack Type"].dropna().unique()),
        default=sorted(df["Attack Type"].dropna().unique())
    )
    df = df[df["Attack Type"].isin(attack_types)]

if "Target Industry" in df.columns:
    industries = st.sidebar.multiselect(
        "Select Industry",
        sorted(df["Target Industry"].dropna().unique()),
        default=sorted(df["Target Industry"].dropna().unique())
    )
    df = df[df["Target Industry"].isin(industries)]

# Key performance indicators
st.markdown("### 📊 Key Statistics")

c1, c2, c3, c4, c5 = st.columns(5)

c1.metric("Total Cyber Attacks", f"{len(df):,}")

if "Financial Loss (in Million $)" in df.columns:
    c2.metric(
        "Financial Loss",
        f"${df['Financial Loss (in Million $)'].sum():,.2f} M"
    )

if "Number of Affected Users" in df.columns:
    c3.metric(
        "Affected Users",
        f"{df['Number of Affected Users'].sum():,.0f}"
    )

if "Country" in df.columns:
    c4.metric("Countries Affected", df["Country"].nunique())

if "Incident Resolution Time (in Hours)" in df.columns:
    c5.metric(
        "Avg. Resolution Time",
        f"{df['Incident Resolution Time (in Hours)'].mean():.1f} Hours"
    )

st.divider()

# Automated Cybersecurity Insights
st.divider()
st.header("💡 Automated Cybersecurity Insights")

if not df.empty:

    col1, col2 = st.columns(2)

    with col1:
        if "Attack Type" in df.columns:
            common_attack = df["Attack Type"].mode()[0]
            st.info(f"Most Common Attack: {common_attack}")

    with col2:
        if "Target Industry" in df.columns:
            top_industry = df["Target Industry"].mode()[0]
            st.info(f"Most Targeted Industry: {top_industry}")

    st.write(f"Total incidents in current selection: **{len(df):,}**")

else:
    st.warning("No incidents found for the selected filters.")

# Key Findings and Recommendations
st.divider()
st.header("📌 Key Findings & Recommendations")

if not df.empty:

    st.subheader("Key Findings")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.info(
            f"Most Common Attack: "
            f"{df['Attack Type'].mode()[0]}"
        )

    with col2:
        st.info(
            f"Most Affected Industry: "
            f"{df['Target Industry'].mode()[0]}"
        )

    with col3:
        st.info(
            f"Most Affected Country: "
            f"{df['Country'].mode()[0]}"
        )

    st.subheader("Cybersecurity Recommendations")

    st.write("""
    1. Strengthen network security and firewalls.
    2. Provide regular cybersecurity awareness training.
    3. Use multi-factor authentication.
    4. Update software and fix security vulnerabilities.
    5. Monitor systems regularly for suspicious activity.
    """)

else:
    st.warning("No data available for the selected filters.")

# Charts
left, right = st.columns(2)

with left:
    st.subheader("Cyber Attacks by Type")

    if "Attack Type" in df.columns:
        attack_data = df["Attack Type"].value_counts().reset_index()
        attack_data.columns = ["Attack Type", "Count"]

        fig = px.bar(
    attack_data,
    x="Attack Type",
    y="Count",
    color="Count",
    color_continuous_scale="Teal",
    title="Number of Attacks by Type",
    template="plotly_dark"
)
        st.plotly_chart(fig, use_container_width=True)

with right:
    st.subheader("Attacks Over the Years")

    if "Year" in df.columns:
        yearly = df.groupby("Year").size().reset_index(name="Attacks")

        fig = px.line(
    yearly,
    x="Year",
    y="Attacks",
    markers=True,
    line_shape="spline",
    title="Yearly Cyber Attack Trends",
    template="plotly_dark",
    color_discrete_sequence=["#00D4AA"]
)
        st.plotly_chart(fig, use_container_width=True)

left, right = st.columns(2)

with left:
    st.subheader("Attacks by Target Industry")

    if "Target Industry" in df.columns:
        industry = df["Target Industry"].value_counts().reset_index()
        industry.columns = ["Industry", "Attacks"]

        fig = px.pie(
    industry,
    names="Industry",
    values="Attacks",
    hole=0.5,
    title="Attacks by Target Industry",
    template="plotly_dark",
    color_discrete_sequence=px.colors.sequential.Teal
)
        st.plotly_chart(fig, use_container_width=True)

with right:
    st.subheader("Top 10 Countries")

    if "Country" in df.columns:
        country_data = df["Country"].value_counts().head(10).reset_index()
        country_data.columns = ["Country", "Attacks"]

        fig = px.bar(
    country_data,
    x="Attacks",
    y="Country",
    orientation="h",
    color="Attacks",
    color_continuous_scale="Teal",
    title="Top 10 Countries by Cyber Attacks",
    template="plotly_dark"
)
        st.plotly_chart(fig, use_container_width=True)

# Attack Source Analysis
st.divider()
st.subheader("🎯 Cyber Attacks by Source")

if "Attack Source" in df.columns:
    source_data = df["Attack Source"].value_counts().reset_index()
    source_data.columns = ["Attack Source", "Number of Attacks"]

    fig = px.bar(
    source_data,
    x="Attack Source",
    y="Number of Attacks",
    color="Number of Attacks",
    color_continuous_scale="Teal",
    title="Cyber Attacks by Source",
    template="plotly_dark"
)

    st.plotly_chart(fig, use_container_width=True)

# Security Vulnerability Analysis
st.divider()
st.subheader("🔐 Security Vulnerability Analysis")

if "Security Vulnerability Type" in df.columns:
    vulnerability_data = (
        df["Security Vulnerability Type"]
        .value_counts()
        .reset_index()
    )

    vulnerability_data.columns = [
        "Vulnerability Type",
        "Number of Attacks"
    ]

    fig = px.bar(
    vulnerability_data,
    x="Vulnerability Type",
    y="Number of Attacks",
    color="Number of Attacks",
    color_continuous_scale="Teal",
    title="Cyber Attacks by Security Vulnerability",
    template="plotly_dark"
)

    st.plotly_chart(fig, use_container_width=True)
# Defense Mechanism Analysis
st.divider()
st.subheader("🛡️ Defense Mechanism Analysis")

if "Defense Mechanism Used" in df.columns:
    defense_data = df["Defense Mechanism Used"].value_counts().reset_index()
    defense_data.columns = ["Defense Mechanism", "Number of Incidents"]

    fig = px.bar(
    defense_data,
    x="Defense Mechanism",
    y="Number of Incidents",
    color="Number of Incidents",
    color_continuous_scale="Teal",
    title="Incidents by Defense Mechanism",
    template="plotly_dark"
)

    st.plotly_chart(fig, use_container_width=True)

# Financial loss analysis
if "Financial Loss (in Million $)" in df.columns:
    st.subheader("💰 Financial Loss Analysis")

    loss = df.groupby("Year")[
        "Financial Loss (in Million $)"
    ].sum().reset_index()

    fig = px.area(
    loss,
    x="Year",
    y="Financial Loss (in Million $)",
    title="Financial Loss Over the Years",
    template="plotly_dark",
    color_discrete_sequence=["#00D4AA"]
)
    st.plotly_chart(fig, use_container_width=True)

# Create PDF Report
def create_pdf_report(data):
    buffer = BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=A4)

    width, height = A4
    y = height - 50

    pdf.setTitle("Cybersecurity Analysis Report")
    pdf.setFont("Helvetica-Bold", 18)
    pdf.drawString(50, y, "Cybersecurity Analysis Report")

    y -= 35
    pdf.setFont("Helvetica", 11)
    pdf.drawString(50, y, "Global Cybersecurity Threats (2015-2024)")

    y -= 40
    pdf.setFont("Helvetica-Bold", 13)
    pdf.drawString(50, y, "Key Statistics")

    y -= 25
    pdf.setFont("Helvetica", 10)

    metrics = [
        f"Total incidents: {len(data):,}",
        f"Financial loss: ${data['Financial Loss (in Million $)'].sum():,.2f} million",
        f"Affected-user records: {data['Number of Affected Users'].sum():,.0f}",
        f"Countries affected: {data['Country'].nunique()}",
        f"Average resolution time: {data['Incident Resolution Time (in Hours)'].mean():.1f} hours"
    ]

    for metric in metrics:
        pdf.drawString(55, y, metric)
        y -= 20

    y -= 20
    pdf.setFont("Helvetica-Bold", 13)
    pdf.drawString(50, y, "Key Findings")

    y -= 25
    pdf.setFont("Helvetica", 10)

    if not data.empty:
        if "Attack Type" in data.columns:
            pdf.drawString(55, y, f"Most common attack: {data['Attack Type'].mode().iloc[0]}")
            y -= 20

        if "Target Industry" in data.columns:
            pdf.drawString(55, y, f"Most targeted industry: {data['Target Industry'].mode().iloc[0]}")
            y -= 20

        if "Country" in data.columns:
            pdf.drawString(55, y, f"Most affected country: {data['Country'].mode().iloc[0]}")
            y -= 20

    y -= 20
    pdf.setFont("Helvetica-Bold", 13)
    pdf.drawString(50, y, "Recommendations")

    y -= 25
    pdf.setFont("Helvetica", 10)

    recommendations = [
        "1. Strengthen network security and firewalls.",
        "2. Provide regular cybersecurity awareness training.",
        "3. Use multi-factor authentication.",
        "4. Update software and fix security vulnerabilities.",
        "5. Monitor systems for suspicious activity."
    ]

    for item in recommendations:
        pdf.drawString(55, y, item)
        y -= 20

    pdf.save()
    buffer.seek(0)

    return buffer.getvalue()
# Dataset
st.divider()
st.subheader("📁 Cybersecurity Dataset")
st.dataframe(df, use_container_width=True)

# Download filtered data
csv = df.to_csv(index=False).encode("utf-8")

st.download_button(
    "Download Filtered Dataset",
    csv,
    "cybersecurity_filtered_data.csv",
    "text/csv"
)

# Download PDF Report
pdf_data = create_pdf_report(df)

st.download_button(
    label="📄 Download PDF Report",
    data=pdf_data,
    file_name="cybersecurity_analysis_report.pdf",
    mime="application/pdf"
)

st.success("Cybersecurity Dashboard Loaded Successfully!")