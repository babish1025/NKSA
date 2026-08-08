import os, hashlib, sqlite3, uuid
from datetime import datetime
import streamlit as st

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "storage")
DB = os.path.join(BASE, "abc_app.db")
os.makedirs(DATA, exist_ok=True)

st.set_page_config(page_title="NKSA App", page_icon="💜", layout="wide", initial_sidebar_state="collapsed")

def db():
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    return con

def init_db():
    con = db()
    con.execute("""CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL, fullname TEXT NOT NULL,
        dob TEXT NOT NULL, mobile TEXT NOT NULL, email TEXT NOT NULL,
        password TEXT NOT NULL, security_question TEXT NOT NULL,
        security_answer TEXT NOT NULL, profile_photo TEXT DEFAULT ''
    )""")
    con.execute("""CREATE TABLE IF NOT EXISTS items(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL, title TEXT NOT NULL,
        description TEXT DEFAULT '', item_type TEXT NOT NULL,
        file_path TEXT DEFAULT '', file_name TEXT DEFAULT '',
        size INTEGER DEFAULT 0, favorite INTEGER DEFAULT 0,
        deleted INTEGER DEFAULT 0, created_at TEXT NOT NULL
    )""")
    con.commit(); con.close()

def h(value):
    return hashlib.sha256(value.strip().encode()).hexdigest()

def user_by_name(username):
    con=db(); row=con.execute("SELECT * FROM users WHERE username=?", (username.strip(),)).fetchone(); con.close()
    return row

def add_user(data):
    try:
        con=db()
        con.execute("""INSERT INTO users(username,fullname,dob,mobile,email,password,
        security_question,security_answer) VALUES(?,?,?,?,?,?,?,?)""",
        (data["username"],data["fullname"],data["dob"],data["mobile"],data["email"],
         h(data["password"]),data["question"],h(data["answer"])))
        con.commit(); con.close(); return True
    except sqlite3.IntegrityError: return False

def items(user_id, trash=False):
    con=db()
    row=con.execute("SELECT * FROM items WHERE user_id=? AND deleted=? ORDER BY id DESC",
                    (user_id,1 if trash else 0)).fetchall()
    con.close(); return row

def save_item(user_id,title,desc,typ,uploaded):
    ext=os.path.splitext(uploaded.name)[1] if uploaded else ""
    name=f"{uuid.uuid4().hex}{ext}"
    path=os.path.join(DATA,name)
    if uploaded:
        with open(path,"wb") as f: f.write(uploaded.getbuffer())
        size=os.path.getsize(path)
    else: size=0
    con=db()
    con.execute("""INSERT INTO items(user_id,title,description,item_type,file_path,file_name,size,created_at)
                   VALUES(?,?,?,?,?,?,?,?)""",
                (user_id,title,desc,typ,path,uploaded.name if uploaded else "",size,
                 datetime.now().strftime("%Y-%m-%d %H:%M")))
    con.commit(); con.close()

