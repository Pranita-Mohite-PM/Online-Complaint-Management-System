# Online Complaint Management System

A web-based application developed using Python Flask and MySQL to manage and track user complaints.

## Project Overview

The Online Complaint Management System allows users to register, log in, submit complaints, and track their complaint status. Administrators can view complaints, search records, and update complaint statuses.

## Features

### User Module
- User Registration and Login
- Submit New Complaints
- View Complaint History
- Track Complaint Status

### Admin Module
- Admin Login
- View All Complaints
- Search Complaints
- Filter Complaints by Status
- Update Complaint Status

## Technologies Used

- Python
- Flask
- MySQL
- HTML
- CSS
- Git and GitHub

## Project Structure

```text
Online_Complaint_System/
│
├── app.py
├── requirements.txt
├── .gitignore
├── static/
│   └── style.css
│
└── templates/
    ├── home.html
    ├── register.html
    ├── login.html
    ├── dashboard.html
    ├── complaint.html
    ├── my_complaints.html
    ├── admin_login.html
    └── admin_dashboard.html
```

## Installation and Setup

1. Clone this repository.
2. Create and activate a Python virtual environment.
3. Install the required packages:

```bash
pip install -r requirements.txt
```

4. Create the MySQL database and configure the required tables.
5. Create a `.env` file with your database credentials and Flask secret key.
6. Run the application:

```bash
python app.py
```

7. Open your browser and visit:

```text
http://127.0.0.1:5000
```

## Author

Developed as an MCA academic project.

## License

This project is available for educational purposes.