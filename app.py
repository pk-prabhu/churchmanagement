from flask import Flask, request, redirect, session, render_template_string
import sqlite3
import pandas as pd
import os

app = Flask(__name__)
app.secret_key = "church_secret"

# ================= SETTINGS =================

DB = "church.db"
UPLOAD_FOLDER = "uploads"

os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# ================= DATABASE =================

conn = sqlite3.connect(DB)
c = conn.cursor()

c.execute("""
CREATE TABLE IF NOT EXISTS members(

id INTEGER PRIMARY KEY AUTOINCREMENT,

church_name TEXT,
person_name TEXT,
christian_name TEXT,
dob TEXT,
age TEXT,
phone TEXT,
baptized TEXT,
baptized_date TEXT,
living_status TEXT,
death_date TEXT,
visiting_status TEXT,
visit_type TEXT,
family_status TEXT,
children_data TEXT,
present_address TEXT,
actual_address TEXT,
occupation TEXT,
photo TEXT

)

""")

conn.commit()
conn.close()

# ================= CHURCH LIST =================

churches = [

"SHARON MANDHIRAM ",
"ABRAHAM RARAJU MANDHIRAM ",
"KARAGRAHARAM ",
"SARADAPET "

]

# ================= HOME =================

@app.route("/")
def home():

    return render_template_string("""

<!DOCTYPE html>

<html>

<head>

<title>Church Management</title>

<meta name="viewport"
content="width=device-width, initial-scale=1.0">

<style>

*{
margin:0;
padding:0;
box-sizing:border-box;
}

body{
font-family:Arial,sans-serif;
background:#f0f2f5;
padding:15px;
}

.container{
width:100%;
max-width:900px;
margin:auto;
background:white;
padding:20px;
border-radius:20px;
box-shadow:0px 0px 15px rgba(0,0,0,0.1);
}

h1,h2,h3{
text-align:center;
margin-bottom:20px;
}

button{
width:100%;
padding:14px;
margin:10px 0;
border:none;
border-radius:10px;
background:#007bff;
color:white;
font-size:16px;
cursor:pointer;
}

button:hover{
opacity:0.9;
}

input,
textarea,
select{
width:100%;
padding:12px;
margin-bottom:15px;
border-radius:8px;
border:1px solid #ccc;
font-size:16px;
}

.child-row{
display:flex;
gap:10px;
margin-bottom:10px;
}

.child-row input{
flex:1;
}

.success{
text-align:center;
color:green;
font-size:22px;
margin-top:20px;
}

@media screen and (max-width:768px){

.container{
padding:15px;
}

.child-row{
flex-direction:column;
}

button{
font-size:15px;
padding:12px;
}

input,
textarea,
select{
font-size:15px;
}

}

</style>

</head>

<body>

<div class="container">

{% if not church_selected %}

<h1>Select Church</h1>

{% for church in churches %}

<a href="/?church={{church}}">

<button>{{church}}</button>

</a>

{% endfor %}

<a href="/login">

<button style="background:green;">

View Saved Data

</button>

</a>

{% else %}

<h2>{{church_selected}}</h2>

<form action="/save"
method="POST"
enctype="multipart/form-data">

<label>Church Name</label>

<input type="text"
name="church_name"
value="{{church_selected}}"
readonly>

<label>Name of the Person</label>

<input type="text"
name="person_name"
required>

<label>Christian Name</label>

<input type="text"
name="christian_name">

<label>Date of Birth</label>

<input type="date"
id="dob"
name="dob"
min="1800-01-01"
max="2100-12-31"
required>

<label>Age</label>

<input type="text"
id="age"
name="age"
readonly>

<label>Phone Number</label>

<input type="tel"
name="phone">

<label>Baptized</label>

<select id="baptized"
name="baptized">

<option>Yes</option>
<option>No</option>

</select>

<div id="baptizedDiv">

<label>Baptized Date</label>

<input type="date"
name="baptized_date">

</div>

<label>Living Status</label>

<select id="living"
name="living_status">

<option>Alive</option>
<option>Passed Away</option>

</select>

<div id="deathDiv"
style="display:none;">

<label>Date of Death</label>

<input type="date"
name="death_date">

</div>

<label>Visiting To Church</label>

<select id="visit"
name="visiting_status">

<option>Regular</option>
<option>Irregular</option>

</select>

<label>Visit Type</label>

<select name="visit_type">

<option>Local</option>
<option>Non Local</option>
<option>Visit Monthly</option>
<option>Festival Visit</option>
<option>They Don't Come At All</option>

</select>

<label>Family Status</label>

<select name="family_status">

<option>Husband</option>
<option>Wife</option>
<option>Children</option>

</select>

<h3>Children Details</h3>

<div id="children-container">

<div class="child-row">

<input type="text"
name="children_name"
placeholder="Child Name">

<input type="number"
name="children_age"
placeholder="Age">

</div>

</div>

<button type="button"
onclick="addChild()">

+ Add Child

</button>

<br><br>

<label>Present Address</label>

<textarea name="present_address"></textarea>

<label>Actual Address</label>

<textarea name="actual_address"></textarea>

<label>Occupation</label>

<input type="text"
name="occupation">

<label>Add Photo</label>

<input type="file"
name="photo">

<button type="submit">

Save Data

</button>

</form>

{% endif %}

</div>

<script>

const dob=document.getElementById("dob");
const age=document.getElementById("age");

if(dob){

dob.addEventListener("change",()=>{

let birth=new Date(dob.value);
let today=new Date();

let years=today.getFullYear()-birth.getFullYear();

age.value=years;

});

}

const living=document.getElementById("living");
const deathDiv=document.getElementById("deathDiv");

if(living){

living.addEventListener("change",()=>{

if(living.value==="Passed Away"){

deathDiv.style.display="block";

}
else{

deathDiv.style.display="none";

}

});

}

function addChild(){

let container=document.getElementById("children-container");

let div=document.createElement("div");

div.classList.add("child-row");

div.innerHTML=`

<input type="text"
name="children_name"
placeholder="Child Name">

<input type="number"
name="children_age"
placeholder="Age">

`;

container.appendChild(div);

}

</script>

</body>

</html>

""",

churches=churches,
church_selected=request.args.get("church"))

