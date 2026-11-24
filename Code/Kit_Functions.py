# File created on November 23, 2026
# Kit functions to help with the code

# Import libraries
import streamlit as st
import msoffcrypto
import io

def decrypt_file(file):
    """
    Function to check if a file is encrypted and decrypt it if necessary. 
    Returns the decrypted file or None if the file is not provided.
    """
    # Initialize decrypted_file variable with None
    decrypted_file = None

    if file is not None:
        # Decrypt Excel file in memory
        office_file = msoffcrypto.OfficeFile(file)

        # Check if the file is encrypted and ask for password
        if office_file.is_encrypted():
            password = st.text_input("Enter password to decrypt the file", type="password", key="file_password")

            if password:
                office_file.load_key(password=password)

                try:
                    decrypted_file = io.BytesIO()
                    office_file.decrypt(decrypted_file)
                    decrypted_file.seek(0)

                except msoffcrypto.exceptions.InvalidKeyError:
                    st.error("Invalid password. Please try again.")
                    exit()  # Exit the function if password is incorrect

            else:
                st.warning("Please enter the password to decrypt the file.")
                return  # Exit the function if password is not provided
        else:
            # If the file is not encrypted, read it directly
            decrypted_file = file            
        
    return decrypted_file