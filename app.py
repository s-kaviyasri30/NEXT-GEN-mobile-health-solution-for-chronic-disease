import bcrypt
from flask import Flask, render_template, request, flash, redirect
import pickle
import numpy as np
from PIL import Image
from tensorflow.python.keras.models import load_model
import sklearn.externals as extjoblib
import joblib
import mysql.connector
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email.mime.image import MIMEImage
from email import encoders
import imghdr

db = mysql.connector.connect(host='localhost', user='root',password='',database='kidney')
cursor=db.cursor(buffered=True)

app = Flask(__name__)

def predict1(values, dic):
    if len(values) == 18:
        model = pickle.load(open('kidney.pkl','rb'))
        values = np.asarray(values)
        return model.predict(values.reshape(1, -1))[0]


@app.route('/')
def login():
    return render_template('login.html')


@app.route('/loginpost', methods=['POST'])
def userloginpost():
    if request.method == 'POST':
        uname = request.form.get('uname')
        password = request.form.get('password')

        # Fetch user from the database
        sql = "SELECT id, uname, password, role FROM users WHERE uname = %s"
        cursor.execute(sql, (uname,))
        account = cursor.fetchone()

        if account:
            user_id, username, hashed_password, role = account

            # Verify password
            if bcrypt.checkpw(password.encode('utf-8'), hashed_password.encode('utf-8')):
                session['user_id'] = user_id
                session['username'] = username
                session['role'] = role  # Store role for access control

                flash("✅ Login Successful!", "success")
                return redirect('/home')
            else:
                flash("❌ Incorrect Password!", "danger")
                return redirect('/')
        else:
            flash("❌ User not found!", "danger")
            return redirect('/')

    flash('❌ Method not allowed.', "danger")
    return redirect('/')

@app.route('/quiz')
def quiz():
    questions = [
		{
			'id': 1,
			'question': 'Have you been told you have diabetes?',
			'options': ['Yes', 'Borderline or pre-diabetes', 'No','Don’t know']
		},
		{
			'id': 2,
			'question': 'Have you been told that you have high blood pressure, or do you take medicine for your blood pressure?',
			'options': ['Yes', 'No', 'I donot know']
		},
		{
			'id': 3,
			'question': 'Have you been told that you have heart disease or heart failure?',
			'options': ['Yes', 'No', 'I donot know']
		} ]
    return render_template('quiz.html', questions=questions)
@app.route('/NewUser')
def newuser():
    return render_template('NewUser.html')

@app.route('/reg', methods=['POST', 'GET'])
def register():
    if request.method == 'POST':
        name = request.form.get('name')
        uname = request.form.get('uname')
        email = request.form.get('email')
        phone = request.form.get('phone')
        age = request.form.get('age')
        password = request.form.get('psw')
        gender = request.form.get('gender')


        cursor.execute("SELECT email FROM users WHERE email = %s", (email,))
        existing_user = cursor.fetchone()

        if existing_user:
            flash("❌ Email already registered! Please log in.", "danger")
            return redirect('/')


        hashed_password = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())

  
        sql = "INSERT INTO users (name, uname, email, phone, age, password, gender, status) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)"
        val = (name, uname, email, phone, age, hashed_password, gender, 'Normal')
        cursor.execute(sql, val)
        db.commit()

        flash("✅ Registration Successful! Please login.", "success")
        return redirect('/')

    return render_template('NewUser.html') # Adjust the template name as needed

@app.route("/home")
def home():
    return render_template('home1.html')


@app.route("/kidney", methods=['GET', 'POST'])
def kidneyPage():
    return render_template('kidney.html')


def report_send_mail(mailid1,message):
    '''
    This function sends mail
    '''
    #label = "Eye Close"
    #with open(image_path, 'rb') as f:
        #img_data = f.read()
    fromaddr = "sdprotrichy2k23@gmail.com"
    toaddr = mailid1
    msg = MIMEMultipart()
    msg['From'] = fromaddr
    msg['To'] = toaddr
    msg['Subject'] = "Alert"
    body = message
    msg.attach(MIMEText(body, 'plain'))  # attach plain text
    #image = MIMEImage(img_data, name=os.path.basename(image_path))
    #msg.attach(image) # attach image
    s1 = smtplib.SMTP('smtp.gmail.com',587)
    s1.starttls()
    s1.login(fromaddr, "xwycjezbamzaroti")
    text = msg.as_string()
    s1.sendmail(fromaddr, toaddr, text)
    s1.quit()