# ================= SAVE =================

@app.route("/save", methods=["POST"])
def save():

    data = request.form

    photo = request.files["photo"]

    filename = ""

    if photo and photo.filename:

        filename = photo.filename

        photo.save(
            os.path.join(
                UPLOAD_FOLDER,
                filename
            )
        )

    children_names = request.form.getlist("children_name")
    children_ages = request.form.getlist("children_age")

    children = []

    for n, a in zip(children_names, children_ages):

        if n:

            children.append(f"{n} ({a})")

    children_text = ", ".join(children)

    conn = sqlite3.connect(DB)
    c = conn.cursor()

    c.execute("""

    INSERT INTO members(

    church_name,
    person_name,
    christian_name,
    dob,
    age,
    phone,
    baptized,
    baptized_date,
    living_status,
    death_date,
    visiting_status,
    visit_type,
    family_status,
    children_data,
    present_address,
    actual_address,
    occupation,
    photo

    )

    VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)

    """,(

    data["church_name"],
    data["person_name"],
    data["christian_name"],
    data["dob"],
    data["age"],
    data["phone"],
    data["baptized"],
    data["baptized_date"],
    data["living_status"],
    data["death_date"],
    data["visiting_status"],
    data["visit_type"],
    data["family_status"],
    children_text,
    data["present_address"],
    data["actual_address"],
    data["occupation"],
    filename

    ))

    conn.commit()
    conn.close()

    export_excel()

    return """

    <html>

    <body style='font-family:Arial;
    padding:50px;
    text-align:center;'>

    <h1 style='color:green;'>

    Data Saved Successfully

    </h1>

    <a href='/'>

    <button style='padding:15px;
    width:250px;
    background:blue;
    color:white;
    border:none;
    border-radius:10px;'>

    Go Home

    </button>

    </a>

    </body>

    </html>

    """

# ================= EXPORT EXCEL =================

def export_excel():

    conn = sqlite3.connect(DB)

    df = pd.read_sql_query(
        "SELECT * FROM members",
        conn
    )

    conn.close()

    churches = df["church_name"].unique()

    with pd.ExcelWriter(
        "church_data.xlsx",
        engine="openpyxl"
    ) as writer:

        for church in churches:

            church_df = df[
                df["church_name"] == church
            ]

            church_df.to_excel(
                writer,
                sheet_name=church[:31],
                index=False
            )

# ================= LOGIN =================

@app.route("/login", methods=["GET","POST"])
def login():

    if request.method == "POST":

        password = request.form["password"]

        if password == "admin123":

            session["admin"] = True

            return redirect("/dashboard")

    return """

<!DOCTYPE html>

<html>

<head>

<meta name='viewport'
content='width=device-width, initial-scale=1.0'>

<style>

body{
font-family:Arial;
padding:20px;
background:#f0f2f5;
}

.box{
max-width:400px;
margin:auto;
background:white;
padding:30px;
border-radius:15px;
margin-top:100px;
}

input{
width:100%;
padding:12px;
margin-bottom:15px;
border-radius:8px;
border:1px solid #ccc;
}

button{
width:100%;
padding:12px;
background:green;
color:white;
border:none;
border-radius:10px;
}

</style>

</head>

<body>

<div class='box'>

<h1>Admin Login</h1>

<form method='POST'>

<input type='password'
name='password'
placeholder='Enter Password'>

<button type='submit'>

Login

</button>

</form>

</div>

</body>

</html>

"""

# ================= DASHBOARD =================

@app.route("/dashboard")
def dashboard():

    if not session.get("admin"):

        return redirect("/login")

    conn = sqlite3.connect(DB)

    df = pd.read_sql_query(
        "SELECT * FROM members",
        conn
    )

    conn.close()

    return df.to_html()

# ================= RUN =================

if __name__ == "__main__":

    app.run(
        host="0.0.0.0",
        port=5000,
        debug=True
    )