def css():
    st.markdown("""<style>
    :root{
      --p:#8b7cff;--p2:#6c5ce7;--text:#f5f5ff;--muted:#b9b8cc;
      --bg:#0b0d16;--card:#151827;--border:#2b2f46;--input:#1b1f31
    }

    .stApp{background:var(--bg)!important;color:var(--text)!important}
    .block-container{max-width:1180px;padding-top:2rem;padding-bottom:4rem}

    .stApp h1,.stApp h2,.stApp h3,.stApp h4,
    .stApp p,.stApp label,.stApp span{color:var(--text)!important}

    .welcome{font-size:30px;font-weight:800;color:#fff!important}
    .small{color:var(--muted)!important;font-size:13px}

    /* Intro slideshow */
    .slide{
      min-height:510px;border-radius:34px;padding:55px 30px;
      background:linear-gradient(135deg,#17142f 0%,#5e4ad7 55%,#8b7cff 100%);
      display:flex;align-items:center;justify-content:center;text-align:center;
      box-shadow:0 24px 60px rgba(0,0,0,.35)
    }
    .slide h1{font-size:64px!important;color:#fff!important;font-weight:900!important}
    .slide h2{font-size:25px!important;color:#fff!important}
    .slide p{font-size:18px!important;color:#f5f3ff!important}
    .slide-icon{font-size:78px!important}
    .dots{text-align:center;font-size:20px;letter-spacing:8px;color:#9b91ff!important;margin:14px}

    /* Cards */
    .card,.stat{
      background:var(--card)!important;border:1px solid var(--border)!important;
      color:var(--text)!important;border-radius:22px;
      box-shadow:0 10px 28px rgba(0,0,0,.20)
    }
    .card{padding:20px;margin:8px 0}.stat{padding:20px}
    .card *,.stat *{color:var(--text)!important}

    /* Inputs */
    input,textarea,
    div[data-baseweb="input"],
    div[data-baseweb="textarea"],
    div[data-baseweb="select"]{
      color:#fff!important;background:var(--input)!important;
      border-color:var(--border)!important
    }
    input::placeholder,textarea::placeholder{
      color:#aaa9bd!important;opacity:1!important
    }
    [data-testid="stWidgetLabel"] p,
    [data-testid="stWidgetLabel"] span{
      color:#f5f5ff!important;font-weight:650!important
    }

    /* Buttons */
    .stButton>button{
      background:#20253a!important;color:#fff!important;
      border:1px solid #383d58!important;border-radius:14px!important;
      min-height:44px!important;font-weight:700!important
    }
    .stButton>button:hover{border-color:#8b7cff!important}
    .stButton>button[kind="primary"]{
      background:linear-gradient(135deg,#6c5ce7,#8b7cff)!important;
      color:#fff!important;border-color:#8b7cff!important
    }
    .stButton>button *{color:#fff!important}

    /* Sidebar */
    section[data-testid="stSidebar"]{
      background:#111421!important;border-right:1px solid var(--border)!important
    }
    section[data-testid="stSidebar"] *{color:#f5f5ff!important}

    /* Tabs / menus */
    button[data-baseweb="tab"]{
      color:#aaa9bd!important;font-weight:700!important
    }
    button[data-baseweb="tab"][aria-selected="true"]{color:#9b91ff!important}
    [role="listbox"],[role="option"]{
      background:#191d2d!important;color:#fff!important
    }

    /* Expander / uploader / dialogs */
    [data-testid="stExpander"],details,
    [role="dialog"],[data-testid="stFileUploader"]{
      background:var(--card)!important;border:1px solid var(--border)!important
    }
    [data-testid="stExpander"] *,
    [role="dialog"] *,
    [data-testid="stFileUploader"] *{color:#f5f5ff!important}

    /* Alerts and dividers */
    [data-testid="stAlert"] p{color:inherit!important}
    hr{border-color:var(--border)!important}

    /* Profile image */
    img{border-radius:16px}

    .slide,.slide h1,.slide h2,.slide p,.slide *{color:#fff!important}
    div[data-testid="stForm"]{border:0}
    </style>""", unsafe_allow_html=True)

def intro_slideshow():
    if "intro_slide" not in st.session_state:
        st.session_state.intro_slide = 0

    slides = [
        ("💜", "NKSA", "Store Photo • Video • Files", "Your personal storage space", "Developed by Babish"),
        ("📸", "Save Everything", "Photos • Videos • Documents", "Keep your important memories and files organized locally.", ""),
        ("🔐", "Private & Simple", "Your Personal Storage", "Create an account, organize files, add notes and find them quickly.", ""),
    ]

    icon, title, subtitle, text, footer = slides[st.session_state.intro_slide]

    st.markdown(f"""<div class="slide">
        <div>
            <div class="slide-icon">{icon}</div>
            <h1>{title}</h1>
            <h2>{subtitle}</h2>
            <p>{text}</p>
            {f'<div class="abc-dev">{footer}</div>' if footer else ''}
        </div>
    </div>""", unsafe_allow_html=True)

    dots = ["●" if i == st.session_state.intro_slide else "○" for i in range(len(slides))]
    st.markdown(f'<div class="dots">{" ".join(dots)}</div>', unsafe_allow_html=True)

    c1, c2, c3 = st.columns([1, 1, 1])
    if st.session_state.intro_slide > 0:
        if c1.button("← Back", use_container_width=True):
            st.session_state.intro_slide -= 1
            st.rerun()
    else:
        c1.write("")

    if st.session_state.intro_slide < len(slides)-1:
        if c3.button("Next →", type="primary", use_container_width=True):
            st.session_state.intro_slide += 1
            st.rerun()
    else:
        if c3.button("Get Started →", type="primary", use_container_width=True):
            st.session_state.intro_done = True
            st.rerun()

    if st.session_state.intro_slide < len(slides)-1:
        if c2.button("Skip", use_container_width=True):
            st.session_state.intro_done = True
            st.rerun()

