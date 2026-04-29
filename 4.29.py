import streamlit as st
import sqlite3
import pandas as pd
import matplotlib.pyplot as plt
from datetime import date

def init_db():
    conn = sqlite3.connect('library.db')
    c = conn.cursor()

    c.execute('''CREATE TABLE IF NOT EXISTS user
                 (user_id INTEGER PRIMARY KEY AUTOINCREMENT,
                  username TEXT NOT NULL UNIQUE,
                  password TEXT NOT NULL,
                  role TEXT DEFAULT "普通用户")''')

    c.execute('''CREATE TABLE IF NOT EXISTS book
                 (book_id INTEGER PRIMARY KEY AUTOINCREMENT,
                  title TEXT NOT NULL,
                  author TEXT NOT NULL,
                  category TEXT,
                  status TEXT DEFAULT "可借阅",
                  publish_date DATE)''')

    c.execute('''CREATE TABLE IF NOT EXISTS borrow_record
                 (record_id INTEGER PRIMARY KEY AUTOINCREMENT,
                  user_id INTEGER,
                  book_id INTEGER,
                  borrow_date DATE DEFAULT CURRENT_DATE,
                  return_date DATE)''')

    conn.commit()
    conn.close()

def get_conn():
    conn = sqlite3.connect('library.db')
    conn.row_factory = sqlite3.Row
    return conn

def main():
    st.set_page_config(page_title="图书管理系统", page_icon="📚")
    st.title("📚 个人图书管理系统")
    menu = ["首页", "图书管理", "借阅记录", "用户管理"]
    choice = st.sidebar.selectbox("导航菜单", menu)

    conn = get_conn()

    if choice == "首页":
        st.subheader("📊 系统统计")
        total = conn.execute("SELECT COUNT(*) FROM book").fetchone()[0]
        available = conn.execute("SELECT COUNT(*) FROM book WHERE status='可借阅'").fetchone()[0]
        borrowed = conn.execute("SELECT COUNT(*) FROM book WHERE status='已借出'").fetchone()[0]
        users = conn.execute("SELECT COUNT(*) FROM user").fetchone()[0]

        col1, col2, col3, col4 = st.columns(4)
        col1.metric("总图书", total)
        col2.metric("可借阅", available)
        col3.metric("已借出", borrowed)
        col4.metric("总用户", users)

        if total > 0:
            fig, ax = plt.subplots()
            ax.pie([available, borrowed], labels=["可借阅", "已借出"], autopct='%1.1f%%')
            st.pyplot(fig)
        else:
            st.info("请先去【图书管理】添加图书")

    elif choice == "图书管理":
        st.subheader("📖 图书列表")
        books = pd.read_sql("SELECT * FROM book", conn)
        st.dataframe(books, use_container_width=True)

        st.divider()
        st.subheader("➕ 添加图书")
        with st.form("add_book"):
            title = st.text_input("书名")
            author = st.text_input("作者")
            category = st.text_input("分类")
            publish_date = st.date_input("出版日期")
            submit = st.form_submit_button("添加")

            if submit:
                conn.execute(
                    "INSERT INTO book (title, author, category, publish_date) VALUES (?,?,?,?)",
                    (title, author, category, publish_date)
                )
                conn.commit()
                st.success("添加成功！")
                st.rerun()

        st.divider()
        st.subheader("✏️ 修改图书状态")
        book_list = conn.execute("SELECT book_id, title FROM book").fetchall()
        book_dict = {f"{b['title']} (ID:{b['book_id']})": b["book_id"] for b in book_list}
        if book_dict:
            selected = st.selectbox("选择图书", list(book_dict.keys()))
            status = st.radio("状态", ["可借阅", "已借出"])
            if st.button("更新状态"):
                conn.execute("UPDATE book SET status=? WHERE book_id=?", (status, book_dict[selected]))
                conn.commit()
                st.success("状态已更新！")
                st.rerun()
        else:
            st.info("请先添加图书")

    elif choice == "借阅记录":
        st.subheader("📄 全部借阅记录")
        records = pd.read_sql('''
            SELECT r.record_id, u.username, b.title, r.borrow_date, r.return_date
            FROM borrow_record r
            LEFT JOIN user u ON r.user_id = u.user_id
            LEFT JOIN book b ON r.book_id = b.book_id
        ''', conn)
        st.dataframe(records, use_container_width=True)

    elif choice == "用户管理":
        st.subheader("👤 用户列表")
        users = pd.read_sql("SELECT user_id, username, role FROM user", conn)
        st.dataframe(users, use_container_width=True)

        st.divider()
        st.subheader("➕ 添加用户")
        with st.form("add_user"):
            username = st.text_input("用户名")
            pwd = st.text_input("密码", type="password")
            role = st.selectbox("角色", ["普通用户", "管理员"])
            sub = st.form_submit_button("添加用户")
            if sub:
                try:
                    conn.execute("INSERT INTO user (username, password, role) VALUES (?,?,?)",
                                 (username, pwd, role))
                    conn.commit()
                    st.success("用户添加成功！")
                    st.rerun()
                except:
                    st.error("用户名已存在")

    conn.close()

if __name__ == '__main__':
    init_db()
    main()