from flask import Flask, render_template_string, request, redirect, session
import sqlite3
import os

app = Flask(__name__)
app.secret_key = 'secret_key'

# CSS (as a string)
style = """
<style>
body.dark {
  background-color: #121212;
  color: #fff;
  font-family: Arial, sans-serif;
}
.container {
  max-width: 400px;
  margin: 100px auto;
  padding: 20px;
  background-color: #1f1f1f;
  border-radius: 10px;
  box-shadow: 0 0 10px rgba(255, 255, 255, 0.1);
}
input, select {
  width: 100%;
  padding: 10px;
  margin: 10px 0;
  border: none;
  border-radius: 5px;
}
button {
  width: 100%;
  padding: 10px;
  background-color: #03dac6;
  border: none;
  color: black;
  font-weight: bold;
  border-radius: 5px;
}
a {
  color: #bb86fc;
}
.error {
  color: red;
}
.logout {
  display: inline-block;
  padding: 10px 20px;
  background: red;
  color: white;
  text-decoration: none;
  border-radius: 5px;
}
table {
  width: 100%;
  margin-top: 20px;
}
td, th {
  padding: 10px;
  border-bottom: 1px solid #ccc;
}
</style>
"""

def init_db():
    conn = sqlite3.connect('employee.db')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE,
        password TEXT,
        role TEXT,
        name TEXT,
        address TEXT,
        contact TEXT
    )''')
    conn.commit()
    conn.close()

@app.route('/')
def home():
    return redirect('/login')

@app.route('/login', methods=['GET', 'POST'])
def login():
    error = ''
    html = f"""
    {style}
    <body class="dark">
    <div class="container">
        <h2>Login</h2>
        <form method="POST">
            <input type="text" name="username" placeholder="Username" required>
            <input type="password" name="password" placeholder="Password" required>
            <select name="role">
                <option value="admin">Admin</option>
                <option value="employee">Employee</option>
            </select>
            <button type="submit">Login</button>
        </form>
        <a href="/register">Register</a><br>
        <p class="error">{{{{error}}}}</p>
    </div>
    </body>
    """
    if request.method == 'POST':
        uname = request.form['username']
        pwd = request.form['password']
        role = request.form['role']
        conn = sqlite3.connect('employee.db')
        c = conn.cursor()
        c.execute("SELECT * FROM users WHERE username=? AND password=? AND role=?", (uname, pwd, role))
        user = c.fetchone()
        conn.close()
        if user:
            session['username'] = uname
            session['role'] = role
            return redirect('/admin' if role == 'admin' else '/employee')
        else:
            error = 'Invalid credentials'
    return render_template_string(html, error=error)

@app.route('/register', methods=['GET', 'POST'])
def register():
    html = f"""
    {style}
    <body class="dark">
    <div class="container">
        <h2>Register</h2>
        <form method="POST">
            <input type="text" name="username" placeholder="Username" required>
            <input type="password" name="password" placeholder="Password" required>
            <select name="role">
                <option value="employee">Employee</option>
                <option value="admin">Admin</option>
            </select>
            <button type="submit">Register</button>
        </form>
        <a href="/login">Back to Login</a>
    </div>
    </body>
    """
    if request.method == 'POST':
        uname = request.form['username']
        pwd = request.form['password']
        role = request.form['role']
        conn = sqlite3.connect('employee.db')
        c = conn.cursor()
        try:
            c.execute("INSERT INTO users (username, password, role) VALUES (?, ?, ?)", (uname, pwd, role))
            conn.commit()
        except:
            pass
        conn.close()
        return redirect('/login')
    return render_template_string(html)

@app.route('/admin')
def admin_dashboard():
    if session.get('role') != 'admin':
        return redirect('/login')
    conn = sqlite3.connect('employee.db')
    c = conn.cursor()
    c.execute("SELECT id, username FROM users WHERE role='employee'")
    employees = c.fetchall()
    conn.close()
    html = f"""
    {style}
    <body class="dark">
    <div class="container">
        <h2>Admin Dashboard</h2>
        <a href="/add_employee">Add Employee</a> | <a href="/logout" class="logout">Logout</a>
        <table>
            <tr><th>ID</th><th>Username</th><th>Action</th></tr>
            {''.join(f'<tr><td>{e[0]}</td><td>{e[1]}</td><td><a href="/delete_employee/{e[0]}">Delete</a></td></tr>' for e in employees)}
        </table>
    </div>
    </body>
    """
    return render_template_string(html)

@app.route('/add_employee', methods=['GET', 'POST'])
def add_employee():
    if session.get('role') != 'admin':
        return redirect('/login')
    html = f"""
    {style}
    <body class="dark">
    <div class="container">
        <h2>Add Employee</h2>
        <form method="POST">
            <input type="text" name="username" placeholder="Username" required>
            <input type="password" name="password" placeholder="Password" required>
            <button type="submit">Add</button>
        </form>
        <a href="/admin">Back</a>
    </div>
    </body>
    """
    if request.method == 'POST':
        uname = request.form['username']
        pwd = request.form['password']
        conn = sqlite3.connect('employee.db')
        c = conn.cursor()
        c.execute("INSERT INTO users (username, password, role) VALUES (?, ?, 'employee')", (uname, pwd))
        conn.commit()
        conn.close()
        return redirect('/admin')
    return render_template_string(html)

@app.route('/delete_employee/<int:id>')
def delete_employee(id):
    if session.get('role') != 'admin':
        return redirect('/login')
    conn = sqlite3.connect('employee.db')
    c = conn.cursor()
    c.execute("DELETE FROM users WHERE id=?", (id,))
    conn.commit()
    conn.close()
    return redirect('/admin')

@app.route('/employee', methods=['GET', 'POST'])
def employee_dashboard():
    if session.get('role') != 'employee':
        return redirect('/login')
    conn = sqlite3.connect('employee.db')
    c = conn.cursor()
    if request.method == 'POST':
        name = request.form['name']
        address = request.form['address']
        contact = request.form['contact']
        c.execute("UPDATE users SET name=?, address=?, contact=? WHERE username=?", (name, address, contact, session['username']))
        conn.commit()
    c.execute("SELECT name, address, contact FROM users WHERE username=?", (session['username'],))
    data = c.fetchone()
    conn.close()
    html = f"""
    {style}
    <body class="dark">
    <div class="container">
        <h2>Employee Dashboard</h2>
        <form method="POST">
            <input type="text" name="name" placeholder="Name" value="{data[0] if data and data[0] else ''}">
            <input type="text" name="address" placeholder="Address" value="{data[1] if data and data[1] else ''}">
            <input type="text" name="contact" placeholder="Contact" value="{data[2] if data and data[2] else ''}">
            <button type="submit">Update</button>
        </form>
        <a href="/logout" class="logout">Logout</a>
    </div>
    </body>
    """
    return render_template_string(html)

@app.route('/logout')
def logout():
    session.clear()
    return redirect('/login')

if __name__ == '__main__':
    init_db()
    app.run(debug=True)
