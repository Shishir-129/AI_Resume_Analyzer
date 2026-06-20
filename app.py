# import Flask class from the flask library
from flask import Flask, render_template, request, redirect, session
from db import Base, engine, SessionLocal 
import models
import PyPDF2
import docx
import json
import ai

app = Flask(__name__) # creates a flask application object
app.secret_key = "secret123"

Base.metadata.create_all(bind=engine)

#HOME
@app.route("/") # decorator used when we visit root URL '/', we go to the below fxn
def home():
    if "user" in session:   # check if user is already logged in ; if 'user' exists in session, it means login is active
        return redirect("/dashboard") # send user to dashboard page
    return redirect("/login")   # send user to the login page

# SIGNUP
@app.route("/signup", methods=["GET","POST"])  # 'GET' : show the page ; 'POST' : send form data after user clicks submit
def signup():
    # process submitted form
    db = SessionLocal()  # opens a database session; this lets you talk to the database

    if request.method == "POST":       # checks if the form was submitted
        email = request.form.get("email")   # gets the email entered in the signup form ; 'email' is the name used there
        password = request.form.get("password") # gets the password entered in the form

        existing_user = db.query(models.User).filter_by(email=email).first()  # searches the database for a user with the same email ; this is checking if the user already exists
        if existing_user:
            return "User already exists"
        
        user = models.User(email=email, password=password)
        db.add(user)
        db.commit()     # store it in the database (TiDB)

        return redirect("/login")  # redirect to login page after successful signup
    # show the signup page when nothing was submitted yet; #GET method
    return render_template("signup.html")   # shows the signup.html page if POST case doesn't happen; that means the user is just opening the signup page normally

#LOGIN
@app.route("/login",methods=["GET","POST"])
def login():
    db = SessionLocal()

    if request.method == "POST":
        email = request.form.get("email")
        password = request.form.get("password")

        user = db.query(models.User).filter_by(email=email,password=password).first()

        if user:    # if user exists
            session["user"] = user.email  # store the user in session
            return redirect("/dashboard")   # send them to dashboard
        else:
            return "Invalid credentials"
    
    return render_template("login.html")

#DASHBOARD
@app.route("/dashboard", methods = ["GET","POST"])
def dashboard():
    if "user" not in session:   # session is a tiny memory for the login state; remembers who is logged in; lasts only while the browser is open
        return redirect("/login")
    
    result = None

    if request.method == "POST":
        user_goal = request.form.get("role")
        resume_text = request.form.get("resume")

        file = request.files.get("file")

        #file handling
        if file and file.name != "":  # if file and file name is not empty
            if file.filename.endswith(".pdf"):
                try:
                    pdf_reader = PyPDF2.PdfReader(file)
                    text = ""
                    for page in pdf_reader.pages:
                        text += page.extract_text() or ""   # if page.extract_text() gives nothing i.e returns None, add "" instead i.e empty string. it helps prevent error
                    resume_text = text
                except Exception as e:
                    result = {"error": f"PDF error: {str(e)}"}

            elif file.filename.endswith(".docx"):
                try:
                    doc = docx.Document(file)
                    text = ""
                    for para in doc.paragraphs:
                        text += para.text + "\n"
                    resume_text = text
                except Exception as e:
                    result = {"error": f"Docx error: {str(e)}"}
            
        if resume_text and user_goal:
            try:
                result = ai.analyze_resume(resume_text,user_goal)

                # save to db
                db = SessionLocal()
                user = db.query(models.User).filter_by(email=session["user"]).first()  # finds the currenlty logged-in user from the database

                report = models.Reports(    # creates a new report record
                    user_id = user.id,
                    resume_text = resume_text,
                    result = json.dumps(result)
                )

                db.add(report)
                db.commit()

            except Exception as e:
                result = {"error": f"AI error: {str(e)}"}

    return render_template("dashboard.html",       # show the dashboard page, and fill it with the current user and the analysis result
                               user=session["user"],
                               result = result)

#HISTORY
@app.route("/history")
def history():
    if "user" not in session:
        return redirect("/login")
    
    db = SessionLocal()
    user = db.query(models.User).filter_by(email = session["user"]).first()

    reports = db.query(models.Reports).filter_by(user_id = user.id).all()   # get all reports that belong to the current user

    # convert JSON string --> dictionary
    parsed_reports = []
    for r in reports:
        try:
            parsed_result = json.loads(r.result)
        except:
            parsed_result = []

        parsed_reports.append({
            "resume":r.resume_text,
            "result":parsed_result
        })

    return render_template("history.html", reports = parsed_reports)

# LOGOUT route
@app.route("/logout")
def logout():
    session.pop("user", None)   # remove user from the session, None is used so it does not crash if 'user' is already missing
    return redirect("/login")



if __name__ == "__main__":
    app.run(debug=True)     # starts the Flask web server where our app runs; server listens for requests