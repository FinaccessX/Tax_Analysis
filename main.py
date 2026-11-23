# This is the main python file
# The one that we will run in Streamlit Cloud
# You can change its name in the new repo

# Import FISCO Sources, this is necessary when code is deployed in Stremalit Cloud, otherwise you could delete the file
# from Code import bootstrap
# from FISCO_Sources import auth as kit_auth
# from FISCO_Sources import images as kit_images

# %%
# Import libraries for your code
import streamlit as st
from pathlib import Path
import pandas as pd
import msoffcrypto
import io

# YOUR CODE GOES DOWN HERE
def load_data():
    """
    Function to load data from an Excel file
    """
    # Create columns
    col1, col2 = st.columns(2)

    with col1:
        # Subhead
        st.subheader("Load Data File")
        # File uploader widget
        upload_data = st.file_uploader("Load Data File", type=["xlsx", "csv"], key="file_data", label_visibility="collapsed")
        
        if upload_data is not None:
            # Decrypt Excel file in memory
            office_file = msoffcrypto.OfficeFile(upload_data)

            if office_file.is_encrypted():
                password = st.text_input("Enter password to decrypt the file", type="password", key="file_password")

                if password:
                    office_file.load_key(password=password)

                    try:
                        decrypted_file = io.BytesIO()
                        office_file.decrypt(decrypted_file)
                        decrypted_file.seek(0)

                        office_file = decrypted_file  # Use the decrypted file for reading

                    except msoffcrypto.exceptions.InvalidKeyError:
                        st.error("Invalid password. Please try again.")
                        return

                    office_file = decrypted_file  # Use the decrypted file for reading

                else:
                    st.warning("Please enter the password to decrypt the file.")
                    return  # Exit the function if password is not provided
            
            # Read the uploaded file into a DataFrame
            df_fx = pd.read_excel(office_file, sheet_name="FX", engine="openpyxl", 
                                skiprows=1, index_col=0)
            df_funds = pd.read_excel(office_file, sheet_name="FUND PRICES", engine="openpyxl",
                                    skiprows=1, index_col=0)
            df_universe = pd.read_excel(office_file, sheet_name="FUND UNIVERSE", engine="openpyxl")
            df_clients = pd.read_excel(office_file, sheet_name="CLIENTS", engine="openpyxl")
            df_domicile = pd.read_excel(office_file, sheet_name="DOMICILE", engine="openpyxl")

    with col2:
        st.subheader("Load Transactions File")
        upload_transactions = st.file_uploader("Load Transactions File", type=["xlsx", "csv"], key="file_transactions", label_visibility="collapsed")

        if upload_transactions is not None:
            # Read csv or xlsx file into a DataFrame
            if upload_transactions.name.endswith('.csv'):
                df_transactions = pd.read_csv(upload_transactions)
            elif upload_transactions.name.endswith('.xlsx'):
                df_transactions = pd.read_excel(upload_transactions, engine="openpyxl")
            else:
                st.warning("Unsupported file format. Please upload a CSV or XLSX file.")
                return

            # Rename some columns
            rename_cols = {"Trade Date": "Date",
                           "Transaction Type": "Transaction"
                           }
            df_transactions.rename(columns=rename_cols, inplace=True)

            # Check if necessary columns are present in the transactions DataFrame
            necessary_cols = ["Account Code",
                            "ISINSymbol",
                            "Transaction",
                            "Date",
                            "Quantity",
                            "Net Amount Local",
                            "Local Currency Code",
                            "Security Name"
                            ]
            missing_cols = [col for col in necessary_cols if col not in df_transactions.columns]

            # Print missing columns
            if missing_cols:
                st.error(f"The following necessary columns are missing in the transactions file: {', '.join(missing_cols)}")
                return

    # Dictionary with dataframes
    dict_dataframes = {
        "df_fx": df_fx,
        "df_funds": df_funds,
        "df_universe": df_universe,
        "df_clients": df_clients,
        "df_domicile": df_domicile,
        "df_transactions": df_transactions
    }

    return dict_dataframes

def cleaning_data(dict_dataframes):
    """
    Function to clean data
    *dict_dataframes: Dictionary with all dataframes
    """
    # Clients data
    df_clients = dict_dataframes["df_clients"]
    df_clients = df_clients.drop_duplicates().reset_index(drop=True)

    # Merge Fx with Fund
    return


def main_code_function():
    """
    THIS IS THE MAIN FUNCTION TO RUN YOUR CODE
    """
    load_data()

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
    title_page = "Tax Analysis"
    # kit_images.imagen_f(title_page)

    main_code_function()
    # Function to gives access through password in Streamlit Cloud 
    # kit_auth.gestionar_sesion_segura(
    #     contenido_principal_func = main_code_function,  # Esta debe ser tu función principal del proyecto
    #     password_secreta = st.secrets["PSW_STREAMLIT"],
    #     idioma = "EN",
    #     timeout_segundos = 3600 #1 hora
    # )
        
if __name__ == "__main__":
    main()
