from flask import Flask, render_template, request, redirect, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
import mysql.connector
import os
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

@app.after_request
def add_no_cache(response):
    response.headers['Cache-Control'] = 'no-store, no-cache, must-revalidate, max-age=0'
    response.headers['Pragma'] = 'no-cache'
    response.headers['Expires'] = '0'
    return response
app.secret_key = os.getenv("FLASK_SECRET_KEY")

# MySQL Database Connection
db = mysql.connector.connect(
    host=os.getenv("DB_HOST"),
    user=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    database=os.getenv("DB_NAME")
)
print("MySQL Database Connected Successfully!")

@app.route('/')
def home():
    return render_template('home.html')
@app.route('/register-page')
def register_page():
    return render_template('register.html')


@app.route('/login-page')
def login_page():
    return render_template('login.html')

@app.route('/admin-login-page')
def admin_login_page():
    return render_template('admin_login.html')

@app.route('/register', methods=['POST'])
def register():
    name = request.form['name']
    email = request.form['email']
    password = request.form['password']

    hashed_password = generate_password_hash(password)

    cursor = db.cursor()

    query = "INSERT INTO users (name, email, password) VALUES (%s, %s, %s)"
    values = (name, email, hashed_password)

    cursor.execute(query, values)
    db.commit()

    cursor.close()

    flash("Registration Successful! Please Login.", "success")
    return redirect('/login-page')


@app.route('/login', methods=['POST'])
def login():
    email = request.form['email']
    password = request.form['password']

    cursor = db.cursor()

    query = "SELECT password FROM users WHERE email = %s"
    cursor.execute(query, (email,))

    result = cursor.fetchone()
    cursor.close()

    if result and check_password_hash(result[0], password):

        cursor = db.cursor()

        cursor.execute(
            "SELECT user_id, name FROM users WHERE email = %s",
            (email,)
        )

        user = cursor.fetchone()
        cursor.close()

        session['user_id'] = user[0]
        session['user_name'] = user[1]

        return redirect('/dashboard')

    return "Invalid Email or Password!"



@app.route('/admin-login', methods=['POST'])
def admin_login():
    username = request.form['username']
    password = request.form['password']

    cursor = db.cursor()
    cursor.execute(
        "SELECT admin_id, username, password FROM admin WHERE username = %s",
        (username,)
    )

    admin = cursor.fetchone()
    cursor.close()

    if admin and check_password_hash(admin[2], password):
        session['admin_id'] = admin[0]
        session['admin_username'] = admin[1]
        return redirect('/admin-dashboard')

    return "Invalid Admin Username or Password!"

# @app.route('/admin-dashboard')
# def admin_dashboard():
#     if 'admin_id' not in session:
#         return redirect('/admin-login-page')

#     cursor = db.cursor()

#     query = """
#         SELECT complaints.complaint_id,
#                users.name,
#                users.email,
#                complaints.subject,
#                complaints.description,
#                complaints.status,
#                complaints.created_at
#         FROM complaints
#         JOIN users ON complaints.user_id = users.user_id
#         ORDER BY complaints.created_at DESC
#     """

#     cursor.execute(query)
#     complaints = cursor.fetchall()
#     cursor.close()

#     return render_template(
#         'admin_dashboard.html',
#         complaints=complaints
#     )


@app.route('/admin-dashboard')
def admin_dashboard():
    if 'admin_id' not in session:
        return redirect('/admin-login-page')

    search = request.args.get('search', '').strip()
    status = request.args.get('status', '').strip()

    cursor = db.cursor()

    # query = """
    #     SELECT complaints.complaint_id,
    #            users.name,
    #            users.email,
    #            complaints.subject,
    #            complaints.description,
    #            complaints.status,
    #            complaints.created_at
    #     FROM complaints
    #     JOIN users ON complaints.user_id = users.user_id
    #     WHERE users.name LIKE %s
    #        OR users.email LIKE %s
    #        OR complaints.subject LIKE %s
    #     ORDER BY complaints.created_at DESC
    # """
    
    query = """
        SELECT complaints.complaint_id,
               users.name,
               users.email,
               complaints.subject,
               complaints.description,
               complaints.status,
               complaints.created_at
        FROM complaints
        JOIN users ON complaints.user_id = users.user_id
        WHERE (
            users.name LIKE %s
            OR users.email LIKE %s
            OR complaints.subject LIKE %s
        )
    """

    if status:
        query += " AND complaints.status = %s"

    query += " ORDER BY complaints.created_at DESC"

    search_value = "%" + search + "%"

    if status:
        cursor.execute(query, (search_value, search_value, search_value, status))
    else:
        cursor.execute(query, (search_value, search_value, search_value))

    complaints = cursor.fetchall()
    cursor.close()

    # query += " AND complaints.status = %s"


    # # search_value = "%" + search + "%"

    # cursor.execute(query, (search_value, search_value, search_value))

    # complaints = cursor.fetchall()
    # cursor.close()

    return render_template(
        'admin_dashboard.html',
        complaints=complaints
    )


