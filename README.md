# Advanced Complaint Management System

A complete modern web-based mini project built using Python Flask, HTML, CSS, and SQLite. This project is beginner-friendly, beautifully designed with a glassmorphism modern UI, and ready to be deployed on Render.

---

## 6. Step-by-step setup instructions

1. **Download/Extract** the project folder `AdvancedComplaintManagement`.
2. Open a terminal or command prompt inside the `AdvancedComplaintManagement` folder.
3. (Optional but recommended) Create a virtual environment:
   `python -m venv venv`
   Activate it:
   - Windows: `venv\Scripts\activate`
   - Mac/Linux: `source venv/bin/activate`
4. Install the required libraries (see step 7).
5. Run the application: `python app.py`
6. Open your web browser and go to: `http://127.0.0.1:5000`

---

## 7. Flask installation commands

Run this command in your terminal to install Flask and required dependencies:
```bash
pip install -r requirements.txt
```
*(Or simply `pip install Flask Werkzeug gunicorn` if you don't use the requirements file).*

---

## 8. Project explanation

The **Advanced Complaint Management System** is a secure web application that acts as a bridge between users (students/employees) and the administration. 
- **Users** can register, log in, and submit detailed complaints (e.g., water, electricity, classroom issues) along with image proof (screenshots/photos). 
- **Admins** have a secure dashboard where they can view all submitted complaints, see the attached images, update the status of the complaints (Pending, In Progress, Resolved), or delete irrelevant complaints.
The project uses SQLite as a lightweight database and Flask for the backend, keeping it extremely accessible for 1st-year CSE students.

---

## 9. Algorithm

1. **Start**.
2. Initialize Flask App and SQLite Database (`complaints.db`).
3. Display the Home Page with options for User Login, User Registration, and Admin Login.
4. **User Flow**:
   a. User registers with unique ID. (Insert into `users` table).
   b. User logs in. Session is created.
   c. User submits a complaint with an optional image. (Insert into `complaints` table).
5. **Admin Flow**:
   a. Admin logs in with default credentials (`admin` / `admin123`).
   b. Admin dashboard fetches all records from `complaints` table.
   c. Admin updates status or deletes a complaint.
6. **Logout**: Destroy session and redirect to Home.
7. **Stop**.

---

## 10. Flowchart in text format

```text
[START]
   |
   v
[Home Page] --------> (Register) ---> [Save to DB] ---> (User Login)
   |                                                        |
   +---> (User Login) ---> [Validate DB] ---> [User Dashboard]
   |                                              |
   |                                              v
   |                                     [Submit Complaint Form] ---> [Save to DB & Uploads]
   |
   +---> (Admin Login) ---> [Validate DB] ---> [Admin Dashboard]
                                                  |
                                                  +---> [View All Complaints]
                                                  +---> [Update Status in DB]
                                                  +---> [Delete from DB]
```

---

## 11. File-by-file explanation

- **`app.py`**: The core Python backend file containing Flask routes, database connection logic, and file upload handling.
- **`requirements.txt`**: Contains the Python packages required to run the project (Flask, Werkzeug, gunicorn) for easy Render deployment.
- **`templates/layout.html`**: The base HTML template containing the navigation bar and common CSS links. Other pages inherit this.
- **`templates/home.html`**: The landing page with a hero section and login links.
- **`templates/register.html`**: Form for new users to create an account.
- **`templates/user_login.html` & `admin_login.html`**: Secure login forms for users and admins.
- **`templates/user_dashboard.html`**: The page where logged-in users submit their complaints.
- **`templates/admin_dashboard.html`**: The management panel for admins to view, update, and delete complaints.
- **`static/style.css`**: The modern, glassmorphism UI stylesheet defining the look and feel of the entire app.
- **`static/uploads/`**: Directory where uploaded screenshots and images are securely stored.

---

## 12. Database explanation

The project uses **SQLite3**, a built-in Python database.
1. **`users` Table**: Stores `id`, `full_name`, `user_id` (unique), `email`, and `password`.
2. **`admin` Table**: Stores admin credentials (`id`, `admin_id`, `password`). A default admin is auto-created.
3. **`complaints` Table**: Stores all complaint data including `user_name`, `user_id`, `email`, `problem_type`, `complaint_title`, `complaint_description`, `attachment` (filename), `status` (default 'Pending'), and `created_at`.

---

## 13. Output explanation

When running the project, you get a dynamic web interface. The forms feature glassmorphism (translucent backgrounds with blur). When a user submits a complaint, a flash message says "Complaint submitted successfully!" When the admin views the dashboard, they see a clean HTML table with color-coded badges for status (Yellow=Pending, Blue=In Progress, Green=Resolved).

---

## 14. Advantages

- **No Setup Needed**: Uses SQLite; no need to install heavy DBs like MySQL or XAMPP.
- **Beginner Friendly**: Simple Flask routing; easy to understand for 1st-year students.
- **Modern UI**: Looks highly professional, making a great impression in Viva/Presentations.
- **Secure**: Uses Flask sessions to prevent unauthorized access.

---

## 15. Limitations

- **Plaintext Passwords**: For simplicity in a 1st-year project, passwords are not hashed (though this can be easily added with `werkzeug.security`).
- **File System Uploads**: If deployed on a serverless platform (like Vercel), uploaded files disappear. Render handles disk storage better if a disk is attached, but local SQLite is ephemeral on free Render tiers (data resets on redeploy).

---

## 16. Future enhancements

- Password encryption using `generate_password_hash`.
- Email notifications when a complaint status is updated.
- A user history page where users can see their own past complaints.
- Advanced filters in the admin dashboard (e.g., filter by date or problem type).

---

## 17. Viva questions and answers

**Q1: What is Flask?**
**A**: Flask is a lightweight WSGI web application framework in Python. It is used to build web applications quickly and with minimal code.

**Q2: Why did you use SQLite for this project?**
**A**: SQLite is built into Python. It requires no separate server setup, making the project highly portable, easy to run, and perfect for a mini-project submission.

**Q3: How are file uploads handled in your project?**
**A**: When a user uploads a file, the form uses `enctype="multipart/form-data"`. The backend retrieves the file using `request.files`, secures the filename using Werkzeug's `secure_filename`, and saves it to the `static/uploads` folder.

**Q4: How do you prevent users from accessing the Admin dashboard?**
**A**: We use Flask `session`. When a user logs in, `session['user_id']` is set. When an admin logs in, `session['admin_id']` is set. The `/admin_dashboard` route checks if `session['admin_id']` exists; if not, it redirects them away.

**Q5: What is Jinja2?**
**A**: Jinja2 is the templating engine used by Flask. It allows us to write Python-like code (like `{% if %}` and `{{ variable }}`) directly inside HTML files to make them dynamic.

---

## 19. Common errors and solutions

- **Error**: `sqlite3.IntegrityError: UNIQUE constraint failed`
  - **Solution**: The user is trying to register with a `user_id` that already exists. Use a different ID.
- **Error**: `Method Not Allowed (405)`
  - **Solution**: The route is missing `methods=['POST']` in `app.py`.
- **Error**: `KeyError: 'user_id'`
  - **Solution**: The session was cleared or expired. The user needs to log in again.

---

## 20. Sample output descriptions

- **Home Page**: A dark blue/purple gradient screen with a centered glass card, inviting the user or admin to proceed.
- **Registration**: Form with smooth focus animations on input fields.
- **Admin Dashboard**: A wide table. Clicking the status dropdown changes the text. Viewing an image opens the uploaded screenshot in a new tab. Color-coded badges highlight pending items visually.

---

## 21. Explanation suitable for 10–15 mark university answer

**Title: Design and Implementation of an Advanced Complaint Management System**
This project presents a web-based Complaint Management System developed using Python (Flask), HTML5, CSS3, and SQLite. 

**Architecture & Modules**:
The system operates on a Client-Server architecture. The frontend (Client) is built with responsive HTML/CSS using a modern glassmorphism aesthetic. The backend (Server) uses Flask to handle HTTP requests.
1. **User Module**: Facilitates user registration, authentication (via Flask sessions), and complaint logging. Users can upload image evidence, which is parsed by `werkzeug.utils` and stored locally.
2. **Admin Module**: A secure portal where administrators can read data (CRUD operations) from the SQLite database. Admins update the lifecycle of a complaint from 'Pending' to 'Resolved'.

**Database Design**:
Data persistence is achieved via SQLite with three primary relations: Users, Admin, and Complaints. The system maintains referential integrity conceptually by linking the `user_id` in the complaints table to the registered user.

**Conclusion**:
The system efficiently digitalizes the manual complaint process, offering a secure, visually appealing, and robust solution suitable for institutional use.
