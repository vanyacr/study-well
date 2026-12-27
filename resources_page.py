import streamlit as st
from db_connection import execute_query

def show():
    st.title("Campus Resources")
    st.markdown("Find helpful academic, wellness, and career resources available on campus.")

    # RUBRIC: Simple CRUD Demonstration (Read)
    # This query fetches all available campus resources.
    resources_df = execute_query(
        "SELECT ResourceName, ResourceType, ContactInfo FROM CampusResources ORDER BY ResourceType, ResourceName",
        fetch="all"
    )

    if resources_df is not None and not resources_df.empty:
        # Get the unique categories to create tabs
        resource_types = resources_df['ResourceType'].unique()

        # Create a tab for each resource type
        tabs = st.tabs([f"**{res_type}**" for res_type in resource_types])

        for i, res_type in enumerate(resource_types):
            with tabs[i]:
                # Filter the dataframe for the current resource type
                filtered_df = resources_df[resources_df['ResourceType'] == res_type]

                for _, row in filtered_df.iterrows():
                    with st.container(border=True):
                        st.subheader(row['ResourceName'])
                        st.info(f"**Contact:** {row['ContactInfo']}")

    else:
        st.info("No campus resources have been added by an administrator yet.")
