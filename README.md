# Template Repo for Streamlit Cloud
Repository with template files and structure to create new repos for projects to be deployed in Streamlit Cloud.

## File Structure
|   File    |   Description |
|   ---     |   ---         |
|   -streamlit/secrets.toml |   File to store streamlit secrets to use in the code. **Remember to change the name of the folder**   |
|   Code/bootstrap.py   |   Code to install *Finaccess_Resources* library in Streamlit Cloud. You may change, if only necessary, the `user` variable which is the profile where *Finaccess_Resources* is hosted.    |
|   .gitignore  |   Gitignore file. DO NOT change it if it is not necessary.    |
|   main.py     |   It is the main python file, the one that Streamlit Cloud will run. You may change its name if you want.     |
|   requirements.txt    |   File to know the libraries' versions that the project use.  |

## Steps
1. **Create Repo** --> To create a new repo go to **Template_Repo_Streamlit_Cloud** and in the upper right corner click **Use this template**. Set the **Repository Name** and click **Create Repository**.
2. After creating the new repo, you **MUST change the name of streamlit folder**. Change it from `-streamlit` to `.streamlit`, so gitignore is able to identify the secrets file and do not commit it to github.
3. In the file `.streamlit/secrets.toml` you will write the necessary secrets to run the code, like passwords, tokens, personal data, etc.
4. **Bootstrap file** --> This is the file to install the *Finaccess_Resources* library in streamlit cloud. DO NOT make any changes if it is not necessary.
5. **Code Folder** --> Here you will write and save any helper code you need.
6. **Main.py File** --> This file will be the main code, the one that Streamlit Cloud will run. This already have the code to run *bootstrap* before anything else, and the structure to run the code with user acces. You should put your code in the function named **main_code_function**. You can change the `main.py` file name.

> **You are ready to go!**
