# This is the main python file
# The one that we will run in Streamlit Cloud
# You can change its name in the new repo

# Import FISCO Sources, this is necessary when code is deployed in Stremalit Cloud, otherwise you could delete the file
from Code import bootstrap
from FISCO_Sources import auth as kit_auth
from FISCO_Sources import images as kit_images
from Code import Kit_Functions as kit_functions
from Code import TaxAnalysis as TAX_FUNCTIONS
# %%
# Import libraries for your code
import streamlit as st
from pathlib import Path
import pandas as pd

# YOUR CODE GOES DOWN HERE
def reset_excel():
    """
    Clear the previously generated Excel report.
    """
    st.session_state["excel_file"] = None

def load_data():
    """
    Function to load data from an Excel file
    """
    # Initialize empty DataFrames
    df_fx = pd.DataFrame()
    df_funds = pd.DataFrame()
    df_universe = pd.DataFrame()
    df_clients = pd.DataFrame()
    df_domicile = pd.DataFrame()
    df_transactions = pd.DataFrame()
    df_prices = pd.DataFrame()

    # Create columns
    col1, col2 = st.columns(2)

    # --- First column to load data file ---
    with col1:
        # Subhead
        st.subheader("Load Data File")
        # File uploader widget
        upload_data = st.file_uploader("Load Data File", type="xlsx", key="file_data", 
                                       label_visibility="collapsed", on_change=reset_excel)
        excel_file = kit_functions.decrypt_file(upload_data)
                    
        if excel_file is not None:
            
            # Read the uploaded file into a DataFrame
            df_fx = pd.read_excel(excel_file, sheet_name="FX", engine="openpyxl", 
                                skiprows=2, index_col=0)
            
            df_funds = pd.read_excel(excel_file, sheet_name="FUND PRICES", engine="openpyxl",
                                    skiprows=2, index_col=0)
            df_funds.ffill(inplace=True)

            df_universe = pd.read_excel(excel_file, sheet_name="FUND UNIVERSE", engine="openpyxl")
            
            df_clients = pd.read_excel(excel_file, sheet_name="CLIENTS", engine="openpyxl")
            df_clients = df_clients.drop_duplicates().reset_index(drop=True)
            
            df_domicile = pd.read_excel(excel_file, sheet_name="DOMICILE", engine="openpyxl")

    # --- Second column to load transactions file ---
    with col2:
        st.subheader("Load Transactions File")
        upload_transactions = st.file_uploader("Load Transactions File", type=["xlsx", "csv"], key="file_transactions", 
                                               label_visibility="collapsed", on_change=reset_excel)

        # Decrypt if the uploaded file is not a CSV
        transactions_file = None
        if upload_transactions is not None:
            if upload_transactions.name.endswith('.csv'):
                transactions_file = upload_transactions
            else:
                transactions_file = kit_functions.decrypt_file(upload_transactions)
        
        if transactions_file is not None:
            
            # Read csv or xlsx file into a DataFrame
            if upload_transactions.name.endswith('.csv'):
                df_transactions = pd.read_csv(transactions_file)
            elif upload_transactions.name.endswith('.xlsx'):
                df_transactions = pd.read_excel(transactions_file, engine="openpyxl")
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
                st.stop()

            # Check if both files have been loaded
            if (excel_file is not None) and (transactions_file is not None):
                # Merge Fx with Fund Prices
                df_prices = df_funds.merge(df_fx, how='left', left_index=True, right_index=True)
                df_prices.ffill(inplace=True)
            
                # Query by ISIN
                isins = df_universe["ISIN"].unique()
                df_transactions = df_transactions[df_transactions["ISINSymbol"].isin(isins)]
    # --- ----
    # Dictionary with dataframes
    dict_dataframes = {
        "df_fx": df_fx,
        "df_funds": df_funds,
        "df_universe": df_universe,
        "df_clients": df_clients,
        "df_domicile": df_domicile,
        "df_transactions": df_transactions,
        "df_prices": df_prices
    }
    
    return dict_dataframes
    
def run_tax_analysis():
    """
    Function to load data and run the tax analysis
    """

    # Get data
    dict_dataframes = load_data()
    loaded_files = all(not df.empty for df in dict_dataframes.values())

    if loaded_files:
        
        # Calculate tax analysis
        if st.button("Run Tax Analysis"):
            # Reset excel_file in session state each time the analysis is run
            reset_excel()
            
            with st.spinner("Running Tax Analysis..."):
                df_results = TAX_FUNCTIONS.tax_analysis(dict_dataframes)

                # Generate excel file
                st.session_state["excel_file"] = TAX_FUNCTIONS.write_excel(df_results)

                st.success("Tax Analysis completed successfully!")
        
    # Download button for excel file
    if st.session_state["excel_file"] is not None:
         # Check if all files have been uploaded
        if all((st.session_state["file_data"] is not None, st.session_state["file_transactions"] is not None)):
            st.download_button(label="Download Excel",
                               data=st.session_state["excel_file"],
                               file_name="Tax Analysis.xlsx",
                               mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                               on_click="ignore")
    
def main_code_function():
    """
    Main function for app
    """
    # Advisors image
    kit_images.imagen_home("Advisors")
    st.title(":red[Tax Analysis]", text_alignment="center")
            
    # Menu in sidebar
    menu_options = ["Home", "Tax Analysis"]
    with st.sidebar:
        st.title("Menu")
        selected_option = st.radio("Select an option", menu_options, on_change=reset_excel)

    # Show selected option
    if selected_option == "Home":
        st.header(":yellow-background[Instructions]", text_alignment="center")

        # Write instructions for the user
        st.subheader("DATA FILE")
        st.write("- Update DATA excel file with latest data from Bloomberg (Fx and Fund Prices sheets)")
        st.write("- In FUND UNIVERSE sheet add new funds information if necessary")
        st.write("- In CLIENTS sheet add new clients information if necessary. **Client name must match the one in Domicile sheet**")
        st.write("- In DOMICILE sheet add new domicile information if necessary. **Client name must match the one in Clients sheet.** "
                 "Domicilio should be one of the following: :blue-badge[Argentina, Canadá, España, Escocia, Luxemburgo, Suiza, Reino Unido, Uruguay, USA, México]"
                 )
        
        st.divider()

        st.subheader("TAX ANALYSIS TOOL")
        st.write("1. Go to the :blue-badge[Tax Analysis] section in the menu.")
        st.write("2. Load the data file and transactions file.")
        st.write("3. Click the :blue-badge[Run Tax Analysis] button to perform the analysis.")
        st.write("4. Once the analysis is complete, download the results as an Excel file.")
        
    else:
        # Initialize session state variables
        if "excel_file" not in st.session_state:
            st.session_state["excel_file"] = None

        # Run tax analysis
        run_tax_analysis()
    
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
    kit_images.imagen_f(title_page)

    # Function to gives access through password in Streamlit Cloud 
    kit_auth.gestionar_sesion_segura(
        contenido_principal_func = main_code_function,  # Esta debe ser tu función principal del proyecto
        password_secreta = st.secrets["PSW_STREAMLIT"],
        idioma = "EN",
        timeout_segundos = 600 # 10 minutos
    )
        
if __name__ == "__main__":
    main()
