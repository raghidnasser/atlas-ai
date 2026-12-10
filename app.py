import streamlit as st
import pandas as pd
import plotly.express as px
from io import BytesIO

st.set_page_config(page_title="ATLAS AI | Sales & Profit", page_icon="📊", layout="wide")

TEXT = {
    "English": {
        "title": "ATLAS AI", "subtitle": "Sales & Profit Intelligence",
        "upload": "Upload sales data (CSV or Excel)", "language": "Language",
        "overview": "Business overview", "sales": "Net sales", "cost": "Cost of goods",
        "profit": "Gross profit", "margin": "Gross margin", "trend": "Sales trend",
        "products": "Top products by gross profit", "customers": "Top customers by net sales",
        "table": "Processed sales data", "template": "Expected columns",
        "date": "date", "product": "product", "customer": "customer",
        "no_data": "Upload a CSV or Excel file to begin.",
        "bad": "The uploaded file is missing required columns:",
        "note": "Prototype note: results are based only on the uploaded data. Gross profit excludes operating expenses, tax, delivery, and other overhead unless included in unit_cost.",
        "rows": "Rows analyzed", "download": "Download processed data",
        "currency": "Currency is not inferred. Values are displayed as provided in the source file."
    },
    "العربية": {
        "title": "ATLAS AI", "subtitle": "ذكاء المبيعات والأرباح",
        "upload": "ارفع بيانات المبيعات (CSV أو Excel)", "language": "اللغة",
        "overview": "نظرة عامة على الأعمال", "sales": "صافي المبيعات", "cost": "تكلفة البضائع",
        "profit": "إجمالي الربح", "margin": "هامش الربح الإجمالي", "trend": "اتجاه المبيعات",
        "products": "أفضل المنتجات حسب إجمالي الربح", "customers": "أفضل العملاء حسب صافي المبيعات",
        "table": "بيانات المبيعات بعد المعالجة", "template": "الأعمدة المطلوبة",
        "date": "التاريخ", "product": "المنتج", "customer": "العميل",
        "no_data": "ارفع ملف CSV أو Excel للبدء.",
        "bad": "الملف لا يحتوي على الأعمدة المطلوبة:",
        "note": "ملاحظة: النتائج مبنية فقط على البيانات المرفوعة. إجمالي الربح لا يشمل المصاريف التشغيلية أو الضرائب أو التوصيل إلا إذا كانت مدرجة ضمن تكلفة الوحدة.",
        "rows": "عدد السجلات المحللة", "download": "تنزيل البيانات المعالجة",
        "currency": "لا يتم استنتاج العملة تلقائياً. تُعرض القيم كما وردت في الملف."
    }
}

st.sidebar.header("ATLAS GLOBAL")
lang = st.sidebar.selectbox("Language / اللغة", ["العربية", "English"], index=0)
t = TEXT[lang]
st.title(t["title"])
st.caption(t["subtitle"])

st.markdown(f"**{t['template']}**: `date`, `product`, `customer`, `quantity`, `unit_price`, `unit_cost`")
st.caption("Optional column: `discount_amount` (defaults to 0). Use one row per product line on an invoice.")

uploaded = st.file_uploader(t["upload"], type=["csv", "xlsx", "xls"])

def read_file(file):
    if file.name.lower().endswith(".csv"):
        try:
            return pd.read_csv(file)
        except UnicodeDecodeError:
            file.seek(0)
            return pd.read_csv(file, encoding="latin-1")
    return pd.read_excel(file)

if uploaded is None:
    st.info(t["no_data"])
    st.subheader("Sample data / بيانات تجريبية")
    sample = pd.DataFrame([
        ["2026-12-01", "Rice 5kg", "Customer A", 20, 12.0, 9.0, 5.0],
        ["2026-12-02", "Olive Oil 1L", "Customer B", 12, 18.0, 13.0, 0.0],
        ["2026-12-03", "Rice 5kg", "Customer C", 35, 12.0, 9.0, 10.0],
    ], columns=["date","product","customer","quantity","unit_price","unit_cost","discount_amount"])
    st.dataframe(sample, use_container_width=True, hide_index=True)
    st.stop()

try:
    df = read_file(uploaded)
except Exception as e:
    st.error(f"Could not read file: {e}")
    st.stop()

required = ["date", "product", "customer", "quantity", "unit_price", "unit_cost"]
missing = [c for c in required if c not in df.columns]
if missing:
    st.error(f"{t['bad']} {', '.join(missing)}")
    st.write("Required columns:", required)
    st.stop()

if "discount_amount" not in df.columns:
    df["discount_amount"] = 0

for col in ["quantity", "unit_price", "unit_cost", "discount_amount"]:
    df[col] = pd.to_numeric(df[col], errors="coerce")

df["date"] = pd.to_datetime(df["date"], errors="coerce")
df = df.dropna(subset=["date", "quantity", "unit_price", "unit_cost"]).copy()
df["gross_sales"] = df["quantity"] * df["unit_price"]
df["net_sales"] = df["gross_sales"] - df["discount_amount"].fillna(0)
df["cost_of_goods"] = df["quantity"] * df["unit_cost"]
df["gross_profit"] = df["net_sales"] - df["cost_of_goods"]
df["gross_margin_pct"] = (df["gross_profit"] / df["net_sales"].replace(0, pd.NA)) * 100

if df.empty:
    st.warning("No valid rows found after checking dates and numeric fields.")
    st.stop()

total_sales = df["net_sales"].sum()
total_cost = df["cost_of_goods"].sum()
total_profit = df["gross_profit"].sum()
margin = (total_profit / total_sales * 100) if total_sales else 0

st.header(t["overview"])
c1, c2, c3, c4 = st.columns(4)
c1.metric(t["sales"], f"{total_sales:,.2f}")
c2.metric(t["cost"], f"{total_cost:,.2f}")
c3.metric(t["profit"], f"{total_profit:,.2f}")
c4.metric(t["margin"], f"{margin:,.1f}%")
st.caption(f"{t['rows']}: {len(df):,}. {t['currency']}")

trend = df.groupby(df["date"].dt.date, as_index=False)["net_sales"].sum()
trend.columns = ["date", "net_sales"]
left, right = st.columns(2)
with left:
    st.subheader(t["trend"])
    fig = px.line(trend, x="date", y="net_sales", markers=True)
    st.plotly_chart(fig, use_container_width=True)
with right:
    st.subheader(t["products"])
    by_product = df.groupby("product", as_index=False)["gross_profit"].sum().sort_values("gross_profit", ascending=False).head(10)
    fig2 = px.bar(by_product, x="gross_profit", y="product", orientation="h")
    st.plotly_chart(fig2, use_container_width=True)

st.subheader(t["customers"])
by_customer = df.groupby("customer", as_index=False)["net_sales"].sum().sort_values("net_sales", ascending=False).head(10)
st.dataframe(by_customer, use_container_width=True, hide_index=True)

st.subheader(t["table"])
st.dataframe(df, use_container_width=True, hide_index=True)
csv_bytes = df.to_csv(index=False).encode("utf-8-sig")
st.download_button(t["download"], data=csv_bytes, file_name="atlas_ai_processed_sales.csv", mime="text/csv")
st.caption(t["note"])
