import streamlit as st
import pandas as pd
from analytics import load_data, answer_query
import plotly.express as px


st.set_page_config(page_title="Data Analytics Chatbot", layout="wide")


@st.cache_data
def _load(path):
    return load_data(path)


def init_session():
    if 'messages' not in st.session_state:
        st.session_state.messages = []


init_session()

st.title("Data Analytics Chatbot & Dashboard")

with st.sidebar:
    st.header("Data Options")
    uploaded = st.file_uploader("Upload CSV dataset", type=['csv'])
    use_sample = st.checkbox("Use sample dataset", value=True)

    if use_sample and uploaded is None:
        data_path = 'data/sample_data.csv'
    elif uploaded is not None:
        data_path = uploaded
    else:
        data_path = None

df = _load(data_path) if data_path else pd.DataFrame()

tab1, tab2, tab3 = st.tabs(["Data", "Visualizations", "Chatbot"])

with tab1:
    st.header("Dataset Preview")
    if df.empty:
        st.info("No dataset loaded. Upload a CSV or enable the sample dataset.")
    else:
        st.dataframe(df)

with tab2:
    st.header("Prebuilt Visualizations")
    if df.empty:
        st.info("Load a dataset to see visualizations.")
    else:
        col1, col2 = st.columns(2)
        with col1:
            st.subheader("Total Sales by Category")
            agg = df.groupby('Category', as_index=False)['Sales'].sum()
            fig1 = px.bar(agg, x='Category', y='Sales', title='Total Sales by Category')
            st.plotly_chart(fig1, use_container_width=True)
        with col2:
            st.subheader("Sales vs Profit")
            fig2 = px.scatter(df, x='Sales', y='Profit', color='Category', size='Quantity', title='Sales vs Profit')
            st.plotly_chart(fig2, use_container_width=True)

with tab3:
    st.header("Ask the Dataset")
    if df.empty:
        st.info("Load a dataset to ask questions.")
    else:
        user_input = st.text_input("Enter your question", key='input')
        if st.button("Ask") and user_input:
            text, figs = answer_query(df, user_input)
            st.session_state.messages.append(("User", user_input))
            st.session_state.messages.append(("Bot", text))
            for role, msg in st.session_state.messages[-4:]:
                if role == 'User':
                    st.markdown(f"**User:** {msg}")
                else:
                    st.markdown(f"**Bot:** {msg}")
            for f in figs:
                st.plotly_chart(f, use_container_width=True)

    st.markdown("---")
    st.write("Try queries like: 'summary', 'total sales', 'average profit', 'plot sales by category', 'sales vs profit', 'top 5 sales', 'filter region North'.")