@app.route("/predict", methods=['POST', 'GET'])
def predictPage():
    if request.method == 'POST':
        # Extracting form data
        age = request.form.get('age')
        bp = request.form.get('bp')
        value = int(bp)
        al = request.form.get('al')
        su = request.form.get('su')
        rbc = request.form.get('rbc')
        pc = request.form.get('pc')
        pcc = request.form.get('pcc')
        ba = request.form.get('ba')
        bgr = request.form.get('bgr')
        bu = request.form.get('bu')
        sc = request.form.get('sc')
        pot = request.form.get('pot')
        wc = request.form.get('wc')
        htn = request.form.get('htn')
        dm = request.form.get('dm')
        cad = request.form.get('cad')
        pe = request.form.get('pe')
        ane = request.form.get('ane')

        # Load the machine learning model
        model = joblib.load('kidney.pkl')
        
        # Make predictions
        pred = model.predict([[age, bp, al, su, rbc, pc, pcc, ba, bgr, bu, sc, pot, wc, htn, dm, cad, pe, ane]])[0]
        
        # Determine stage based on bp value
        if value > 90 and value < 110:
            stage = 'Stage 1: Normal'
        elif value > 60 and value < 90:
            stage = 'Stage 2: Mild'
        elif value > 45 and value < 60:
            stage = 'Stage 3A: Moderate'
        elif value > 30 and value < 45:
            stage = 'Stage 3B: Moderate'
        elif value > 15 and value < 30:
            stage = 'Stage 4: Severe'
        elif value < 15:
            stage = 'Stage 5: End Stage'

        # Update user status in the database
        query = "UPDATE users SET status = %s WHERE age = %s"
        cursor.execute(query, (stage, age))
        db.commit()

        # Get email of the user
        sql = "SELECT email from users WHERE age = %s"
        cursor.execute(sql, (age,))
        result = cursor.fetchone()
        email = result[0]

        # Send email with report
        report_send_mail(email, stage)

        return render_template('predict.html', pred=pred, sta=stage)
    

from flask import Flask, render_template, request, redirect, session, flash
import mysql.connector
import smtplib
from email.mime.text import MIMEText
import threading
import schedule
import time
import os

app.secret_key = 'your_very_secret_key' 

# Admin Credentials
ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "admin123"


