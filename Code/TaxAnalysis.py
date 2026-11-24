# File created on November 23, 2026
# File to estimate the tax impact and create a tax analysis in excel

# Import libraries
import pandas as pd
import streamlit as st
import numpy as np

def tax_analysis(dict_dataframes):
    """
    Function to estimate the tax impact and create a tax analysis in excel
    *dict_dataframes: Dictionary with all dataframes
    """
    # Add column Cliente to df_transactions
    df_transactions = dict_dataframes["df_transactions"]
    df_transactions["Cliente"] = df_transactions["Account Code"].replace(dict_dataframes["df_clients"].set_index("Account Code")["Client"])
    # Add columns Domicilio
    df_transactions = df_transactions.merge(dict_dataframes["df_domicile"][["Cliente", "Domicilio"]], 
                                            left_on="Cliente", right_on="Cliente", how="left")

    # Fill NA clients values
    df_transactions["Cliente"] = df_transactions["Cliente"].fillna("NA")

    # --- FX CONVERSION ---
    # Lists with countries
    europe = ["Canadá", "España", "Escocia", "Luxemburgo", "Suiza"]
    argentina = ["Argentina"]
    uruguay = ["Uruguay"]
    usa = ["USA"]

    all_countries = europe + argentina + uruguay + usa

    # Query by countries
    df_transactions = df_transactions[df_transactions["Domicilio"].isin(all_countries)].copy()

    # Mask Argentina data and add FX conversion
    mask_argentina = df_transactions["Domicilio"] == "Argentina"
    df_transactions.loc[mask_argentina, "Fx"] = (df_transactions.loc[mask_argentina, "Date"]
                                                 .map(dict_dataframes["df_fx"]["USDARS"])
                                                 )
    # Mask Uruguay data and add FX conversion
    mask_uruguay = df_transactions["Domicilio"] == "Uruguay"
    df_transactions.loc[mask_uruguay, "Fx"] = (df_transactions.loc[mask_uruguay, "Date"]
                                               .map(dict_dataframes["df_fx"]["USDUYU"])
                                               )

              
    
def create_excel():
    """
    Function to create an excel file with the tax analysis
    """