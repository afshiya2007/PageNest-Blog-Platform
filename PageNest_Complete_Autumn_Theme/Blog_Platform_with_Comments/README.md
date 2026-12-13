# Blog Platform with Comments

A small full-stack blogging website built as a student internship project using **Python Flask, MySQL, HTML, CSS and JavaScript**. It includes account registration, login, blog post management, comments and REST API routes.

## Features
- Register and log in using username/email and password (passwords are hashed).
- Browse all blog posts and open an individual post.
- Logged-in users can create, edit and delete their own posts.
- Logged-in users can comment on posts and delete their own comments.
- My Posts and My Comments pages.
- REST API endpoints for posts and comments.
- Responsive layout for mobile and desktop.
- MySQL support, with SQLite fallback for a quick local test.

## 1. Requirements
- Python 3.10 or newer
- MySQL Server 8.0 (optional if you use the default SQLite database)
- VS Code or another code editor

## 2. Open the project folder
Extract the ZIP. Open the `Blog_Platform_with_Comments` folder in VS Code. In PowerShell, move into that folder:

```powershell
cd "$HOME\Downloads\Blog_Platform_with_Comments"
```

## 3. Create a virtual environment and install packages

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

If PowerShell blocks activation, use the environment's Python directly:

```powershell
.\venv\Scripts\python.exe -m pip install -r requirements.txt
```

## 4. Run quickly with SQLite
No MySQL setup is needed for the first test. Do not create a `.env` file yet. Run:

```powershell
python app.py
```

Open **http://127.0.0.1:5000**. The SQLite database is created automatically.

## 5. Use MySQL (recommended for the internship requirement)
Open MySQL Command Line Client and run:

```sql
CREATE DATABASE blog_platform_db;
```

Copy `.env.example` to a new file named `.env`. Update `DATABASE_URL` with your actual MySQL username and password. Example:

```text
DATABASE_URL=mysql+pymysql://root:YOUR_PASSWORD@localhost/blog_platform_db
SECRET_KEY=make-this-a-long-random-value
```

Stop the Flask server with `Ctrl + C`, then start it again:

```powershell
python app.py
```

Flask automatically creates the tables when the application starts. Never upload `.env` or your real database password to GitHub.

## 6. Test the project
1. Open the home page and choose **Create account**.
2. Register a test account.
3. Click **Write a post**, add a title and content, and publish.
4. Open the post and add a comment.
5. Visit **My Posts** and test Edit/Delete on your own post.
6. Visit **My Comments** and test deleting your comment.
7. Register a second test account in another browser/private window to check that one user cannot edit another user's post.

## REST API routes
| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/posts` | List all posts |
| POST | `/api/posts` | Create a post (login required; JSON) |
| GET | `/api/posts/<id>` | Get one post and its comments |
| PUT | `/api/posts/<id>` | Update your own post (login required; JSON) |
| DELETE | `/api/posts/<id>` | Delete your own post (login required) |
| GET | `/api/posts/<id>/comments` | List comments |
| POST | `/api/posts/<id>/comments` | Add a comment (login required; JSON) |

Example JSON for creating a post (send while authenticated):

```json
{
  "title": "My first blog",
  "content": "This is my first post on the platform."
}
```

## Project structure

```text
Blog_Platform_with_Comments/
├── app.py
├── requirements.txt
├── .env.example
├── .gitignore
├── schema.sql
├── README.md
├── templates/
│   ├── base.html
│   ├── index.html
│   ├── login.html
│   ├── register.html
│   ├── post_form.html
│   ├── post_detail.html
│   ├── my_posts.html
│   ├── my_comments.html
│   └── error.html
└── static/
    ├── css/style.css
    └── js/main.js
```

## GitHub submission
1. Create a new public GitHub repository named `blog-platform-with-comments`.
2. Upload the contents of this project folder (not the ZIP itself).
3. Keep `README.md`, `requirements.txt`, templates and static files in the repository.
4. Do **not** upload `.env`, `venv`, or a database file.
5. Copy the repository URL and paste it into the Thiranex task submission page.

## Student project note
This is a learning project. Before public deployment, set a strong secret key, use HTTPS, add CSRF protection and review production database settings. The development server is for local testing only.
