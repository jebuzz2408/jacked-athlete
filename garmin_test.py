
import streamlit as st
import requests

st.set_page_config(
    page_title="Garmin Connection Test",
    page_icon="⌚"
)

st.title("JACKED ATHLETE V4")
st.subheader("Garmin Connection Test")

BASE = "https://personal.connectapi.garmin.com"

if st.button("Test Garmin Connection"):
    try:
        api_key = st.secrets["garmin"]["api_key"]

        response = requests.post(
            BASE + "/personalapitoken-service/personal-api/personal-api-key/token",
            headers={"Authorization": f"ApiKey {api_key}"},
            timeout=30
        )

        if response.status_code == 200:
            token = response.text.strip()

            if token.count(".") == 2:
                st.success("Garmin authentication successful!")

                result = requests.get(
                    BASE + "/userprofile-service/userprofile/settings",
                    headers={"Authorization": f"Bearer {token}"},
                    timeout=30
                )

                if result.status_code == 200:
                    st.success("Garmin data access confirmed!")
                else:
                    st.error(f"Data access: HTTP {result.status_code}")
            else:
                st.error("Unexpected token format.")
        else:
            st.error(f"Authentication: HTTP {response.status_code}")

    except Exception:
        st.error("Check your secrets and network connection.")
