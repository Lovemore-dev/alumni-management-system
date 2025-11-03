INSTRUCTIONS FOR RUNNING THE SYSTEM ON ANOTHER COMPUTER.

1. Install Prerequisites
   • Install Python 3.x from the official Python website.
   • Install Visual Studio Code (VS Code) or any preferred editor.

2. Transfer the Project Folder
   • Copy the entire project folder (including manage.py, apps, templates, static files, requirements.txt, and the SQLite database file) to the target computer.

3. Set Up and Activate the Virtual Environment
   • Open Command Prompt or the VS Code terminal in the project folder.
   • Activate the virtual environment with:
       env\Scripts\activate

4. Install Dependencies (Internet connection needed to download the required packages once the command is run).
   • Run:
       pip install -r requirements.txt

5. Apply Migrations
   • Run:
       python manage.py migrate

6. Superuser Account (For Admin)
   • A superuser account has already been created in the system. You can log in with the provided credentials:
       Username: lovemore
       Password: 123
   • If needed, you may also create a new superuser by running:
       python manage.py createsuperuser

7. Run the Development Server
   • Start the server with:
       python manage.py runserver
   • Open a browser and go to: http://127.0.0.1:8000/ 
     or hold Ctrl and click on the link that appears in the terminal.

8. Access the Admin Dashboard
   • Visit http://127.0.0.1:8000/admin/ 
   • Log in using the existing superuser credentials (or the new one you created).

------------------------------------------------------------
                               Done
