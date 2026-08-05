import streamlit as st
import requests
import pandas as pd

API_URL = "http://127.0.0.1:8000"

st.set_page_config(
    page_title="Interview Tracker",
    page_icon="📋",
    layout="wide"
)

st.title("📋 AI Interview Tracker")

menu = st.sidebar.selectbox(
    "Choose",
    [
        "Dashboard",
        "Add Application",
        "View Applications",
        "Update Status",
        "Delete Application"
    ]
)

# ---------------------------------------------------
# Dashboard
# ---------------------------------------------------

if menu == "Dashboard":

    st.header("Dashboard")

    response = requests.get(f"{API_URL}/stats")

    if response.status_code == 200:
        stats = response.json()

        col1, col2, col3 = st.columns(3)

        col1.metric("Total", stats.get("total", 0))
        col2.metric("Offers", stats.get("offer", 0))
        col3.metric("Rejected", stats.get("rejected", 0))

        st.write("### Complete Statistics")
        st.json(stats)

    else:
        st.error("Cannot connect to FastAPI")

# ---------------------------------------------------
# Add Application
# ---------------------------------------------------

elif menu == "Add Application":

    st.header("Add New Application")

    company = st.text_input("Company")

    role = st.text_input("Role")

    notes = st.text_area("Notes")

    if st.button("Submit"):

        payload = {
            "company": company,
            "role": role,
            "notes": notes
        }

        response = requests.post(
            f"{API_URL}/applications",
            json=payload
        )

        if response.status_code == 200:
            st.success("Application Added")
            st.json(response.json())

        else:
            st.error("Failed")

# ---------------------------------------------------
# View Applications
# ---------------------------------------------------

elif menu == "View Applications":

    st.header("Applications")

    status = st.selectbox(
        "Filter Status",
        [
            "All",
            "applied",
            "screening",
            "interview_scheduled",
            "interviewed",
            "offer",
            "rejected",
            "withdrawn"
        ]
    )

    if status == "All":

        response = requests.get(
            f"{API_URL}/applications"
        )

    else:

        response = requests.get(
            f"{API_URL}/applications",
            params={"status": status}
        )

    if response.status_code == 200:

        data = response.json()

        if len(data) == 0:
            st.info("No Applications Found")

        else:
            df = pd.DataFrame(data)
            st.dataframe(df, use_container_width=True)

    else:
        st.error("Cannot fetch applications")

# ---------------------------------------------------
# Update Status
# ---------------------------------------------------

elif menu == "Update Status":

    st.header("Update Status")

    app_id = st.number_input(
        "Application ID",
        min_value=1,
        step=1
    )

    new_status = st.selectbox(
        "Status",
        [
            "applied",
            "screening",
            "interview_scheduled",
            "interviewed",
            "offer",
            "rejected",
            "withdrawn"
        ]
    )

    if st.button("Update"):

        payload = {
            "status": new_status
        }

        response = requests.put(
            f"{API_URL}/applications/{app_id}",
            json=payload
        )

        if response.status_code == 200:

            result = response.json()

            if "error" in result:
                st.error(result["error"])
            else:
                st.success("Status Updated")
                st.json(result)

        else:
            st.error("Update Failed")

# ---------------------------------------------------
# Delete Application
# ---------------------------------------------------

elif menu == "Delete Application":

    st.header("Delete Application")

    app_id = st.number_input(
        "Application ID",
        min_value=1,
        step=1,
        key="delete"
    )

    if st.button("Delete"):

        response = requests.delete(
            f"{API_URL}/applications/{app_id}"
        )

        if response.status_code == 200:

            result = response.json()

            if "error" in result:
                st.error(result["error"])
            else:
                st.success("Deleted Successfully")
                st.json(result)

        else:
            st.error("Delete Failed")
