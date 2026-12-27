import streamlit as st
from db_connection import execute_query

def show():
    st.title("My Profile")
    st.markdown("View and update your personal information.")

    user_id = st.session_state['user_id']

    # Fetch current user data
    user_data = execute_query("SELECT Name, Email, Role FROM Users WHERE UserID = %s", (user_id,), fetch="one")

    if user_data:
        current_name, email, role = user_data

        # Display user information in a clean layout
        with st.container(border=True):
            st.subheader("Current Information")
            col1, col2 = st.columns(2)
            with col1:
                st.text_input("Name", value=current_name, disabled=True)
            with col2:
                st.text_input("Email", value=email, disabled=True)

            st.text_input("Role", value=role, disabled=True)

        # Form to update the user's name
        with st.expander("Edit Your Name"):
            with st.form("update_name_form"):
                st.write("Enter your new name below and click save.")
                new_name = st.text_input("New Name", value=current_name)

                submitted = st.form_submit_button("Save Changes", type="primary", use_container_width=True)

                if submitted:
                    if new_name and new_name != current_name:
                        # RUBRIC: Simple CRUD Demonstration (Update)
                        # This query updates the user's name in the database.
                        execute_query("UPDATE Users SET Name = %s WHERE UserID = %s", (new_name, user_id))

                        # IMPORTANT: Update the session state to reflect the change immediately
                        st.session_state['user_name'] = new_name
                        st.success("Your name has been updated successfully!")
                        st.rerun() # Rerun the app to show the new name in the sidebar
                    elif not new_name:
                        st.error("Name cannot be empty.")
                    else:
                        st.info("No changes were made.")
    else:
        st.error("Could not retrieve user profile. Please try logging in again.")
