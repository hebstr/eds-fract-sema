import streamlit as st
import hmac
import toml
import os

# Load secrets from the specific directory
def load_secrets(path_toml):
    secrets_path = path_toml
    if os.path.exists(secrets_path):
        with open(secrets_path) as f:
            secrets = toml.load(f)
        return secrets
    else:
        raise FileNotFoundError(f"Secrets file not found at {secrets_path}")

def check_password(path_toml):

    secrets = load_secrets(path_toml)

    def password_entered():
        username = st.session_state["username"]
        if username in secrets["users"]:
            correct_password = secrets["users"][username]
            if hmac.compare_digest(st.session_state["password"], correct_password):
                st.session_state["password_correct"] = True
                del st.session_state["password"]
            else:
                st.session_state["password_correct"] = False
        else:
            st.session_state["password_correct"] = False

    if st.session_state.get("password_correct"):
        return True

    col1, col2 = st.columns([2, 1])

    with col1:

        st.markdown("## Bienvenue sur le site de mise à disposition de données")

    with col2:

        st.image("/data/Demo_streamlit/app_png/include.png", width = 200)

    st.divider()

    _, col, _ = st.columns([1, 3, 1])

    with col :

        st.markdown("### Connexion")

        st.text_input(
            label = "Identifiant",
            key = "username"
        )

        st.text_input(
            label = "Mot de passe",
            type = "password",
            on_change = password_entered,
            key = "password"
    )

    if (
        "password_correct" in st.session_state
        and not st.session_state["password_correct"]
    ):
        st.error("😕 Nom d'utilisateur ou mot de passe incorrect")

    return False
