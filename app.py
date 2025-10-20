from fastapi import FastAPI, Form, Request, UploadFile, File
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.exceptions import RequestValidationError
from supabase import create_client
from dotenv import load_dotenv
import os
from PIL import Image
from starlette.exceptions import HTTPException as StarletteHTTPException

load_dotenv()

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_SERVICE_KEY = os.getenv("SUPABASE_SERVICE_KEY")

if not SUPABASE_URL or not SUPABASE_SERVICE_KEY:
    raise RuntimeError("Please set SUPABASE_URL and SUPABASE_SERVICE_KEY in .env")

supabase = create_client(SUPABASE_URL, SUPABASE_SERVICE_KEY)
app = FastAPI()

UPLOAD_DIR = "static/uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)
app.mount("/static", StaticFiles(directory="static"), name="static")

# ----------------- UTILS -----------------
def is_authenticated(email: str):
    res = supabase.table("users").select("*").eq("email", email).execute()
    return bool(res.data)

# ----------------- HOME -----------------
@app.get("/", response_class=HTMLResponse)
def home():
    return """
    <html>
    <head>
    <title>Imager</title>
    <script src="https://cdn.tailwindcss.com"></script>
</head>
<body class="bg-gray-100 min-h-screen flex flex-col items-center justify-center gap-6">
    <h1 class="text-4xl font-bold">Welcome to Imager!</h1>

    <div class="flex gap-4">
        <a href='/signup' class="px-6 py-3 bg-green-500 text-white rounded hover:bg-green-600">Signup</a>
        <a href='/login' class="px-6 py-3 bg-blue-500 text-white rounded hover:bg-blue-600">Login</a>
    </div>

    <!-- Trusted By Section -->
    <div class="mt-6 text-center">
        <h3 class="text-lg font-semibold mb-3">Trusted By</h3>
        <div class="flex justify-center items-center gap-6 flex-wrap">
            <!-- NEWSFLASH -->
            <a href="https://sites.google.com/view/newsflashbyadvitechandtravel/" target="_blank" class="hover:scale-105 transition-transform">
                <img src="https://i.postimg.cc/Vk5n3MM2/image.png" alt="Newsflash Logo" class="h-12 object-contain">
            </a>
            <!-- ADVITECHANDTRAVEL -->
            <a href="https://www.advitechandtravel.com" target="_blank" class="hover:scale-105 transition-transform">
                <img src="https://i.postimg.cc/wB8M0skc/image.png" alt="AdviTech and Travel Logo" class="h-12 object-contain">
            </a>
        </div>
    </div>
</body>
    """

# ----------------- SIGNUP -----------------
@app.get("/signup", response_class=HTMLResponse)
def signup_form():
    return """
    <html>
    <head>
        <title>Signup</title>
        <script src="https://cdn.tailwindcss.com"></script>
    </head>
    <body class="bg-gray-100 min-h-screen flex items-center justify-center">
        <div class="bg-white p-8 rounded shadow-md w-full max-w-md">
            <h2 class="text-2xl font-bold mb-6 text-center">Signup into imager</h2>
            <form action="/signup" method="post" class="space-y-4">
                <input type="email" name="email" placeholder="Email" class="w-full p-3 border rounded" required>
                <input type="password" name="password" placeholder="Password" class="w-full p-3 border rounded" required>
                <button type="submit" class="w-full bg-green-500 text-white p-3 rounded hover:bg-green-600">Signup</button>
            </form>
            <p class="mt-4 text-center">Already have an account? <a href="/login" class="text-blue-500">Login</a></p>
        </div>
    </body>
    </html>
    """

@app.post("/signup", response_class=HTMLResponse)
def signup_submit(email: str = Form(...), password: str = Form(...)):
    existing = supabase.table("users").select("*").eq("email", email).execute()
    if existing.data:
        return HTMLResponse("<h3 class='text-red-500 text-center mt-10'>User already exists. Try <a href='/login'>login</a>.</h3>")
    supabase.table("users").insert({"email": email, "password_hash": password}).execute()
    return RedirectResponse(url="/login", status_code=303)

# ----------------- LOGIN -----------------
@app.get("/login", response_class=HTMLResponse)
def login_form():
    return """
    <html>
    <head>
        <title>Login into imager</title>
        <script src="https://cdn.tailwindcss.com"></script>
    </head>
    <body class="bg-gray-100 min-h-screen flex items-center justify-center">
        <div class="bg-white p-8 rounded shadow-md w-full max-w-md">
            <h2 class="text-2xl font-bold mb-6 text-center">Login</h2>
            <form action="/login" method="post" class="space-y-4">
                <input type="email" name="email" placeholder="Email" class="w-full p-3 border rounded" required>
                <input type="password" name="password" placeholder="Password" class="w-full p-3 border rounded" required>
                <button type="submit" class="w-full bg-blue-500 text-white p-3 rounded hover:bg-blue-600">Login</button>
            </form>
            <p class="mt-4 text-center">Don't have an account? <a href="/signup" class="text-green-500">Signup</a></p>
        </div>
    </body>
    </html>
    """

