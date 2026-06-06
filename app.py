from flask import Flask, request, session, redirect, jsonify
import requests
import json
import os

app = Flask(__name__)

# ================= CONFIG =================
app.secret_key = "change_this_to_a_random_string"

CLIENT_ID = "1512440719871180910"
CLIENT_SECRET = "SXhcsuG_fdmAe4mU-ojkCigCpiLOOHYD"
REDIRECT_URI = "http://127.0.0.1:5000/callback"

OAUTH_URL = "https://discord.com/api/oauth2/authorize"
TOKEN_URL = "https://discord.com/api/oauth2/token"
API_BASE = "https://discord.com/api/users/@me"

DB_FILE = "database.json"


# ================= DATABASE =================
def load_db():
    if not os.path.exists(DB_FILE):
        return {"apply": {}, "ticket": {}, "giveaway": {}, "applications": {}}

    with open(DB_FILE, "r") as f:
        return json.load(f)


def save_db(data):
    with open(DB_FILE, "w") as f:
        json.dump(data, f, indent=4)


# ================= LOGIN =================
@app.route("/login")
def login():
    return redirect(
        f"{OAUTH_URL}"
        f"?client_id={CLIENT_ID}"
        f"&redirect_uri={REDIRECT_URI}"
        f"&response_type=code"
        f"&scope=identify"
    )


@app.route("/callback")
def callback():

    code = request.args.get("code")
    if not code:
        return "No code provided"

    data = {
        "client_id": CLIENT_ID,
        "client_secret": CLIENT_SECRET,
        "grant_type": "authorization_code",
        "code": code,
        "redirect_uri": REDIRECT_URI
    }

    r = requests.post(
        TOKEN_URL,
        data=data,
        headers={"Content-Type": "application/x-www-form-urlencoded"}
    )

    token = r.json().get("access_token")

    if not token:
        return "Login failed"

    user = requests.get(
        API_BASE,
        headers={"Authorization": f"Bearer {token}"}
    ).json()

    session["user"] = {
        "id": user.get("id"),
        "username": user.get("username")
    }

    return redirect("/")


@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")


# ================= HOME =================
@app.route("/")
def home():

    if "user" not in session:
        return """
        <div style="text-align:center;margin-top:100px;font-family:Arial;">
            <h1>Discord Bot Control Panel</h1>
            <p>You are not logged in</p>

            <a href="/login">
                <button style="
                    padding:10px 20px;
                    background:#5865F2;
                    color:white;
                    border:none;
                    border-radius:8px;
                    font-size:16px;
                ">
                    Login with Discord
                </button>
            </a>
        </div>
        """

    user = session["user"]

    return f"""
<!DOCTYPE html>
<html>
<head>
<meta name="viewport" content="width=device-width, initial-scale=1.0">

<style>
body {{
    margin:0;
    font-family:Arial;
}}

.topbar {{
    background:#111;
    color:white;
    padding:15px;
    display:flex;
    justify-content:space-between;
    align-items:center;
    position:relative;
    z-index:1000;
}}

.hamburger {{
    width:30px;
    cursor:pointer;
    z-index:1100;
}}

.hamburger div {{
    height:3px;
    background:white;
    margin:5px 0;
    transition:0.4s;
}}

.sidebar {{
    position:fixed;
    left:-250px;
    top:0;
    width:250px;
    height:100%;
    background:#1c1c1c;
    color:white;
    padding-top:60px;
    transition:0.4s;
    z-index:900;
}}

.sidebar a {{
    display:block;
    padding:15px;
    color:white;
    text-decoration:none;
}}

.sidebar a:hover {{
    background:#333;
}}

.sidebar.active {{
    left:0;
}}

.hamburger.active div:nth-child(1) {{
    transform:rotate(45deg) translate(5px,5px);
}}

.hamburger.active div:nth-child(2) {{
    opacity:0;
}}

.hamburger.active div:nth-child(3) {{
    transform:rotate(-45deg) translate(6px,-6px);
}}

.content {{
    padding:20px;
    text-align:center;
}}
</style>
</head>

<body>

<div class="topbar">
    <div class="hamburger" onclick="toggleMenu(this)">
        <div></div>
        <div></div>
        <div></div>
    </div>

    <div>Bot Panel</div>

    <a href="/logout" style="color:white;">Logout</a>
</div>

<div class="sidebar" id="sidebar">
    <a href="/">Dashboard</a>
    <a href="/apply-ui">Apply System</a>
    <a href="#">Ticket System</a>
    <a href="#">Giveaway</a>
</div>

<div class="content">
    <h1>Welcome {user['username']}</h1>
    <p>User ID: {user['id']}</p>
</div>

<script>
function toggleMenu(x) {{
    x.classList.toggle("active");
    document.getElementById("sidebar").classList.toggle("active");
}}
</script>

</body>
</html>
"""


