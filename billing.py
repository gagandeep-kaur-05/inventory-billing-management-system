import streamlit as st
import pandas as pd
import mysql.connector
from datetime import date

def get_conn():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="root",
        database="inventory_billing"
    )

st.title("🧾 Billing System")

if "cart" not in st.session_state:
    st.session_state.cart = []

conn = get_conn()
products = pd.read_sql("SELECT * FROM products", conn)
conn.close()

col1, col2 = st.columns(2)

with col1:
    product = st.selectbox(
        "Select Product",
        products["name"]
    )
with col2:
    qty = st.number_input("Quantity", min_value=1, step=1)

if st.button("Add to Cart"):
    item = products[products["name"] == product].iloc[0]
    st.session_state.cart.append({
        "product_id": item["id"],
        "name": product,
        "price": item["price"],
        "quantity": qty
    })

# cart
if st.session_state.cart:
    st.subheader("Cart")
    cart_df = pd.DataFrame(st.session_state.cart)
    cart_df["total"] = cart_df["price"] * cart_df["quantity"]
    st.dataframe(cart_df)

    total_amount = cart_df["total"].sum()
    st.metric("Total Bill", f"₹ {total_amount}")

    if st.button("Generate Bill"):
        conn = get_conn()
        cursor = conn.cursor()

        cursor.execute(
            "INSERT INTO bills(bill_date, total_amount) VALUES(%s,%s)",
            (date.today(), total_amount)
        )
        bill_id = cursor.lastrowid

        for item in st.session_state.cart:
            cursor.execute(
                "INSERT INTO bill_items(bill_id, product_id, quantity) VALUES(%s,%s,%s)",
                (bill_id, item["product_id"], item["quantity"])
            )
            cursor.execute(
                "UPDATE products SET stock = stock - %s WHERE id=%s",
                (item["quantity"], item["product_id"])
            )

        conn.commit()
        conn.close()
        st.session_state.cart = []

        bill_text = f"Bill ID: {bill_id}\nTotal Amount: ₹{total_amount}"
        st.download_button(
            "Download Bill",
            bill_text,
            file_name="bill.txt"
        )

        st.success("Bill generated successfully")
