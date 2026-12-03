import hashlib
import json
import os
import random
import string

import streamlit as st

DB_FILE = "data.json"
MAX_DEPOSIT = 10000

st.set_page_config(page_title="Simple Bank", page_icon="🏦", layout="centered")


# ---------- Storage ----------
def load_data():
    if not os.path.exists(DB_FILE):
        save_data([])
    try:
        with open(DB_FILE, "r") as f:
            return json.load(f)
    except (json.JSONDecodeError, OSError):
        return []


def save_data(data):
    tmp = DB_FILE + ".tmp"
    with open(tmp, "w") as f:
        json.dump(data, f, indent=4)
    os.replace(tmp, DB_FILE)  # atomic write, avoids corrupting data.json


# ---------- Helpers ----------
def hash_pin(account_no, pin):
    return hashlib.sha256(f"{account_no}:{pin}".encode()).hexdigest()


def pin_matches(user, pin):
    if "pin_hash" in user:
        return user["pin_hash"] == hash_pin(user["account_no"], pin)
    return str(user.get("pin")) == str(pin)  # accounts from the old script


def find_user(data, account_no, pin):
    account_no = account_no.strip()
    for u in data:
        if u["account_no"] == account_no and pin_matches(u, pin):
            return u
    return None


def generate_account(existing):
    while True:
        chars = (
            random.choices(string.digits, k=3)
            + random.choices(string.ascii_letters, k=2)
            + random.choices("!@#$^&*", k=1)
        )
        random.shuffle(chars)
        acc = "".join(chars)
        if acc not in {u["account_no"] for u in existing}:
            return acc


def valid_pin(pin):
    return pin.isdigit() and len(pin) == 4


def valid_phone(phone):
    return phone.isdigit() and len(phone) == 10


def login_fields(prefix):
    c1, c2 = st.columns(2)
    acc = c1.text_input("Account number", key=f"{prefix}_acc")
    pin = c2.text_input("PIN", type="password", max_chars=4, key=f"{prefix}_pin")
    return acc, pin


def public_details(user):
    hidden = {"pin", "pin_hash"}
    return {k: v for k, v in user.items() if k not in hidden}


# ---------- Pages ----------
def create_account():
    st.subheader("Open a new account")
    with st.form("create", clear_on_submit=False):
        name = st.text_input("Full name")
        c1, c2 = st.columns(2)
        age = c1.number_input("Age", min_value=0, max_value=120, value=18, step=1)
        phone = c2.text_input("Phone number (10 digits)", max_chars=10)
        email = st.text_input("Email address")
        c3, c4 = st.columns(2)
        pin = c3.text_input("Choose a 4-digit PIN", type="password", max_chars=4)
        pin2 = c4.text_input("Confirm PIN", type="password", max_chars=4)
        submit = st.form_submit_button("Create account", type="primary")

    if not submit:
        return
    errors = []
    if not name.strip():
        errors.append("Enter your name.")
    if age < 18:
        errors.append("You must be at least 18 to open an account.")
    if not valid_phone(phone):
        errors.append("Phone number must be exactly 10 digits.")
    if "@" not in email or "." not in email:
        errors.append("Enter a valid email address.")
    if not valid_pin(pin):
        errors.append("PIN must be exactly 4 digits.")
    elif pin != pin2:
        errors.append("The two PINs don't match.")
    if errors:
        for e in errors:
            st.error(e)
        return

    data = load_data()
    acc = generate_account(data)
    data.append(
        {
            "name": name.strip(),
            "age": int(age),
            "Phone": int(phone),
            "email": email.strip(),
            "pin_hash": hash_pin(acc, pin),
            "account_no": acc,
            "Balance": 0,
        }
    )
    save_data(data)
    st.success("Account created.")
    st.info("Your account number (save it, you need it to log in):")
    st.code(acc, language=None)


def deposit():
    st.subheader("Deposit money")
    with st.form("deposit"):
        acc, pin = login_fields("dep")
        amount = st.number_input(
            f"Amount (max {MAX_DEPOSIT:,} per deposit)", min_value=0, step=100
        )
        submit = st.form_submit_button("Deposit", type="primary")
    if not submit:
        return
    data = load_data()
    user = find_user(data, acc, pin)
    if not user:
        st.error("Account number or PIN is incorrect.")
    elif amount <= 0:
        st.error("Enter an amount greater than 0.")
    elif amount > MAX_DEPOSIT:
        st.error(f"You can deposit at most {MAX_DEPOSIT:,} at a time.")
    else:
        user["Balance"] += int(amount)
        save_data(data)
        st.success(f"Deposited {int(amount):,}. New balance: {user['Balance']:,}")


