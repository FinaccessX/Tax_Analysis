# This is the main python file
# The one that we will run, either in Streamlit Cloud or locally in the therminal
# You can change its name in the new repo

# Import FISCO Sources, this is necessary when code is deployed in Stremalit Cloud, otherwise you could delete the file
from Code import bootstrap
from FISCO_Sources import auth as kit_auth
from FISCO_Sources import images as kit_images

# %%
# Import libraries for your code
import streamlit as st
from pathlib import Path

# YOUR CODE GOES DOWN HERE

def main_code_function():
    """
    THIS IS THE MAIN FUNCTION TO RUN YOUR CODE
    """
    print ("Hello World!")

# %%
def main():
    """
    Main function
    Hacemos llamado a librería FISCO SOURCES para implementar acceso con PSW al código
    """
    # Get base_path
    global base_path
    base_path = Path(__file__).resolve().parent

    # Title to set in window tab
    title_page = "TITLE FOR WINDOW TAB"
    kit_images.imagen_f(title_page)

    # Function to gives access through password in Streamlit Cloud 
    kit_auth.gestionar_sesion_segura(
        contenido_principal_func = main_code_function,  # Esta debe ser tu función principal del proyecto
        password_secreta = st.secrets["PSW_STREAMLIT"],
        idioma = "EN",
        timeout_segundos = 3600 #1 hora
    )
        
    if __name__ == "__main__":
        main()