def auth():
    st.markdown("## Welcome to NKSA App")
    tabs=st.tabs(["🔐 Login","✨ Create Account","🔑 Forgot Password"])
    with tabs[0]:
        with st.form("login"):
            u=st.text_input("Username"); p=st.text_input("Password",type="password")
            if st.form_submit_button("Login",use_container_width=True):
                row=user_by_name(u)
                if row and row["password"]==h(p):
                    st.session_state.user=dict(row); st.rerun()
                else: st.error("Invalid username or password.")
    with tabs[1]:
        with st.form("register"):
            c1,c2=st.columns(2)
            username=c1.text_input("Username"); fullname=c2.text_input("Full Name")
            dob=c1.text_input("Date of Birth (DD/MM/YYYY)"); mobile=c2.text_input("Mobile Number")
            email=c1.text_input("Email"); password=c2.text_input("Password",type="password")
            confirm=c1.text_input("Confirm Password",type="password")
            questions=["What is your favorite color?","What was your childhood nickname?",
                       "What is your favorite food?","What is your favorite place?"]
            question=c2.selectbox("Security Question",questions)
            answer=st.text_input("Security Answer")
            if st.form_submit_button("Create Account",use_container_width=True):
                if not all([username,fullname,dob,mobile,email,password,answer]):
                    st.warning("Please fill all required fields.")
                elif password!=confirm: st.error("Passwords do not match.")
                elif add_user({"username":username,"fullname":fullname,"dob":dob,"mobile":mobile,
                               "email":email,"password":password,"question":question,"answer":answer}):
                    st.success("Account created successfully. You can now login.")
                else: st.error("Username already exists.")
    with tabs[2]:
        with st.form("forgot"):
            u=st.text_input("Username")
            if u:
                row=user_by_name(u)
                if row: st.info(f"Security question: {row['security_question']}")
            ans=st.text_input("Security Answer")
            dob=st.text_input("Date of Birth")
            new=st.text_input("New Password",type="password")
            if st.form_submit_button("Reset Password",use_container_width=True):
                row=user_by_name(u)
                if row and row["security_answer"]==h(ans) and row["dob"]==dob:
                    con=db(); con.execute("UPDATE users SET password=? WHERE id=?",(h(new),row["id"])); con.commit(); con.close()
                    st.success("Password reset successfully.")
                else: st.error("Security answer or date of birth is incorrect.")

def dashboard():
    user=st.session_state.user
    st.sidebar.title("NKSA App")
    page=st.sidebar.radio("Navigation",["🏠 Home","📁 Files","⭐ Favorites","🗑️ Trash","⚙️ Profile"])
    if st.sidebar.button("Log out"):
        st.session_state.pop("user",None); st.rerun()

    if page=="🏠 Home": home(user)
    elif page=="📁 Files": library(user,False)
    elif page=="⭐ Favorites": favorites(user)
    elif page=="🗑️ Trash": library(user,True)
    else: profile(user)


def home(user):
    photo = user.get("profile_photo", "")
    welcome_left, welcome_right = st.columns([1, 6])

    with welcome_left:
        if photo and os.path.exists(photo):
            st.image(photo, width=100)
        else:
            initial = user["username"][:1].upper()
            st.markdown(
                '<div style="width:100px;height:100px;border-radius:50%;'
                'background:linear-gradient(135deg,#6c5ce7,#8b7cff);'
                'color:white;display:flex;align-items:center;justify-content:center;'
                'font-size:42px;font-weight:900;">' + initial + '</div>',
                unsafe_allow_html=True
            )

    with welcome_right:
        st.markdown(
            f'<div class="welcome" style="padding-top:18px;">'
            f'Welcome, {user["username"]}! 👋</div>',
            unsafe_allow_html=True
        )
        st.caption("Your personal NKSA storage")

    st.divider()
    all_items=items(user["id"])
    photos=sum(x["item_type"]=="photo" for x in all_items)
    videos=sum(x["item_type"]=="video" for x in all_items)
    files=sum(x["item_type"]=="file" for x in all_items)
    notes=sum(x["item_type"]=="note" for x in all_items)
    st.markdown(f'<div class="welcome">Welcome, {user["username"]}! 👋</div><p class="small">Your personal storage space</p>',unsafe_allow_html=True)
    st.divider()
    a,b,c,d=st.columns(4)
    for col,icon,n,label in [(a,"📷",photos,"Photos"),(b,"🎥",videos,"Videos"),(c,"📄",files,"Files"),(d,"📝",notes,"Notes")]:
        col.markdown(f'<div class="stat"><h2>{icon} {n}</h2><div class="small">{label}</div></div>',unsafe_allow_html=True)
    st.markdown("### Add to NKSA")
    add_form(user)
    st.markdown("### Recently Added")
    show_items(all_items[:8])

