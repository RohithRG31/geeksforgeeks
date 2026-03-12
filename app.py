import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="Conversational BI Dashboard", layout="wide")

st.title("Conversational AI Business Dashboard")
st.write("Ask questions about the car dataset in simple English")

# ---------- FILE UPLOAD ----------

file = st.file_uploader("Upload CSV or Excel dataset", type=["csv","xlsx"])

if file:

    if file.name.endswith(".csv"):
        df = pd.read_csv(file)

    else:
        df = pd.read_excel(file, engine="openpyxl")

    # ---------- SIDEBAR ----------

    st.sidebar.header("Dataset Preview")
    st.sidebar.dataframe(df.head())

    st.sidebar.write("Columns:")
    st.sidebar.write(list(df.columns))

    # ---------- KPI SECTION ----------

    st.subheader("Dataset Overview")

    col1, col2, col3 = st.columns(3)

    col1.metric("Total Cars", len(df))
    col2.metric("Average Price", int(df["price"].mean()))
    col3.metric("Average Mileage", int(df["mileage"].mean()))

    # ---------- USER QUERY ----------

    query = st.text_input("Ask a business question")

    if st.button("Generate Analysis"):

        q = query.lower()

        result = None

        # ---------- QUERY HANDLING ----------

        if "average price" in q and "model" in q:
            result = df.groupby("model")["price"].mean().reset_index()

        elif "price over the years" in q or "price changed over the years" in q:
            result = df.groupby("year")["price"].mean().reset_index()

        elif "most expensive cars" in q or "top expensive" in q:
            result = df.sort_values("price", ascending=False).head(10)

        elif "mileage by year" in q:
            result = df.groupby("year")["mileage"].mean().reset_index()

        elif "fuel type is most common" in q or "fuel distribution" in q:
            result = df["fuelType"].value_counts().reset_index()
            result.columns = ["fuelType","count"]

        elif "price by transmission" in q or "automatic cars cost more" in q:
            result = df.groupby("transmission")["price"].mean().reset_index()

        elif "best fuel efficiency" in q or "best mpg" in q:
            result = df.groupby("model")["mpg"].mean().reset_index()

        elif "engine size" in q:
            result = df.groupby("model")["engineSize"].mean().reset_index()

        elif "tax by year" in q:
            result = df.groupby("year")["tax"].mean().reset_index()

        else:
            st.warning("Question not recognized. Try another question.")
            st.stop()

        # ---------- SHOW DATA ----------

        st.subheader("Result Data")
        st.dataframe(result)

        # ---------- AUTO CHART SELECTION ----------

        if len(result.columns) >= 2:

            x = result.columns[0]
            y = result.columns[1]

            st.subheader("Visualizations")

            col1, col2 = st.columns(2)

            # Bar chart
            with col1:
                fig1 = px.bar(result, x=x, y=y,
                              title="Bar Chart")
                st.plotly_chart(fig1, use_container_width=True)

            # Line chart
            with col2:
                fig2 = px.line(result, x=x, y=y,
                               title="Line Chart")
                st.plotly_chart(fig2, use_container_width=True)

            # Pie chart for distributions
            if "count" in y.lower() or "fueltype" in x.lower():

                fig3 = px.pie(result,
                              names=x,
                              values=y,
                              title="Distribution")

                st.plotly_chart(fig3, use_container_width=True)

        # ---------- INSIGHTS ----------

        st.subheader("Statistical Insights")
        st.write(result.describe())

        # ---------- CORRELATION HEATMAP ----------

        numeric_cols = df.select_dtypes(include="number")

        if len(numeric_cols.columns) > 1:

            st.subheader("Correlation Heatmap")

            corr = numeric_cols.corr()

            fig = px.imshow(corr,
                            text_auto=True,
                            title="Feature Correlation")

            st.plotly_chart(fig, use_container_width=True)