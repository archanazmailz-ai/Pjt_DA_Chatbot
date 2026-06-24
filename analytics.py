import re
import pandas as pd
import numpy as np
import plotly.express as px


def load_data(path):
    df = pd.read_csv(path, parse_dates=["Date"]) if path else pd.DataFrame()
    return df


def _extract_number(text):
    m = re.search(r"(\d+)", text)
    return int(m.group(1)) if m else None


def answer_query(df: pd.DataFrame, query: str):
    """Return (text_answer, [plotly_figs]) based on simple rule parsing of `query`."""
    if df is None or df.empty:
        return "Dataset is empty. Please upload or load a dataset.", []

    q = query.lower()
    figs = []

    if any(w in q for w in ("summary", "describe", "overview")):
        return df.describe(include='all').to_string(), []

    if "mean" in q or "average" in q:
        if "sales" in q:
            return f"Average Sales: {df['Sales'].mean():.2f}", []
        if "profit" in q:
            return f"Average Profit: {df['Profit'].mean():.2f}", []

    if "sum" in q or "total" in q:
        if "sales" in q:
            return f"Total Sales: {df['Sales'].sum():.2f}", []
        if "profit" in q:
            return f"Total Profit: {df['Profit'].sum():.2f}", []

    if "max" in q or "maximum" in q or "highest" in q:
        if "sales" in q:
            row = df.loc[df['Sales'].idxmax()]
            return f"Highest sales: {row['Sales']:.2f} on {row['Date'].date()} (Category: {row['Category']})", []

    if "min" in q or "minimum" in q or "lowest" in q:
        if "sales" in q:
            row = df.loc[df['Sales'].idxmin()]
            return f"Lowest sales: {row['Sales']:.2f} on {row['Date'].date()} (Category: {row['Category']})", []

    if "correlation" in q or ("sales" in q and "profit" in q and "cor" in q):
        corr = df[['Sales', 'Profit']].corr().iloc[0, 1]
        return f"Correlation between Sales and Profit: {corr:.3f}", []

    if "top" in q and "sales" in q:
        n = _extract_number(q) or 5
        top = df.nlargest(n, 'Sales')
        return top.to_string(index=False), []

    if "filter" in q and "region" in q:
        m = re.search(r"region\s*[:=]?\s*(north|south|east|west)", q)
        if m:
            region = m.group(1).capitalize()
            sub = df[df['Region'] == region]
            return f"Filtered {len(sub)} rows for region {region}", []
        return "Specify a region (North, South, East, West).", []

    # Visualizations
    if "sales by category" in q or "plot sales by category" in q or "sales per category" in q:
        agg = df.groupby('Category', as_index=False)['Sales'].sum()
        fig = px.bar(agg, x='Category', y='Sales', title='Total Sales by Category')
        figs.append(fig)
        return "Here is Sales by Category:", figs

    if "sales vs profit" in q or "sales and profit" in q or "scatter" in q:
        fig = px.scatter(df, x='Sales', y='Profit', color='Category', size='Quantity', title='Sales vs Profit')
        figs.append(fig)
        return "Here is the Sales vs Profit scatter:", figs

    if "plot" in q and "quantity" in q:
        agg = df.groupby('Date', as_index=False)['Quantity'].sum()
        fig = px.line(agg, x='Date', y='Quantity', title='Quantity over Time')
        figs.append(fig)
        return "Quantity over time:", figs

    # Fallback: try to find a numeric/stat query
    if any(col.lower() in q for col in df.columns):
        # try to compute mean for mentioned numeric column
        for col in ['Sales', 'Profit', 'Quantity']:
            if col.lower() in q:
                return f"{col} — mean: {df[col].mean():.2f}, sum: {df[col].sum():.2f}, min: {df[col].min():.2f}, max: {df[col].max():.2f}", []

    return "I couldn't parse that question. Try asking for a summary, totals, mean, top N sales, or 'plot sales by category'.", []