# ================= APPLY UI (FIXED + NAVBAR INCLUDED) =================
@app.route("/apply-ui")
def apply_ui():

    if "user" not in session:
        return redirect("/")

    return f"""
<!DOCTYPE html>
<html>
<head>
<meta name="viewport" content="width=device-width, initial-scale=1.0">

<style>
body {{
    margin:0;
    font-family:Arial;
    background:#f4f4f4;
}}

.topbar {{
    background:#111;
    color:white;
    padding:15px;
    display:flex;
    justify-content:space-between;
    align-items:center;
    position:relative;
    z-index:1000;
}}

.hamburger {{
    width:30px;
    cursor:pointer;
    z-index:1100;
}}

.hamburger div {{
    height:3px;
    background:white;
    margin:5px 0;
    transition:0.4s;
}}

.sidebar {{
    position:fixed;
    left:-250px;
    top:0;
    width:250px;
    height:100%;
    background:#1c1c1c;
    color:white;
    padding-top:60px;
    transition:0.4s;
    z-index:900;
}}

.sidebar a {{
    display:block;
    padding:15px;
    color:white;
    text-decoration:none;
}}

.sidebar a:hover {{
    background:#333;
}}

.sidebar.active {{
    left:0;
}}

.hamburger.active div:nth-child(1) {{
    transform:rotate(45deg) translate(5px,5px);
}}

.hamburger.active div:nth-child(2) {{
    opacity:0;
}}

.hamburger.active div:nth-child(3) {{
    transform:rotate(-45deg) translate(6px,-6px);
}}

.container {{
    display:flex;
    justify-content:center;
    align-items:center;
    min-height:100vh;
    padding:15px;
}}

.card {{
    background:white;
    width:100%;
    max-width:500px;
    padding:20px;
    border-radius:12px;
    box-shadow:0 5px 20px rgba(0,0,0,0.1);
}}

input, textarea {{
    width:100%;
    padding:12px;
    margin-top:8px;
    margin-bottom:15px;
    border:1px solid #ddd;
    border-radius:8px;
    font-size:16px;
}}

button {{
    width:100%;
    padding:12px;
    background:#5865F2;
    color:white;
    border:none;
    border-radius:8px;
    font-size:16px;
}}
</style>
</head>

<body>

<div class="topbar">
    <div class="hamburger" onclick="toggleMenu(this)">
        <div></div>
        <div></div>
        <div></div>
    </div>

    <div>Apply System</div>

    <a href="/" style="color:white;">Home</a>
</div>

<div class="sidebar" id="sidebar">
    <a href="/">Dashboard</a>
    <a href="/apply-ui">Apply System</a>
    <a href="#">Ticket System</a>
    <a href="#">Giveaway</a>
</div>

<div class="container">
    <div class="card">
        <h2>Apply System</h2>

        <form method="POST" action="/web/apply">

            <input name="guild_id" placeholder="Guild ID" required>
            <input name="category" placeholder="Category Name" required>
            <input name="label" placeholder="Label" required>
            <input name="emoji" placeholder="Emoji">

            <textarea name="questions" placeholder="Questions (comma separated)" required></textarea>

            <button type="submit">Save Apply Category</button>

        </form>
    </div>
</div>

<script>
function toggleMenu(x) {{
    x.classList.toggle("active");
    document.getElementById("sidebar").classList.toggle("active");
}}
</script>

</body>
</html>
"""


# ================= SAVE APPLY =================
@app.route("/web/apply", methods=["POST"])
def web_apply():

    guild_id = request.form["guild_id"]
    category = request.form["category"]
    label = request.form["label"]
    emoji = request.form["emoji"]
    questions = request.form["questions"].split(",")

    db = load_db()

    if guild_id not in db["apply"]:
        db["apply"][guild_id] = {}

    db["apply"][guild_id][category] = {
        "label": label,
        "emoji": emoji,
        "questions": questions
    }

    save_db(db)

    return "<h2>Saved ✔</h2><a href='/'>Go Back</a>"


# ================= APPLY API =================
@app.route("/apply/<guild_id>", methods=["GET", "POST"])
def apply(guild_id):

    db = load_db()

    if request.method == "POST":
        db["apply"][guild_id] = request.json
        save_db(db)
        return {"status": "saved"}

    return jsonify(db["apply"].get(guild_id, {}))


# ================= RUN =================
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
