import pandas as pd
import streamlit as st
from cache_service import get_or_extract
from database import delete, init_db, list_all
from gemini_service import get_client
from image_utils import load_image, to_png_bytes

st.set_page_config(page_title="Receipt Reader", layout="wide")
st.title("AI-Powered Receipt Reader v0")
init_db()


@st.cache_resource
def client():
    return get_client()


def fmt(v):
    return "—" if v is None else str(v)


def show(rec, key):
    r = rec["receipt"]
    c1, c2, c3 = st.columns(3)
    c1.metric("Merchant", fmt(r.merchant_name))
    c2.metric("Date", fmt(r.receipt_date))
    c3.metric("Currency", fmt(r.currency_code))

    df = pd.DataFrame([i.model_dump(mode="json") for i in r.items])
    st.dataframe(df)

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Subtotal", fmt(r.subtotal))
    c2.metric("Tax", fmt(r.tax))
    c3.metric("Discount", fmt(r.discount))
    c4.metric("Total", fmt(r.total))

    if rec["warnings"]:
        st.warning("; ".join(rec["warnings"]))
    if rec["ambiguous"]:
        st.info("Ambiguous fields: " + ", ".join(rec["ambiguous"]))

    j = r.model_dump_json(indent=2)
    with st.expander("Validated JSON"):
        st.code(j, language="json")
    d1, d2 = st.columns(2)
    d1.download_button("Download JSON", j, "receipt.json", "application/json", key=f"j{key}")
    d2.download_button("Download CSV", df.to_csv(index=False), "receipt.csv", "text/csv", key=f"c{key}")


extract_tab, history_tab = st.tabs(["Extract", "History"])

with extract_tab:
    up = st.file_uploader("Upload a receipt", type=["jpg", "jpeg", "png"])
    if up:
        try:
            img = load_image(up.getvalue())
        except ValueError as e:
            st.error(str(e))
            st.stop()
        st.image(img, caption="Preview", width=300)
        if st.button("Extract"):
            with st.spinner("Reading receipt..."):
                rec, hit, err = get_or_extract(client(), to_png_bytes(img))
            if err:
                st.error(err)
            else:
                st.success("Loaded from cache" if hit else "Extracted with Gemini")
                st.session_state["rec"] = rec
        if "rec" in st.session_state:
            show(st.session_state["rec"], "cur")

with history_tab:
    for rec in list_all():
        r = rec["receipt"]
        with st.expander(f"#{rec['id']} | {fmt(r.merchant_name)} | total {fmt(r.total)} | {rec['created_at']}"):
            show(rec, f"h{rec['id']}")
            if st.button("Delete", key=f"del{rec['id']}"):
                delete(rec["id"])
                st.rerun()
