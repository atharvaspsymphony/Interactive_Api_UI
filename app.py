import streamlit as st
import requests
import json

BASE_URL = "https://developers.symphonyfintech.in/interactive"

st.set_page_config(page_title="Trading API Tester", layout="wide")

st.title("API Testing")

# Session state for token
if "token" not in st.session_state:
    st.session_state.token = ""

# Session state for user_type
if "user_type" not in st.session_state:
    st.session_state.user_type = ""

# Session state for clientids mapped
if "client_ids" not in st.session_state:
    st.session_state.client_ids = []


# Tabs (like windows)
tabs = st.tabs(["Login", "Place Order", "Modify Order", "Cancel Order", "Order History", "Tradebook", "Position"])
apporderid = ""
clientID = ""

# ---------------- LOGIN ----------------
with tabs[0]:
    st.header("Login")
    BASE_URL = st.text_input("Base URL", value=BASE_URL)
    secretKey = st.text_input("Secret Key", value="Quxk757@D2")
    appKey = st.text_input("App Key", value="69d73e3edfff5589fe9834")
    if st.session_state.token != "":
        token = st.text_input("Token", value=st.session_state.token)
        st.session_state.token = token

    if st.button("Login"):
        payload = {
            "secretKey": secretKey,
            "appKey": appKey
        }

        res = requests.post(f"{BASE_URL}/user/session", json=payload)

        if res.status_code == 200:
            try:
                st.success("Logged in successfully!")
                if res.json()["result"]["isInvestorClient"] == True:
                    user_type = "Investor"
                elif res.json()["result"]["isInvestorClient"] == False and res.json()["result"]["dealerProId"]=="":
                    user_type = "Regular Dealer"
                elif res.json()["result"]["dealerProId"]!="":
                    user_type = "Pro Dealer"
                token = res.json().get("result", {}).get("token", "")
                st.session_state.token = token
                st.session_state.user_type = user_type
                st.session_state.client_ids = res.json()["result"]["clientCodes"]
            except:
                st.error("Token not found", res.text)
        else:
            st.error("Login failed!")   

        st.json(res.json())

# ---------------- PLACE ORDER ----------------
with tabs[1]:
    st.header("Place Order")

    col1, col2 = st.columns(2)

    with col1:
        exchangeSegment = st.selectbox("Exchange", ["NSECM", "BSECM", "NSEFO", "BSEFO", "MCXFO"])
        exchangeInstrumentID = st.number_input("Instrument ID", value=2885)
        productType = st.selectbox("Product Type", ["NRML", "MIS", "CNC"])
        orderType = st.selectbox("Order Type", ["LIMIT", "MARKET"])
        clientID = st.selectbox("ClientID", st.session_state.client_ids, key="clientID1")
    

    with col2:
        orderSide = st.selectbox("Side", ["BUY", "SELL"])
        quantity = st.number_input("Quantity", value=1)
        limitPrice = st.number_input("Limit Price", value=0.0)
        stopPrice = st.number_input("Stop Price", value=0.0)
        orderUID = st.text_input("Order UniqueIdentifier", value="TEST_UI")

    if st.button("Place Order"):
        headers = {
            "Authorization": st.session_state.token,
            "Content-Type": "application/json"
        }

        payload = {
            "exchangeSegment": exchangeSegment,
            "exchangeInstrumentID": int(exchangeInstrumentID),
            "productType": productType,
            "orderType": orderType,
            "orderSide": orderSide,
            "timeInForce": "DAY",
            "disclosedQuantity": 0,
            "orderQuantity": int(quantity),
            "limitPrice": limitPrice,
            "stopPrice": stopPrice,
            "orderUniqueIdentifier": orderUID
        }
        if st.session_state.user_type == "Regular Dealer":
            payload["clientID"] = clientID
        elif st.session_state.user_type == "Pro Dealer":
            payload["clientID"] = "*****"

        res = requests.post(f"{BASE_URL}/orders", headers=headers, json=payload)
        if res.status_code == 200:
            st.success("Order placed successfully!")
            apporderid = res.json()["result"]["AppOrderID"]
        else:
            st.error("Order placement failed!")
        st.json(res.json())

# ---------------- MODIFY ORDER ----------------
with tabs[2]:
    st.header("Modify Order")

    appOrderID = st.text_input("App Order ID")
    clientID = st.selectbox("ClientID", st.session_state.client_ids, key="clientID2")
    col1, col2 = st.columns(2)

    with col1:
        modQty = st.number_input("Modified Quantity", value=1)
        modStop = st.number_input("Modified Stop Price", value=0.0)

    with col2:
        modLimit = st.number_input("Modified Limit Price", value=0.0)
        modUID = st.text_input("Order UID", value="MOD_UI")

    if st.button("Modify Order"):
        headers = {
            "Authorization": st.session_state.token,
            "Content-Type": "application/json"
        }

        payload = {
            "appOrderID": appOrderID,
            "modifiedProductType": "NRML",
            "modifiedOrderType": "LIMIT",
            "modifiedOrderQuantity": int(modQty),
            "modifiedDisclosedQuantity": 0,
            "modifiedLimitPrice": modLimit,
            "modifiedStopPrice": modStop,
            "modifiedTimeInForce": "DAY",
            "orderUniqueIdentifier": modUID
        }

        if st.session_state.user_type == "Regular Dealer":
            payload["clientID"] = clientID
        elif st.session_state.user_type == "Pro Dealer":
            payload["clientID"] = "*****"

        res = requests.put(f"{BASE_URL}/orders", headers=headers, json=payload)
        if res.status_code == 200:
            st.success("Order modified successfully!")
        else:
            st.error("Order modification failed!")

        st.json(res.json())