@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect('/login-page')

    return render_template(
        'dashboard.html',
        name=session['user_name']
    )


@app.route('/my-complaints')
def my_complaints():
    if 'user_id' not in session:
        return redirect('/login-page')

    cursor = db.cursor()

    query = """
        SELECT complaint_id, subject, description, status, created_at
        FROM complaints
        WHERE user_id = %s
        ORDER BY created_at DESC
    """

    cursor.execute(query, (session['user_id'],))
    complaints = cursor.fetchall()

    cursor.close()

    return render_template(
        'my_complaints.html',
        complaints=complaints
    )


# @app.route('/submit-complaint', methods=['POST'])
# @app.route('/complaint-page')
# def complaint_page():
#     if 'user_id' not in session:
#         return redirect('/login-page')

#     return render_template('complaint.html')
# def submit_complaint():
#     if 'user_id' not in session:
#         return redirect('/login-page')

#     subject = request.form['subject']
#     description = request.form['description']
#     user_id = session['user_id']

#     cursor = db.cursor()

#     query = """
#         INSERT INTO complaints (user_id, subject, description)
#         VALUES (%s, %s, %s)
#     """

#     values = (user_id, subject, description)

#     cursor.execute(query, values)
#     db.commit()
#     cursor.close()

#     flash("Complaint Submitted Successfully!", "success")
#     return redirect('/dashboard')


@app.route('/complaint-page')
def complaint_page():
    if 'user_id' not in session:
        return redirect('/login-page')

    return render_template('complaint.html')


@app.route('/submit-complaint', methods=['POST'])
def submit_complaint():
    if 'user_id' not in session:
        return redirect('/login-page')

    subject = request.form['subject']
    description = request.form['description']
    user_id = session['user_id']

    cursor = db.cursor()

    query = """
        INSERT INTO complaints (user_id, subject, description)
        VALUES (%s, %s, %s)
    """

    values = (user_id, subject, description)

    cursor.execute(query, values)
    db.commit()
    cursor.close()

    flash("Complaint Submitted Successfully!", "success")
    return redirect('/dashboard')




@app.route('/update-status', methods=['POST'])
def update_status():
    if 'admin_id' not in session:
        return redirect('/admin-login-page')

    complaint_id = request.form['complaint_id']
    status = request.form['status']

    if status not in ['Pending', 'In Progress', 'Resolved']:
        return "Invalid Status!"

    cursor = db.cursor()

    query = """
        UPDATE complaints
        SET status = %s
        WHERE complaint_id = %s
    """

    cursor.execute(query, (status, complaint_id))
    db.commit()
    cursor.close()

    flash("Complaint Status Updated Successfully!", "success")
    return redirect('/admin-dashboard')


# if __name__ == '__main__':
#     admin_username = "admin"
#     admin_password = input("Enter a new admin password: ")

#     hashed_password = generate_password_hash(admin_password)

#     cursor = db.cursor()

#     cursor.execute(
#     "UPDATE admin SET password = %s WHERE username = %s",
#     (hashed_password, admin_username)
# )
#     db.commit()
#     cursor.close()

#     print("Admin Account Created Successfully!")

#     app.run(debug=True)


@app.route('/logout')
def logout():
    if 'admin_id' in session:
        session.clear()
        return redirect('/admin-login-page')

    session.clear()
    return redirect('/login-page')

if __name__ == '__main__':
    app.run(debug=True)