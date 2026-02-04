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

st.title("🏪 Inventory Management System")

menu = st.sidebar.selectbox(
    "Menu",
    ["Add Product", "View Inventory", "Daily Sales"]
)

# add product
if menu == "Add Product":
    st.subheader("Add Product")

    name = st.text_input("Product Name")
    price = st.number_input("Price", min_value=0.0)
    stock = st.number_input("Stock", min_value=0, step=1)

    if st.button("Add Product"):
        conn = get_conn()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO products(name, price, stock) VALUES(%s,%s,%s)",
            (name, price, stock)
        )
        conn.commit()
        conn.close()
        st.success("Product added successfully")

# view inventory
elif menu == "View Inventory":
    conn = get_conn()
    df = pd.read_sql("SELECT * FROM products", conn)
    conn.close()
    st.dataframe(df)

# daily sales
elif menu == "Daily Sales":
    conn = get_conn()
    today = date.today()
    df = pd.read_sql(
        "SELECT SUM(total_amount) AS total FROM bills WHERE bill_date=%s",
        conn,
        params=(today,)
    )
    conn.close()

    total = df["total"][0] if df["total"][0] else 0
    st.metric("Today's Sales", f"₹ {total}")
