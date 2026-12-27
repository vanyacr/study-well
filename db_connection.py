import streamlit as st
import mysql.connector
from mysql.connector import Error
import pandas as pd
import sqlite3
import guest

def get_db_config():
    """Securely fetches credentials from secrets."""
    return {
        'host': st.secrets["database"]["host"],
        'user': st.secrets["database"]["user"],
        'password': st.secrets["database"]["password"],
        'database': st.secrets["database"]["database"]
    }

def get_live_connection():
    if "guest_db" in st.session_state:
        return st.session_state.guest_db
    try:
        conn = st.session_state.get("mysql_db")
        if conn is None or not conn.is_connected():
            conn = mysql.connector.connect(**get_db_config(), connection_timeout=4, autocommit=True)
            st.session_state.mysql_db = conn
        return conn
    except (Error, KeyError, FileNotFoundError):
        st.error("StudyWell could not reach MySQL. Check your database settings or try guest mode.")
        if st.session_state.get("logged_in"):
            st.stop()
        return None


def execute_query(query, params=None, fetch=None):
    conn = get_live_connection()
    if conn is None:
        return None
    cursor = None
    try:
        if isinstance(conn, sqlite3.Connection):
            cursor = guest.query(conn, query, params)
        else:
            cursor = conn.cursor()
            cursor.execute(query, params)
        if fetch == "one":
            return cursor.fetchone()
        if fetch == "all":
            return pd.DataFrame(cursor.fetchall(), columns=cursor.column_names if hasattr(cursor, "column_names")
                                else [col[0] for col in cursor.description])
        conn.commit()
        return cursor.lastrowid
    except (Error, sqlite3.Error):
        conn.rollback()
        st.error("Could not save or load this entry. Check for duplicate entries and try again.")
        st.stop()
    finally:
        if cursor is not None:
            cursor.close()


def call_procedure(proc_name, args=()):
    conn = get_live_connection()
    if conn is None:
        return None
    if isinstance(conn, sqlite3.Connection):
        if proc_name == "sp_CompleteTask" and guest.unlocked(conn, args[1]):
            execute_query("UPDATE Tasks SET Status='Completed' WHERE TaskID=%s", (args[1],))
            return args
        return None
    with conn.cursor() as cursor:
        try:
            result = cursor.callproc(proc_name, args)
            conn.commit()
            return result
        except Error:
            conn.rollback()
            st.error("Could not finish this action. Please check your details.")
            st.stop()


def call_function(func_name, args=()):
    if "guest_db" in st.session_state:
        if func_name == "fn_IsTaskUnlocked":
            return guest.unlocked(st.session_state.guest_db, args[0])
        raise ValueError("Unsupported guest function")
    placeholders = ", ".join(["%s"] * len(args))
    row = execute_query(f"SELECT {func_name}({placeholders})", args, fetch="one")
    return row[0] if row else None
