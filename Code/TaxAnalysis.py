# File created on November 23, 2026
# File to estimate the tax impact and create a tax analysis in excel

# Import libraries
import pandas as pd
import streamlit as st
import io
import xlsxwriter

# Define dictionary with countries and currency symbols
dict_regions = {"Argentina": {"countries": ["Argentina"],
                              "currency": "ARS"
                              },
                "Europe": {"countries": ["Canadá", "España", "Escocia", "Luxemburgo", "Suiza"],
                           "currency": "EUR"
                           },
                "UK": {"countries": ["Reino Unido"],
                       "currency": "GBP"
                       },
                "Uruguay": {"countries": ["Uruguay"],
                            "currency": "UYU"
                            },
                "USA": {"countries": ["USA"],
                        "currency": "USD"
                        }
                }

def tax_analysis(dict_dataframes:dict) -> pd.DataFrame:
    """
    Function to estimate the tax impact and create a tax analysis in excel
    *dict_dataframes: Dictionary with all dataframes
    """
    # Get Prices DataFrame
    df_prices = dict_dataframes["df_fx"]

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
    europe = dict_regions["Europe"]["countries"]
    argentina = dict_regions["Argentina"]["countries"]
    uruguay = dict_regions["Uruguay"]["countries"]
    usa = dict_regions["USA"]["countries"]
    reino_unido = dict_regions["UK"]["countries"]

    all_countries = europe + argentina + uruguay + usa + reino_unido

    # Query by countries
    df_transactions = df_transactions[df_transactions["Domicilio"].isin(all_countries)].copy()

    # Mask Argentina data and add FX conversion
    mask_argentina = df_transactions["Domicilio"].isin(argentina)
    df_transactions.loc[mask_argentina, "Fx"] = (df_transactions.loc[mask_argentina, "Date"]
                                                 .map(df_prices["USDARS"])
                                                 )
    # Mask Uruguay data and add FX conversion
    mask_uruguay = df_transactions["Domicilio"].isin(uruguay)
    df_transactions.loc[mask_uruguay, "Fx"] = (df_transactions.loc[mask_uruguay, "Date"]
                                               .map(df_prices["USDUYU"])
                                               )

    # Mask Europe data and add FX conversion
    mask_europe_eur = df_transactions["Domicilio"].isin(europe) & (df_transactions["Local Currency Code"] == "EUR")
    mask_europe_usd = df_transactions["Domicilio"].isin(europe) & (df_transactions["Local Currency Code"] != "EUR")

    # FX based on currency transaction
    df_transactions.loc[mask_europe_eur, "TotalCost"] = df_transactions.loc[mask_europe_eur, "Net Amount Local"]
    df_transactions.loc[mask_europe_usd, "Fx"] = (df_transactions.loc[mask_europe_usd, "Date"]
                                                    .map(df_prices["EURUSD"])
                                                    )

    # Mask UK data and add FX conversion
    mask_uk_gbp = df_transactions["Domicilio"].isin(reino_unido) & (df_transactions["Local Currency Code"] == "GBP")
    mask_uk_usd = df_transactions["Domicilio"].isin(reino_unido) & (df_transactions["Local Currency Code"] != "GBP")

    # FX based on currency transaction
    df_transactions.loc[mask_uk_gbp, "TotalCost"] = df_transactions.loc[mask_uk_gbp, "Net Amount Local"]
    df_transactions.loc[mask_uk_usd, "Fx"] = (df_transactions.loc[mask_uk_usd, "Date"]
                                                .map(df_prices["GBPUSD"])
                                                )
    # Mask USA data and add Total Cost
    mask_usa = df_transactions["Domicilio"].isin(usa)
    df_transactions.loc[mask_usa, "TotalCost"] = df_transactions.loc[mask_usa, "Net Amount Local"]

    # Calculate Total Cost on Local Currency
    df_transactions.loc[(mask_argentina | mask_uruguay), 
                        "TotalCost"] = df_transactions.loc[(mask_argentina | mask_uruguay ), "Net Amount Base"] * df_transactions.loc[(mask_argentina | mask_uruguay ), "Fx"]
    df_transactions.loc[mask_europe_usd, "TotalCost"] = df_transactions.loc[mask_europe_usd, "Net Amount Local"] / df_transactions.loc[mask_europe_usd, "Fx"]
    df_transactions.loc[mask_uk_usd, "TotalCost"] = df_transactions.loc[mask_uk_usd, "Net Amount Local"] / df_transactions.loc[mask_uk_usd, "Fx"]

    # Calculate Basis Cost
    df_transactions["BasisCost"] = df_transactions["TotalCost"] / df_transactions["Quantity"]

    st.dataframe(df_prices)
    st.dataframe(df_transactions)

    # --- CALCULATE BASIS COST BASED ON FIFO ---
    # Create a list with tuples client-security pairwise
    client_list = list(set(zip(df_transactions["Cliente"], df_transactions["ISINSymbol"], df_transactions["Security Name"])))
    client_list.sort()

    res = []
    transactions = ["Purchase", "Sell", "Transfer In", "Transfer Out"]
    # Iterate clients and securities
    for client, isin_security, security_name in client_list:
        df_client_security = (df_transactions[(df_transactions["Cliente"] == client) 
                                              & (df_transactions["ISINSymbol"] == isin_security) 
                                              & (df_transactions["Transaction"].isin(transactions))]
                                              [["ISINSymbol", "Transaction", "Date", "Quantity", "BasisCost", "Domicilio"]].copy()
                                              )
        
        # If dataframe have values calculate the cost
        if not df_client_security.empty:
            # Sort by date
            df_client_security.sort_values(by="Date", ascending=True, inplace=True)

            # Eliminate TRANSFER IN - OUT duplicated values
            # Initialize a variable to store the previous values
            prev_values = (None, None, None, None)
            # List to store indices of rows to drop
            indices_to_drop = []

            # Iterate through Dataframe using itertuples
            for row in df_client_security.itertuples():
                current_values = (row.Index, row.Date, row.Transaction, row.Quantity)

                # Check if the Transfer Out is duplicated with previous Transfer In
                if ((current_values[2] == "Transfer Out" and prev_values[2] == "Transfer In") 
                    and (current_values[1] == prev_values[1]) and (current_values[3] == prev_values[3])):
                    # If they are the same add the index of the current and prev row to drop
                    indices_to_drop.append(row.Index)
                    indices_to_drop.append(prev_values[0])
                prev_values = current_values

            # Drop duplicated rows from the DataFrame
            df_client_security.drop(index=indices_to_drop, inplace=True)
            df_client_security.reset_index(drop=True, inplace=True)

            # List for inventory able to sell
            inventory = []

            # Iterate every row
            for row in df_client_security.itertuples(index=False):
                # If it is a Purchase add it to inventory
                if row.Transaction in ["Purchase", "Transfer In"]:
                    inventory.append({"Date": row.Date,
                                    "Quantity": round(row.Quantity,6), 
                                    "Basis Cost": row.BasisCost
                                    })
                    
                # If it's a Sell reduce the inventory
                elif row.Transaction in ["Sell", "Transfer Out"]:
                    quantity_to_sell = round(row.Quantity, 6)
                    
                    # Reduce the first purchase until the Sell if filled
                    while quantity_to_sell > 0 and inventory:
                        item = inventory[0]
                        if item["Quantity"] <= quantity_to_sell:
                            quantity_to_sell -= item["Quantity"]
                            quantity_to_sell = round(quantity_to_sell, 6)
                            inventory.pop(0)
                            
                        else:
                            item["Quantity"] -= quantity_to_sell
                            item["Quantity"] = round(item["Quantity"], 6)
                            quantity_to_sell = 0

            # If remains something in the inventory add it to the results
            if len(inventory) > 0:
                df_inventory = pd.DataFrame(inventory)
                
                # Sum the quantity and cost
                quantity = df_inventory["Quantity"].sum()
                total_cost = (df_inventory["Quantity"] * df_inventory["Basis Cost"]).sum()
                cost_basis = total_cost/quantity

                # Append the results Dataframe
                res.append(pd.DataFrame({"Client": client,
                                         "Domicile": df_client_security["Domicilio"].iloc[0],
                                         "Isin": df_client_security["ISINSymbol"].iloc[0],
                                         "Security": security_name,
                                         "Quantity": quantity,
                                         "Basis Cost": cost_basis,
                                         "Total Cost": total_cost                                         
                                        }, index=[0])
                          )

    # Concat all the results
    df_res = pd.concat(res).reset_index(drop=True)

    # --- ADD FUND PRICES ---

    # Get latest prices
    df_prices = dict_dataframes["df_prices"]
    latest_prices = df_prices.iloc[-1]

    # Map fund prices to all ISINs
    df_res["Fund Price"] = df_res["Isin"].map(latest_prices)

    # Apply currency conversions
    fx_factors = {
        "Argentina": latest_prices["USDARS"],
        "Europe": 1 / latest_prices["EURUSD"],
        "UK": 1 / latest_prices["GBPUSD"],
        "Uruguay": latest_prices["USDUYU"],
        "USA": 1
    }

    # Iter each region and apply the FX factor to the Fund Price
    for region, factor in fx_factors.items():
        # Mask region
        mask = df_res["Domicile"].isin(dict_regions[region]["countries"])
        # Check the regions exist
        if mask.any():
            df_res.loc[mask, "Fund Price"] *= factor

    # --- CALCULATE P&L ---
    # Market Value and Unrealized P&L
    df_res["Mkt Value"] = df_res["Fund Price"] * df_res["Quantity"]
    df_res["Unrealized PL"] = df_res["Mkt Value"] - df_res["Total Cost"]

    return df_res