def add_form(user):
    with st.expander("➕ Add Photo / Video / File / Note",expanded=True):
        typ=st.selectbox("Type",["Photo","Video","File","Note"])
        title=st.text_input("Title")
        desc=st.text_area("Text / Description")
        uploaded=None
        if typ!="Note":
            accept={"Photo":["jpg","jpeg","png","webp"],"Video":["mp4","mov","mkv"],"File":None}[typ]
            uploaded=st.file_uploader("Choose file",type=accept)
        if st.button("Save to NKSA",type="primary"):
            if not title: st.warning("Enter a title.")
            elif typ!="Note" and not uploaded: st.warning("Choose a file.")
            else:
                save_item(user["id"],title,desc,typ.lower(),uploaded)
                st.success("Saved locally."); st.rerun()

def show_items(rows):
    if not rows:
        st.info("📂 Your storage is empty. Add your first item above.")
        return
    for x in rows:
        with st.container():
            st.markdown(f'<div class="card"><b>{x["title"]}</b><br><span class="small">{x["item_type"].upper()} • {x["created_at"]}</span><br>{x["description"]}</div>',unsafe_allow_html=True)
            if x["file_path"] and os.path.exists(x["file_path"]):
                if x["item_type"]=="photo": st.image(x["file_path"],width=300)
                elif x["item_type"]=="video": st.video(x["file_path"])
                else:
                    with open(x["file_path"],"rb") as f: st.download_button("⬇️ Download",f,x["file_name"])
            c1,c2=st.columns(2)
            if c1.button("⭐ Favorite" if not x["favorite"] else "★ Unfavorite",key=f"fav{x['id']}"):
                con=db(); con.execute("UPDATE items SET favorite=NOT favorite WHERE id=?",(x["id"],)); con.commit(); con.close(); st.rerun()
            if c2.button("🗑️ Move to Trash",key=f"del{x['id']}"):
                con=db(); con.execute("UPDATE items SET deleted=1 WHERE id=?",(x["id"],)); con.commit(); con.close(); st.rerun()

def library(user,trash):
    st.title("🗑️ Trash" if trash else "📁 Files")
    q=st.text_input("🔎 Search your storage")
    rows=items(user["id"],trash)
    if q: rows=[x for x in rows if q.lower() in (x["title"]+" "+x["description"]).lower()]
    show_items(rows)

def favorites(user):
    st.title("⭐ Favorites")
    rows=[x for x in items(user["id"]) if x["favorite"]]
    show_items(rows)

def profile(user):
    st.title("⚙️ Profile Settings")
    st.markdown(f"### {user['fullname']}")
    st.write(f"**Username:** {user['username']}")
    st.write(f"**Email:** {user['email']}")
    st.write(f"**Mobile:** {user['mobile']}")
    st.write(f"**Date of Birth:** {user['dob']}")
    photo=st.file_uploader("Add / Change Profile Photo",type=["jpg","jpeg","png","webp"])
    if photo and st.button("Save Profile Photo"):
        name=f"profile_{user['id']}_{uuid.uuid4().hex}.png"; path=os.path.join(DATA,name)
        with open(path,"wb") as f:f.write(photo.getbuffer())
        con=db(); con.execute("UPDATE users SET profile_photo=? WHERE id=?",(path,user["id"])); con.commit(); con.close()
        st.session_state.user=dict(user_by_name(user["username"])); st.success("Profile photo updated."); st.rerun()
    if user["profile_photo"] and os.path.exists(user["profile_photo"]):
        st.image(user["profile_photo"],width=160)

init_db(); css()

if "intro_done" not in st.session_state:
    st.session_state.intro_done = False

if "user" not in st.session_state:
    if not st.session_state.intro_done:
        intro_slideshow()
    else:
        auth()
else:
    dashboard()