# ---------------- CANCEL ORDER ----------------
with tabs[3]:
    st.header("Cancel Order")

    cancel_id = st.text_input("App Order ID to Cancel")
    clientID = st.selectbox("ClientID", st.session_state.client_ids, key="clientID3")


    if st.button("Cancel Order"):
        headers = {
            "Authorization": st.session_state.token
        }

        if st.session_state.user_type == "Investor":
            res = requests.delete(
                f"{BASE_URL}/orders?appOrderID={cancel_id}",
                headers=headers
            )
        elif st.session_state.user_type == "Pro Dealer":
            clientID = "*****"
            res = requests.delete(
                f"{BASE_URL}/orders?appOrderID={cancel_id}&clientID={clientID}",
                headers=headers
            )
        elif st.session_state.user_type == "Regular Dealer":
            res = requests.delete(
                f"{BASE_URL}/orders?appOrderID={cancel_id}&clientID={clientID}",
                headers=headers
            )
        if res.status_code == 200:
            st.success("Order cancelled successfully!")
        else:
            st.error("Order cancellation failed!")
        st.json(res.json())

# ---------------- ORDER HISTORY ----------------
with tabs[4]:
    st.header("Order History")
    history_id = st.text_input("App Order ID", key="history_id_1", value=apporderid)
    clientID = st.selectbox("ClientID", st.session_state.client_ids, key="clientID4")
    st.text("Note:- If you want to fetch full orderbook then, don't pass apporderID")

    if st.button("Get History"):
        headers = {
            "Authorization": st.session_state.token
        }

        if st.session_state.user_type == "Pro Dealer":
            clientID = "*****"
            res = requests.get(
                f"{BASE_URL}/orders?appOrderID={history_id}&clientID={clientID}",
                headers=headers
            )
        elif st.session_state.user_type == "Investor":
            res = requests.get(
                f"{BASE_URL}/orders?appOrderID={history_id}",
                headers=headers
            )
        else:
            res = requests.get(
                f"{BASE_URL}/orders?appOrderID={history_id}&clientID={clientID}",
                headers=headers
            )
        if res.status_code == 200:
            st.success("Order history fetched successfully!")
        else:
            st.error("Order history fetching failed!")
           

        st.json(res.json())

# ---------------- TRADEBOOK ----------------
with tabs[5]:
    st.header("Tradebook")

    if st.button("Tradebook"):
        headers = {
            "Authorization": st.session_state.token
        }
        if st.session_state.user_type =="Investor":
            res = requests.get(
                f"{BASE_URL}/trades",
                headers=headers
            )
        elif st.session_state.user_type == "Pro Dealer":
            res = requests.get(
                f"{BASE_URL}/dealertradebook?clientID=*****",
                headers=headers
            )
        elif st.session_state.user_type == "Regular Dealer":
            clientID = st.st.selectbox("ClientID",st.session_state.client_ids, key="clientID5")
            res = requests.get(
                f"{BASE_URL}/dealertradebook?clientID={clientID}",
                headers=headers
            )
        if res.status_code == 200:
            st.success("Tradebook fetched successfully!")
        else:
            st.error("Tradebook fetching failed!")

        st.json(res.json())

# ---------------- POSITION ----------------
with tabs[6]:
    st.header("Position")

    if st.button("Position"):
        headers = {
            "Authorization": st.session_state.token
        }

        if st.session_state.user_type == "Investor":
            res = requests.get(
                f"{BASE_URL}/portfolio/positions?dayOrNet=NetWise",
                headers=headers
            )
        elif st.session_state.user_type == "Pro Dealer":
            res = requests.get(
                f"{BASE_URL}/dealerpositions?clientID=*****",
                headers=headers
            )
        elif st.session_state.user_type == "Regular Dealer":
            clientID = st.selectbox("ClientID", st.session_state.client_ids, key="clientID6")
            res = requests.get(
                f"{BASE_URL}/dealerpositions?clientID={clientID}",
                headers=headers
            )
        if res.status_code == 200:
            st.success("Position fetched successfully!")
        else:
            st.error("Position fetching failed!")

        st.json(res.json())

def get_public_ip():
    try:
        response = requests.get("https://api.ipify.org?format=json", timeout=5)
        return response.json().get("ip")
    except Exception as e:
        return f"Error: {e}"


ip = get_public_ip()
st.write("Current IP Address:")
st.code(ip)