# %%
def format_excel(wb, ws, df:pd.DataFrame, crncy:str):
    """
    Function to format the excel file
    *wb: Worksheet to format
    *ws: Worksheet to format
    *df: DataFrame to format
    *crncy: Currency to format
    """
    # Get number of rows and columns
    nrows, ncols = df.shape

    # Currency symbols
    currency = {
    "ARS": "ARS",
    "EUR": "€",
    "GBP": "£",
    "USD": "$",
    "UYU": "UYU"
    }[crncy]

    # Define formats
    header_format = wb.add_format({
        "bold": True
    })

    quantity_format = wb.add_format({
        "num_format": "#,##0.0000"
    })

    money_format = wb.add_format({
        "num_format": (
            f'"{currency}" #,##0;[Red]("{currency}" #,##0)'
        )
    })

    # Bold headers
    for col, name in enumerate(df.columns):
        ws.write(0, col, name, header_format)

    # Autowidth columns B:E
    for col in range(1, min(5, ncols)):
        max_length = max(
            len(str(df.columns[col])),
            df.iloc[:, col].dropna().astype(str).str.len().max()
            if df.iloc[:, col].notna().any() else 0
        )
        ws.set_column(col, col, min(max_length + 2, 50))

    # Quantity format (column F)
    if ncols > 5:
        ws.set_column(5, 5, 20, quantity_format)

    # Money format (column G onwards)
    if ncols > 6:
        ws.set_column(6, ncols - 1, 20, money_format)

# %%
def write_excel(df: pd.DataFrame) -> io.BytesIO:
    """
    Function to create an excel file with the tax analysis
    *df: DataFrame with the results
    """
    if df.empty:
        st.error("No data available to generate the Excel file.")
        st.stop()

    output = io.BytesIO()

    with pd.ExcelWriter(output, engine="xlsxwriter") as writer:
        # Create excel workbook
        workbook = writer.book

        # Create worksheets in alphabetical order
        for region, info_region in sorted(dict_regions.items()):

            # Query the DataFrame for the current region
            df_region = df.loc[
                df["Domicile"].isin(info_region["countries"])
            ].reset_index(drop=True)

            if df_region.empty:
                continue

            # Write excel
            df_region.to_excel(
                writer,
                sheet_name=region,
                index=False
            )

            # Format excel
            format_excel(
                workbook,
                writer.sheets[region],
                df_region,
                info_region["currency"]
            )

    output.seek(0)
    
    return output