def withdraw():
    st.subheader("Withdraw money")
    with st.form("withdraw"):
        acc, pin = login_fields("wd")
        amount = st.number_input("Amount", min_value=0, step=100)
        submit = st.form_submit_button("Withdraw", type="primary")
    if not submit:
        return
    data = load_data()
    user = find_user(data, acc, pin)
    if not user:
        st.error("Account number or PIN is incorrect.")
    elif amount <= 0:
        st.error("Enter an amount greater than 0.")
    elif amount > user["Balance"]:
        st.error(f"Insufficient balance. You have {user['Balance']:,}.")
    else:
        user["Balance"] -= int(amount)
        save_data(data)
        st.success(f"Withdrew {int(amount):,}. New balance: {user['Balance']:,}")


def show_details():
    st.subheader("Account details")
    with st.form("details"):
        acc, pin = login_fields("det")
        submit = st.form_submit_button("Show details", type="primary")
    if not submit:
        return
    user = find_user(load_data(), acc, pin)
    if not user:
        st.error("Account number or PIN is incorrect.")
        return
    st.metric("Balance", f"{user['Balance']:,}")
    st.table({k: [v] for k, v in public_details(user).items() if k != "Balance"})


def update_details():
    st.subheader("Update your details")
    st.caption(
        "Leave a field empty to keep it as it is. "
        "Account number and balance can't be changed."
    )
    with st.form("update"):
        acc, pin = login_fields("upd")
        st.divider()
        c1, c2 = st.columns(2)
        name = c1.text_input("New name")
        age = c2.text_input("New age")
        email = c1.text_input("New email")
        phone = c2.text_input("New phone (10 digits)", max_chars=10)
        new_pin = st.text_input("New 4-digit PIN", type="password", max_chars=4)
        submit = st.form_submit_button("Save changes", type="primary")
    if not submit:
        return

    data = load_data()
    user = find_user(data, acc, pin)
    if not user:
        st.error("Account number or PIN is incorrect.")
        return

    errors = []
    if age and (not age.isdigit() or int(age) < 18):
        errors.append("Age must be a number, 18 or above.")
    if phone and not valid_phone(phone):
        errors.append("Phone number must be exactly 10 digits.")
    if email and ("@" not in email or "." not in email):
        errors.append("Enter a valid email address.")
    if new_pin and not valid_pin(new_pin):
        errors.append("PIN must be exactly 4 digits.")
    if errors:
        for e in errors:
            st.error(e)
        return

    if name.strip():
        user["name"] = name.strip()
    if age:
        user["age"] = int(age)
    if email.strip():
        user["email"] = email.strip()
    if phone:
        user["Phone"] = int(phone)
    if new_pin:
        user["pin_hash"] = hash_pin(user["account_no"], new_pin)
        user.pop("pin", None)
    save_data(data)
    st.success("Details updated.")


def delete_account():
    st.subheader("Delete your account")
    st.warning("This permanently removes your account and balance.")
    with st.form("delete"):
        acc, pin = login_fields("del")
        confirm = st.checkbox("Yes, I want to delete my account")
        submit = st.form_submit_button("Delete account")
    if not submit:
        return
    data = load_data()
    user = find_user(data, acc, pin)
    if not user:
        st.error("Account number or PIN is incorrect.")
    elif not confirm:
        st.info("Tick the confirmation box to delete the account.")
    else:
        data.remove(user)
        save_data(data)
        st.success("Account deleted.")


# ---------- Layout ----------
st.title("🏦 Simple Bank")

PAGES = {
    "Open account": create_account,
    "Deposit": deposit,
    "Withdraw": withdraw,
    "Account details": show_details,
    "Update details": update_details,
    "Delete account": delete_account,
}

page = st.sidebar.radio("Menu", list(PAGES))
st.sidebar.caption("Demo project. Don't enter real banking details.")
PAGES[page]()
