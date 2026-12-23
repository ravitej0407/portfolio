# RG RAVITEJ — Portfolio (`RaviTejCodeSphere`)

**B.Tech CSE Student | AI & ML Enthusiast**  
B.Tech Computer Science & Engineering (AIML) — **2nd Year**, **RV University, Bengaluru**

Full-stack portfolio built with a **React 18 frontend** (no Node.js required; falls back gracefully to static `data.js` on GitHub Pages), a **FastAPI** backend, a **MySQL** database, and automatic **Gmail SMTP email forwarding** for contact form messages.

---

## Featured Projects (Pinned Repositories)

1. **[Spam Email Detector](https://github.com/ravitej0407/spam-email-detector)** — Machine learning project for identifying and classifying spam emails using NLP preprocessing and supervised classification models.
2. **[Zepto E-commerce Clone](https://github.com/ravitej0407/zepto-clone)** — E-commerce clone repository structured with frontend, backend, and database directories. See the repository for current implementation details.
3. **[Restaurant Website Clone](https://github.com/ravitej0407/Restaurant-website-clone-fronted-)** ([Live Demo](https://ravitej0407.github.io/Restaurant-website-clone-fronted-/)) — Modern, responsive restaurant frontend focused on clean layout hierarchy and visual appeal.
4. **[Hydraulic System Health](https://github.com/ravitej0407/Hydraulic-System-Health)** — Predictive analytics and machine learning project exploring condition monitoring and health assessment for hydraulic systems.
5. **[QR Code Generator](https://github.com/ravitej0407/QR-code-generator)** — Practical utility repository for generating QR codes from user input.

---

## Skills & Competencies

- **Programming:** Python *(Core)*, C, C++, JavaScript *(Working Knowledge)*
- **Web Development:** HTML5, CSS3 *(Core)*, JavaScript, React *(Working Knowledge)*
- **AI & ML:** Machine Learning *(Working Knowledge)*, TF-IDF *(Project Experience)*
- **Data:** SQL, DBMS, NumPy, Pandas *(Working Knowledge)*
- **Tools:** Git, GitHub, FastAPI *(Working Knowledge)*, Streamlit *(Project Experience)*
- **Other Foundations:** Data Structures, IoT *(Working Knowledge)*

---

## Prerequisites

- **Python 3.11+**
- **MySQL Server 8.0+ / 9.x** (running locally on port `3306`)
- **MySQL Workbench** *(optional, helpful for inspecting tables)*
- **Gmail App Password** *(required only for forwarding contact messages to your Gmail inbox)*

> **No Node.js required:** The React 18 frontend runs via CDN and is served directly by FastAPI at `http://127.0.0.1:8000` (or statically on GitHub Pages using `data.js`).

---

## Complete Step-by-Step Guide to Run This Project

### Step 1: Open the Project Folder
In PowerShell / Terminal:
```powershell
cd C:\Users\ravit\OneDrive\Documents\portfolio
```
*(If cloning fresh on a new computer: `git clone https://github.com/ravitej0407/portfolio.git` and `cd portfolio`.)*

### Step 2: Install Python Dependencies
```powershell
python -m pip install -r backend/requirements.txt
```

### Step 3: Create and Configure `.env`
Copy the template file **`.env.example`** to **`.env`**:
```powershell
Copy-Item .env.example .env
```
Open **`.env`** (never `.env.example`) and fill in your credentials:

| Variable | Description | Example / Notes |
| --- | --- | --- |
| `MYSQL_HOST` | MySQL host | `127.0.0.1` |
| `MYSQL_PORT` | MySQL port | `3306` |
| `MYSQL_USER` | MySQL username | `root` |
| `MYSQL_PASSWORD` | Your local MySQL password | *(private — keep only in `.env`)* |
| `MYSQL_DATABASE` | Database name | `portfolio_db` |
| `ADMIN_API_KEY` | Secret key for `/api/admin/*` endpoints | Long random string |
| `IP_HASH_SALT` | Salt for hashing visitor IPs | Random string |
| `CORS_ORIGINS` | Allowed frontend origins | `http://127.0.0.1:8000,http://localhost:8000,https://ravitej0407.github.io` |
| `RATE_LIMIT_MAX_REQUESTS` | Max contact posts per IP per window | `5` |
| `RATE_LIMIT_WINDOW_SECONDS` | Rate-limit window length (seconds) | `60` |
| `SMTP_ENABLED` | Enable/disable email forwarding | `true` |
| `SMTP_HOST` | SMTP server | `smtp.gmail.com` |
| `SMTP_PORT` | SMTP port (`587` STARTTLS / `465` SSL) | `587` |
| `SMTP_USER` | Gmail sender account | `ravitej0407@gmail.com` |
| `SMTP_PASSWORD` | **16-character Google App Password** | Spaces are stripped automatically |
| `CONTACT_NOTIFY_EMAIL` | Inbox receiving contact messages | `ravitej0407@gmail.com` |

> **Why keep `.env.example`?**  
> `.env` contains your real secrets and is ignored by `.gitignore` so it is **never** uploaded to GitHub. `.env.example` contains only safe placeholder values and **is** committed to Git, so you (or anyone else) can set up the project on a new machine without guessing which environment variables are needed. **Never put real passwords in `.env.example`.**

#### How to Get a Gmail App Password (for email forwarding)
1. Enable **2-Step Verification** on your Google account.
2. Go to https://myaccount.google.com/apppasswords.
3. Generate a password (e.g., name it `Portfolio Backend`).
4. Paste the 16-character code into `SMTP_PASSWORD` inside **`.env`**. *(Do not use your normal Gmail login password.)*

### Step 4: Initialize the MySQL Database & Seed Data
Make sure MySQL Server is running, then run:
```powershell
python -m backend.seed
```
This automatically creates `portfolio_db`, all **9 normalized tables**, and inserts your profile, education, skills, 5 featured projects, and social links. It is **idempotent** (safe to re-run anytime).

*(Optional: you can also open `backend/schema.sql` in **MySQL Workbench** to inspect or execute the DDL directly.)*

### Step 5: Start the FastAPI Server
```powershell
python -m uvicorn backend.main:app --reload
```
Keep that terminal open while using the site. Press `Ctrl + C` to stop the server.

### Step 6: Open & Verify Everything
1. **Portfolio Website:** http://127.0.0.1:8000
2. **Health Check:** http://127.0.0.1:8000/api/health  
   Confirm you see:
   ```json
   {
     "status": "ok",
     "database": "connected",
     "email": "configured",
     "notify_email": "ravitej0407@gmail.com",
     "error": null
   }
   ```
3. **Interactive API Docs (Swagger UI):** http://127.0.0.1:8000/docs
4. **Test Contact Form + Email Forwarding:**
   - Submit a message (at least 10 characters) on http://127.0.0.1:8000.
   - Confirm you receive the email at `ravitej0407@gmail.com` (hitting **Reply** responds directly to the sender).
   - Confirm the row is saved in MySQL Workbench:
     ```sql
     USE portfolio_db;
     SELECT id, name, email, status, email_sent, email_error, emailed_at, created_at
     FROM contact_messages
     ORDER BY created_at DESC;
     ```
5. **Test Protected Admin Endpoints** *(in Swagger UI at `/docs`, pass your `ADMIN_API_KEY` from `.env` in the `X-Admin-Key` header)*:
   - `GET /api/admin/stats` — total views, today's views, unread messages, and top-clicked projects.
   - `GET /api/admin/messages` — list/filter contact messages.
   - `POST /api/admin/test-email` — send a test email to confirm SMTP works.
   - `POST /api/admin/messages/{id}/resend-email` — resend any saved message.
6. **Run Automated Tests:**
   ```powershell
   python -m pytest backend/test_api.py -v
   ```

---

## Troubleshooting

- **`uvicorn` or `pytest` blocked by Windows Application Control:** Always run them with `python -m uvicorn ...` and `python -m pytest ...`.
- **MySQL connection timeout / refused:** Verify **MySQL Server** is running and that `MYSQL_HOST`, `MYSQL_PORT`, `MYSQL_USER`, and `MYSQL_PASSWORD` in `.env` match your local setup.
- **Emails not arriving (`SMTPAuthenticationError`):** Ensure you used a 16-character **Google App Password** (not your regular Gmail password) and restarted Uvicorn after editing `.env`. Check `email_error` in `contact_messages` to see the exact reason.
- **Static / GitHub Pages mode:** If [index.html](index.html) is hosted without a backend, it automatically falls back to [data.js](data.js). If you deploy FastAPI to a cloud host later, set `apiBaseUrl` in [data.js](data.js) to your backend URL (e.g., `"https://your-api.example.com"`).

---

## Backend & Database Overview

### MySQL Tables (`backend/schema.sql`)
1. `site_profile` — Brand, hero, and About Me content (single row)
2. `education_entries` — Academic and self-driven learning timeline
3. `skill_categories` & `skills` — Normalized skill groups (`FOREIGN KEY ... ON DELETE CASCADE`)
4. `projects` & `project_tags` — Featured repositories, tags, and atomic `click_count`
5. `social_links` — Social profile links
6. `contact_messages` — Validated messages, status (`new`, `read`, `replied`, `archived`), email delivery tracking (`email_sent`, `email_error`, `emailed_at`), and salted SHA-256 IP hash
7. `page_views` — Privacy-friendly visit analytics

### API Endpoints
- **Public:** `GET /api/health`, `GET /api/portfolio`, `GET /api/projects`, `GET /api/projects/{slug}`, `POST /api/projects/{slug}/click`, `GET /api/skills`, `GET /api/education`, `GET /api/socials`, `POST /api/contact`, `POST /api/analytics/view`
- **Admin (`X-Admin-Key` header):** `GET /api/admin/stats`, `GET /api/admin/messages`, `PATCH /api/admin/messages/{id}`, `DELETE /api/admin/messages/{id}`, `POST /api/admin/messages/{id}/resend-email`, `POST /api/admin/test-email`, `POST /api/admin/projects`, `PUT /api/admin/projects/{slug}`, `DELETE /api/admin/projects/{slug}`, `POST /api/admin/skills`, `DELETE /api/admin/skills/{id}`

---

## Project Structure

```text
portfolio/
├── index.html              # React 18 frontend (API hydration + static fallback)
├── styles.css              # Dark cyan glassmorphism design system
├── data.js                 # Static fallback & API endpoint config
├── profile-pic.jpeg        # Profile portrait
├── .env                    # Your local secrets (git-ignored — do NOT commit)
├── .env.example            # Safe template committed to Git (keep this!)
├── .gitignore
├── backend/
│   ├── __init__.py
│   ├── config.py           # Environment settings loader
│   ├── database.py         # PyMySQL connection helpers & schema runner
│   ├── mailer.py           # Gmail SMTP email notification sender
│   ├── schema.sql          # Normalized MySQL 8+/9+ DDL
│   ├── schemas.py          # Pydantic v2 validation schemas
│   ├── security.py         # Admin API key, IP hashing & rate limiter
│   ├── seed.py             # Idempotent DB seeder
│   ├── main.py             # FastAPI routes + static frontend server
│   ├── requirements.txt    # Python dependencies
│   └── test_api.py         # Automated pytest suite
└── README.md
```

---

## Connect

- **GitHub:** [github.com/ravitej0407](https://github.com/ravitej0407)
- **LinkedIn:** [linkedin.com/in/ravi-tej-6a62bb36b](https://www.linkedin.com/in/ravi-tej-6a62bb36b/)
- **Email:** [ravitej0407@gmail.com](mailto:ravitej0407@gmail.com)
