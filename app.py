import streamlit as st
import json

# ------------------------
# Session State Init
# ------------------------
if "participants" not in st.session_state:
    st.session_state.participants = []

if "changes" not in st.session_state:
    st.session_state.changes = 0

# ------------------------
# CSS Styling
# ------------------------
st.markdown("""
<style>

/* Inputs */
input, textarea, select {
    padding: 10px !important;
    border-radius: 10px !important;
    border: 1px solid #ccc !important;
    box-shadow: 1px 1px 5px rgba(0,0,0,0.1);
}

/* Radio Buttons as Toggle */
div[role="radiogroup"] > label {
    background-color: #eef2ff;
    padding: 8px 14px;
    border-radius: 8px;
    margin-right: 6px;
    cursor: pointer;
}
div[role="radiogroup"] > label:hover {
    background-color: #c7d2fe;
}

/* Buttons */
.stButton > button {
    border-radius: 10px;
    padding: 8px 15px;
    background: linear-gradient(to right, #4CAF50, #2E8B57);
    color: white;
    border: none;
}
.stButton > button:hover {
    background: linear-gradient(to right, #45a049, #256d46);
}

/* Card */
.card {
    padding: 15px;
    border-radius: 12px;
    background-color: #ffffff;
    box-shadow: 2px 2px 10px rgba(0,0,0,0.1);
    margin-bottom: 12px;
}

/* Section Box */
.section {
    padding: 15px;
    border-radius: 10px;
    background-color: #f9fafb;
    border: 1px solid #eee;
}

</style>
""", unsafe_allow_html=True)

# ------------------------
# Change Tracker
# ------------------------
def record_change():
    st.session_state.changes += 1
    if st.session_state.changes % 3 == 0:
        st.warning("Reminder: You have made 3 changes. Please export your data!")

# ------------------------
# Navigation
# ------------------------
page = st.sidebar.radio("Navigation", [
    "Home",
    "Add Participant",
    "View Participants",
    "Print Badge"
])

# ------------------------
# HOME PAGE
# ------------------------
if page == "Home":
    st.title("Event Registration System")

    st.subheader("Import / Export Database")

    # Import
    uploaded_file = st.file_uploader("Import JSON File", type=["json"])
    if uploaded_file:
        try:
            data = json.load(uploaded_file)
            if isinstance(data, list):
                st.session_state.participants = data
                st.success("Data imported into memory!")
            else:
                st.error("Invalid JSON format")
        except:
            st.error("Error reading file")

    # Export
    st.download_button(
        label="Export Database",
        data=json.dumps(st.session_state.participants, indent=4),
        file_name="participants.json",
        mime="application/json"
    )

# ------------------------
# ADD PARTICIPANT
# ------------------------
elif page == "Add Participant":
    st.title("Add Participant")

    name = st.text_input("Name")
    email = st.text_input("Email")

    event = st.radio("Event", ["Workshop", "Seminar", "Hackathon"])

    if st.button("Submit"):
        if name and email:
            st.session_state.participants.append({
                "name": name,
                "email": email,
                "event": event
            })
            record_change()
            st.success("Participant added!")
        else:
            st.error("Please fill all fields")

# ------------------------
# VIEW PARTICIPANTS
# ------------------------
elif page == "View Participants":
    st.title("Participants")

    participants = st.session_state.participants

    if not participants:
        st.info("No participants yet.")
    else:
        for i, p in enumerate(participants):

            # Card UI
            st.markdown(f"""
            <div class="card">
                <b>{p['name']}</b><br>
                {p['email']}<br>
                {p['event']}
            </div>
            """, unsafe_allow_html=True)

            col1, col2, col3 = st.columns(3)

            # Edit Button
            with col1:
                if st.button("Edit", key=f"edit{i}"):
                    st.session_state.edit_index = i

            # Delete Button
            with col2:
                if st.button("Delete", key=f"delete{i}"):
                    st.session_state.participants.pop(i)
                    record_change()
                    st.rerun()

            # Badge Button
            with col3:
                if st.button("Badge", key=f"badge{i}"):
                    st.session_state.badge_data = p
                    st.success("Go to 'Print Badge' page")

    # ------------------------
    # Edit Section
    # ------------------------
    if "edit_index" in st.session_state:
        idx = st.session_state.edit_index
        p = participants[idx]

        st.subheader("Edit Participant")

        new_name = st.text_input("Name", p["name"])
        new_email = st.text_input("Email", p["email"])
        new_event = st.radio("Event", ["Workshop", "Seminar", "Hackathon"])

        if st.button("Update"):
            participants[idx] = {
                "name": new_name,
                "email": new_email,
                "event": new_event
            }
            record_change()
            del st.session_state.edit_index
            st.success("Participant updated!")
            st.rerun()

# ------------------------
# PRINT BADGE
# ------------------------
elif page == "Print Badge":
    st.title("Print Badge")

    st.markdown('<div class="section">', unsafe_allow_html=True)

    participants = st.session_state.participants

    if participants:
        names = [p["name"] for p in participants]

        selected_name = st.selectbox("Select Participant", names)
        message = st.text_input("Custom Message")

        if st.button("Generate Badge"):
            person = next(p for p in participants if p["name"] == selected_name)

            st.markdown(f"""
            <div class="card">
                <h3>EVENT BADGE</h3>
                <p><b>Name:</b> {person['name']}</p>
                <p><b>Email:</b> {person['email']}</p>
                <p><b>Event:</b> {person['event']}</p>
                <p>{message}</p>
            </div>
            """, unsafe_allow_html=True)
    else:
        st.info("No participants available.")

    st.markdown('</div>', unsafe_allow_html=True)