# Admin Login
@app.route('/admin', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
            session['admin'] = True
            flash("Welcome Admin!", "success")
            return redirect('/admin_dashboard')
        else:
            flash("❌ Invalid Admin Credentials", "danger")
    return render_template('admin_login.html')

# Admin Dashboard (Add Medicines)
@app.route('/admin_dashboard', methods=['GET', 'POST'])
def admin_dashboard():
    if 'admin' not in session:
        flash("❌ Unauthorized Access!", "danger")
        return redirect('/admin')

    if request.method == 'POST':
        name = request.form['name']
        expiry = request.form['expiry']
        price = request.form['price']
        manufacturer = request.form['manufacturer']
        
        try:
            sql = "INSERT INTO medicines (name, expiry, price, manufacturer) VALUES (%s, %s, %s, %s)"
            cursor.execute(sql, (name, expiry, price, manufacturer))
            db.commit()
            flash(" Medicine Added Successfully!", "success")
        except mysql.connector.Error as err:
            flash(f"❌ Error adding medicine: {err}", "danger")

    return render_template('admin_dashboard.html')

# User Login
@app.route('/user_login', methods=['POST'])
def user_login():
    email = request.form.get('email')
    password = request.form.get('password')

    cursor.execute("SELECT id, email, password FROM users WHERE email = %s", (email,))
    user = cursor.fetchone()

    if user and bcrypt.checkpw(password.encode('utf-8'), user[2].encode('utf-8')):  # Verify hashed password
        session['user_id'] = user[0]
        session['email'] = user[1]
        flash(" Login Successful!", "success")
        return redirect('/user_dashboard')
    else:
        flash("❌ Invalid Login Credentials!", "danger")
        return redirect('/')


@app.route('/user_dashboard', methods=['GET', 'POST'])
def user_dashboard():
    if 'user_id' not in session:
        flash("❌ Please log in first!", "danger")
        return redirect('/')

    cursor.execute("SELECT * FROM medicines")
    medicines = cursor.fetchall()

    if request.method == 'POST':
        medicine_id = request.form['medicine_id']
        quantity = int(request.form['quantity'])

       
        cursor.execute("SELECT price FROM medicines WHERE id = %s", (medicine_id,))
        price = cursor.fetchone()[0]
        total_price = price * quantity

     
        cursor.execute("INSERT INTO orders (user_id, medicine_id, quantity, total_price) VALUES (%s, %s, %s, %s)",
                       (session['user_id'], medicine_id, quantity, total_price))
        db.commit()

        
        send_email(session['email'], "Order Confirmation", f"Your order for medicine (ID: {medicine_id}) is confirmed!")

        flash(" Order Placed Successfully!", "success")
        return redirect('/user_dashboard')

    return render_template('user_dashboard.html', medicines=medicines)

def send_email(to_email, subject, body):
    sender_email = "daminmain@gmail.com"
    sender_password = "kpqtxqskedcykwjz"  # Use Gmail App Password

    try:
        msg = smtplib.SMTP('smtp.gmail.com', 587)
        msg.starttls()
        msg.login(sender_email, sender_password)
        msg.sendmail(sender_email, to_email, f"Subject: {subject}\n\n{body}")
        msg.quit()
        print(f"📧 Email sent to {to_email}!")
    except Exception as e:
        print(f"❌ Email sending failed: {e}")


@app.route('/process_payment', methods=['POST'])
def process_payment():
    if 'user_id' not in session:
        flash("❌ Please login first!", "danger")
        return redirect('/')

    medicine_id = request.form['medicine_id']
    total_price = request.form['total_price']
    payment_method = request.form['payment_method']

    # Store order in the database
    cursor.execute("INSERT INTO orders (user_id, medicine_id, total_price, status) VALUES (%s, %s, %s, %s)",
                   (session['user_id'], medicine_id, total_price, 'Completed'))
    db.commit()

    # Send Order Confirmation Email
    send_email(session['email'], "Payment Successful", f"Your payment of ${total_price} was successful! Your order is confirmed.")

    flash("✅ Payment Successful! Order Confirmed.", "success")
    return redirect('/user_dashboard')


import schedule
import time
import threading
import smtplib
from email.mime.text import MIMEText

def send_email(to_email, subject, body):
    sender_email = "daminmain@gmail.com"
    sender_password = "kpqtxqskedcykwjz" 
    try:
        msg = MIMEText(body)
        msg['Subject'] = subject
        msg['From'] = sender_email
        msg['To'] = to_email

        server = smtplib.SMTP('smtp.gmail.com', 587)
        server.starttls()
        server.login(sender_email, sender_password)
        server.sendmail(sender_email, to_email, msg.as_string())
        server.quit()

        print(f"📧 Reminder email sent to {to_email}!")
    except Exception as e:
        print(f"❌ Email sending failed: {e}")

def send_reminders(message):
    cursor.execute("SELECT email FROM users")
    users = cursor.fetchall()

    for user in users:
        email = user[0]
        send_email(email, "Daily Reminder", message)

def schedule_tasks():
    schedule.every().day.at("09:00").do(send_reminders, "9:00 AM - Eat Breakfast 🍽️")
    schedule.every().day.at("09:30").do(send_reminders, "9:30 AM - Take Medicine 💊")
    
    schedule.every().day.at("13:00").do(send_reminders, "1:00 PM - Eat Lunch 🍛")
    schedule.every().day.at("13:30").do(send_reminders, "1:30 PM - Take Medicine 💊")

    schedule.every().day.at("17:03").do(send_reminders, "8:00 PM - Eat Dinner 🍽️")
    schedule.every().day.at("20:30").do(send_reminders, "8:30 PM - Take Medicine 💊")

    while True:
        schedule.run_pending()
        time.sleep(60)


reminder_thread = threading.Thread(target=schedule_tasks, daemon=True)
reminder_thread.start()


# Logout
@app.route('/logout')
def logout():
    session.clear()
    flash("✅ Logged out successfully!", "info")
    return redirect('/')


if __name__ == '__main__':
    app.run(debug = True,port=2569)