@app.post("/login", response_class=HTMLResponse)
def login_submit(email: str = Form(...), password: str = Form(...)):
    res = supabase.table("users").select("*").eq("email", email).eq("password_hash", password).execute()
    if not res.data:
        return HTMLResponse("<h3 class='text-red-500 text-center mt-10'>Invalid credentials. Try again.</h3>")
    return RedirectResponse(url=f"/dashboard?user={email}", status_code=303)

# ----------------- DASHBOARD -----------------
@app.get("/dashboard", response_class=HTMLResponse)
def dashboard(user: str = None):
    if not user or not is_authenticated(user):
        return HTMLResponse("""
        <!doctype html>
        <html lang="en">
        <head>
          <meta charset="utf-8" />
          <meta name="viewport" content="width=device-width, initial-scale=1.0">
          <title>403 - Forbidden</title>
          <script src="https://cdn.tailwindcss.com"></script>
        </head>
        <body class="bg-gray-900 text-gray-100 min-h-screen flex items-center justify-center p-4">
          <div class="w-full max-w-lg text-center p-8 md:p-12 bg-gray-800 rounded-xl shadow-2xl border border-gray-700 space-y-6">
            <div class="text-7xl md:text-9xl font-extrabold text-indigo-500 tracking-wider">403</div>
            <h1 class="text-3xl md:text-4xl font-bold text-teal-400">Access Denied (403 Forbidden)</h1>
            <p class="text-gray-400 text-lg">You must login to access this page.</p>
            <p class="text-sm text-gray-500 pt-4"><a href="/login" class="text-blue-500 underline">Login here</a></p>
          </div>
        </body>
        </html>
        """, status_code=403)

    return f"""
    <html>
    <head>
        <title>Dashboard</title>
        <script src="https://cdn.tailwindcss.com"></script>
    </head>
    <body class="bg-gray-100 min-h-screen flex flex-col items-center justify-center">
        <h2 class="text-3xl font-bold mb-6">Welcome, {user}</h2>
        <div class="flex flex-col gap-4 w-64">
            <a href="/resize?user={user}" class="px-6 py-3 bg-blue-500 text-white rounded hover:bg-blue-600 text-center">Resize Photo</a>
            <a href="/" class="px-6 py-3 bg-red-500 text-white rounded hover:bg-red-600 text-center">Logout</a>
        </div>
    </body>
    </html>
    """

# ----------------- RESIZE -----------------
@app.get("/resize", response_class=HTMLResponse)
def resize_form(user: str = None):
    if not user or not is_authenticated(user):
        return HTMLResponse("403 Forbidden", status_code=403)

    return f"""
    <html>
    <head>
        <title>Resize Photo</title>
        <script src="https://cdn.tailwindcss.com"></script>
    </head>
    <body class="bg-gray-100 min-h-screen flex flex-col items-center justify-center">
        <h2 class="text-3xl font-bold mb-6">Resize Photo</h2>
        <form action="/resize" method="post" enctype="multipart/form-data" class="flex flex-col gap-4 w-80">
            <input type="file" name="file" accept="image/*" class="p-2 border rounded" required>
            <input type="number" name="width" placeholder="Width in px" class="p-2 border rounded" required>
            <input type="number" name="height" placeholder="Height in px" class="p-2 border rounded" required>
            <input type="hidden" name="user" value="{user}">
            <button type="submit" class="bg-green-500 text-white p-3 rounded hover:bg-green-600">Resize Photo</button>
        </form>
        <a href="/dashboard?user={user}" class="mt-4 text-blue-500 underline">Back to Dashboard</a>
    </body>
    </html>
    """

@app.post("/resize", response_class=HTMLResponse)
async def resize_submit(file: UploadFile = File(...), width: int = Form(...), height: int = Form(...), user: str = Form(...)):
    if not user or not is_authenticated(user):
        return HTMLResponse("403 Forbidden", status_code=403)

    file_path = os.path.join(UPLOAD_DIR, file.filename)
    content = await file.read()
    with open(file_path, "wb") as f:
        f.write(content)

    img = Image.open(file_path)
    img = img.resize((width, height))
    img.save(file_path)

    return f"""
    <html>
<head>
    <title>Photo Resized</title>
    <script src="https://cdn.tailwindcss.com"></script>
</head>
<body class="bg-gray-100 min-h-screen flex flex-col items-center justify-center gap-4">
    <h2 class="text-3xl font-bold mb-6">Photo Resized!</h2>
    
    <!-- Display the resized image -->
    <img src="/static/uploads/{file.filename}" alt="Resized Photo" class="max-w-full rounded mb-4"/>
    
    <!-- Buttons -->
    <div class="flex gap-4">
        <!-- Back to Dashboard -->
        <a href="/dashboard?user={user}" class="px-6 py-3 bg-blue-500 text-white rounded hover:bg-blue-600">
            Back to Dashboard
        </a>

        <!-- Download Button -->
        <a href="/static/uploads/{file.filename}" download class="px-6 py-3 bg-green-500 text-white rounded hover:bg-green-600">
            Download Image
        </a>
    </div>
</body>
</html>
    """