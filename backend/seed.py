"""Idempotent database initializer & seeder for RaviTejCodeSphere.

Run from the portfolio root folder:
    python -m backend.seed
"""

from __future__ import annotations

import json

from backend.database import apply_schema, get_connection

SITE_PROFILE = {
    "id": 1,
    "brand_name": "RG RAVITEJ",
    "brand_handle": "RaviTejCodeSphere",
    "logo_short": "RG",
    "copyright_year": 2026,
    "hero_greeting": "Hello, I'm",
    "hero_name": "RG RAVITEJ",
    "hero_main_title": "B.Tech CSE Student | AI & ML Enthusiast",
    "hero_tagline": (
        "Second-year B.Tech CSE (AIML) student at RV University, Bengaluru — building "
        "practical software with Python, Machine Learning, SQL, and modern web technologies."
    ),
    "typing_phrases": [
        "B.Tech CSE Student | AI & ML Enthusiast",
        "Python & Software Developer",
        "Predictive Analytics & ML Builder",
        "Web Developer (React & FastAPI)",
    ],
    "availability": "Available for Internship & Freelancing",
    "profile_image": "./profile-pic.jpeg",
    "profile_alt": "Portrait of RG RAVITEJ",
    "profile_badge": "CSE (AIML) • RV University",
    "about_eyebrow": "About Me",
    "about_title": "Turning ideas into practical AI, ML, and software solutions",
    "about_paragraphs": [
        (
            "I am RG RAVITEJ, a second-year B.Tech Computer Science and Engineering student "
            "specializing in Artificial Intelligence and Machine Learning at RV University, Bengaluru."
        ),
        (
            "I am driven by a strong interest in developing practical, reliable software using "
            "Python, Machine Learning, SQL, and modern web technologies. My project portfolio spans "
            "spam email classification, predictive analytics for hydraulic system health, an "
            "e-commerce clone, and interactive web applications."
        ),
        (
            "Alongside coursework, I continuously sharpen my programming fundamentals, analytical "
            "thinking, and problem-solving skills while exploring emerging technologies across AI "
            "engineering, React frontends, and FastAPI backends."
        ),
    ],
    "about_highlights": [
        {
            "icon": "fa-solid fa-brain",
            "title": "AI & ML Applications",
            "text": "Hands-on project work applying supervised learning, text classification, and predictive analytics with Python and Streamlit.",
        },
        {
            "icon": "fa-solid fa-code",
            "title": "Software & Web Development",
            "text": "Building responsive interfaces and practical software workflows using HTML5, CSS3, JavaScript, and React.",
        },
        {
            "icon": "fa-solid fa-database",
            "title": "Data & Core Foundations",
            "text": "Grounded in Python, C/C++, SQL, DBMS, and Data Structures with an emphasis on clear analytical thinking.",
        },
    ],
    "about_meta": [
        {"label": "University", "value": "RV University, Bengaluru"},
        {"label": "Program", "value": "B.Tech CSE (AIML) • 2nd Year"},
        {"label": "Focus Areas", "value": "AI/ML, Python & Web Dev"},
        {"label": "Email", "value": "ravitej0407@gmail.com"},
    ],
    "contact_email": "ravitej0407@gmail.com",
}

EDUCATION_ENTRIES = [
    {
        "period": "2nd Year • Ongoing",
        "degree": "B.Tech in Computer Science & Engineering (AIML)",
        "institution": "RV University, Bengaluru",
        "score": "Specialization: AI & ML",
        "summary": (
            "Focusing on programming fundamentals, Data Structures, SQL & DBMS, Artificial "
            "Intelligence, Machine Learning, and practical software engineering through academic "
            "and independent projects."
        ),
        "tags": ["CSE (AIML)", "Python", "C / C++", "Data Structures", "DBMS"],
        "display_order": 1,
    },
    {
        "period": "Self-Driven Learning",
        "degree": "Applied AI/ML & Full-Stack Web Development",
        "institution": "Independent Projects & Open Source Practice",
        "score": "Ongoing",
        "summary": (
            "Applying concepts hands-on across NLP classification, predictive analytics, "
            "responsive web UIs, and pairing a React frontend with a FastAPI and MySQL backend."
        ),
        "tags": ["Machine Learning", "Streamlit", "React", "FastAPI", "MySQL"],
        "display_order": 2,
    },
]

SKILL_CATEGORIES = [
    {
        "slug": "programming",
        "label": "Programming",
        "icon": "fa-solid fa-terminal",
        "display_order": 1,
        "items": [
            ("Python", "fa-brands fa-python", "Core", "core", "#38bdf8", "Primary language for AI/ML workflows, scripting, and software projects."),
            ("C", "fa-solid fa-c", "Working Knowledge", "working", "#94a3b8", "Procedural programming fundamentals and low-level problem solving."),
            ("C++", "fa-solid fa-code", "Working Knowledge", "working", "#60a5fa", "Object-oriented concepts and algorithmic practice."),
            ("JavaScript", "fa-brands fa-js", "Working Knowledge", "working", "#facc15", "Interactive logic, DOM handling, events, and async fetch requests."),
        ],
    },
    {
        "slug": "web",
        "label": "Web Development",
        "icon": "fa-solid fa-globe",
        "display_order": 2,
        "items": [
            ("HTML5", "fa-brands fa-html5", "Core", "core", "#f97316", "Semantic structure, accessible forms, and clean page architecture."),
            ("CSS3", "fa-brands fa-css3-alt", "Core", "core", "#38bdf8", "Responsive layouts, Flexbox, Grid, animations, and modern UI styling."),
            ("JavaScript", "fa-brands fa-js", "Working Knowledge", "working", "#facc15", "Dynamic client-side behavior and interactive web applications."),
            ("React", "fa-brands fa-react", "Working Knowledge", "working", "#00f2fe", "Component-based interfaces, hooks, and modular SPA design."),
        ],
    },
    {
        "slug": "aiml",
        "label": "AI & ML",
        "icon": "fa-solid fa-brain",
        "display_order": 3,
        "items": [
            ("Machine Learning", "fa-solid fa-diagram-project", "Working Knowledge", "working", "#00f2fe", "Supervised learning workflows, evaluation, and predictive modeling."),
            ("TF-IDF", "fa-solid fa-align-left", "Project Exp.", "project", "#2dd4bf", "Text feature extraction applied in spam email classification."),
        ],
    },
    {
        "slug": "data",
        "label": "Data",
        "icon": "fa-solid fa-database",
        "display_order": 4,
        "items": [
            ("SQL", "fa-solid fa-table", "Working Knowledge", "working", "#2dd4bf", "Queries, joins, filtering, aggregations, and relational lookups."),
            ("DBMS", "fa-solid fa-server", "Working Knowledge", "working", "#818cf8", "Schema design, normalization, keys, and database fundamentals."),
            ("NumPy", "fa-solid fa-calculator", "Working Knowledge", "working", "#38bdf8", "Numerical arrays and vectorized operations for ML workflows."),
            ("Pandas", "fa-solid fa-table-columns", "Working Knowledge", "working", "#a78bfa", "Data loading, cleaning, transformation, and exploratory analysis."),
        ],
    },
    {
        "slug": "tools",
        "label": "Tools",
        "icon": "fa-solid fa-screwdriver-wrench",
        "display_order": 5,
        "items": [
            ("Git", "fa-brands fa-git-alt", "Working Knowledge", "working", "#f97316", "Version control, commits, branching, and change tracking."),
            ("GitHub", "fa-brands fa-github", "Working Knowledge", "working", "#e2e8f0", "Repository management, project showcase, and GitHub Pages hosting."),
            ("Streamlit", "fa-solid fa-chart-simple", "Project Exp.", "project", "#fb7185", "Interactive Python web interfaces for machine learning demos."),
            ("FastAPI", "fa-solid fa-rocket", "Working Knowledge", "working", "#34d399", "Python REST backend powering contact APIs, analytics, and portfolio data."),
        ],
    },
    {
        "slug": "other",
        "label": "Other Foundations",
        "icon": "fa-solid fa-microchip",
        "display_order": 6,
        "items": [
            ("Data Structures", "fa-solid fa-sitemap", "Working Knowledge", "working", "#00f2fe", "Core structures and algorithmic problem-solving foundations."),
            ("IoT", "fa-solid fa-wifi", "Working Knowledge", "working", "#2dd4bf", "Foundational exploration in connected devices and smart systems."),
        ],
    },
]

PROJECTS = [
    {
        "slug": "spam-email-detector",
        "title": "Spam Email Detector",
        "category": "AI & ML",
        "icon": "fa-solid fa-shield-halved",
        "gradient": "linear-gradient(135deg, rgba(0, 242, 254, 0.24), rgba(59, 130, 246, 0.22))",
        "description": "Machine learning project designed to identify and classify spam emails using text vectorization and supervised classification models.",
        "tags": ["Python", "Machine Learning", "TF-IDF", "Classification"],
        "live_url": "",
        "repo_url": "https://github.com/ravitej0407/spam-email-detector",
        "display_order": 1,
    },
    {
        "slug": "zepto-clone",
        "title": "Zepto E-commerce Clone",
        "category": "E-Commerce",
        "icon": "fa-solid fa-bag-shopping",
        "gradient": "linear-gradient(135deg, rgba(129, 140, 248, 0.26), rgba(0, 242, 254, 0.18))",
        "description": "E-commerce clone repository inspired by Zepto, organized with frontend, backend, and database directories. Check the repo for implementation details.",
        "tags": ["E-Commerce", "Frontend", "Backend", "Database"],
        "live_url": "",
        "repo_url": "https://github.com/ravitej0407/zepto-clone",
        "display_order": 2,
    },
    {
        "slug": "restaurant-clone",
        "title": "Restaurant Website Clone",
        "category": "Web UI",
        "icon": "fa-solid fa-utensils",
        "gradient": "linear-gradient(135deg, rgba(45, 212, 191, 0.25), rgba(14, 165, 233, 0.2))",
        "description": "Modern, responsive restaurant website frontend focused on clean layout hierarchy, section flow, and visual appeal across devices.",
        "tags": ["HTML5", "CSS3", "Responsive UI"],
        "live_url": "https://ravitej0407.github.io/Restaurant-website-clone-fronted-/",
        "repo_url": "https://github.com/ravitej0407/Restaurant-website-clone-fronted-",
        "display_order": 3,
    },
    {
        "slug": "hydraulic-system-health",
        "title": "Hydraulic System Health",
        "category": "Predictive Analytics",
        "icon": "fa-solid fa-chart-line",
        "gradient": "linear-gradient(135deg, rgba(52, 211, 153, 0.24), rgba(14, 165, 233, 0.2))",
        "description": "Predictive analytics and machine learning project exploring condition monitoring and health assessment for hydraulic systems.",
        "tags": ["Python", "Machine Learning", "Data Analysis"],
        "live_url": "",
        "repo_url": "https://github.com/ravitej0407/Hydraulic-System-Health",
        "display_order": 4,
    },
    {
        "slug": "qr-code-generator",
        "title": "QR Code Generator",
        "category": "Utility App",
        "icon": "fa-solid fa-qrcode",
        "gradient": "linear-gradient(135deg, rgba(56, 189, 248, 0.25), rgba(20, 184, 166, 0.24))",
        "description": "Practical utility project built to generate QR codes quickly from user input with a straightforward workflow.",
        "tags": ["Utility", "Automation", "GitHub"],
        "live_url": "",
        "repo_url": "https://github.com/ravitej0407/QR-code-generator",
        "display_order": 5,
    },
]

SOCIAL_LINKS = [
    ("LinkedIn", "ravi-tej-6a62bb36b", "https://www.linkedin.com/in/ravi-tej-6a62bb36b/", "fa-brands fa-linkedin-in", 1),
    ("GitHub", "@ravitej0407", "https://github.com/ravitej0407", "fa-brands fa-github", 2),
    ("Instagram", "@ravi_tej_0407", "https://www.instagram.com/ravi_tej_0407", "fa-brands fa-instagram", 3),
    ("X", "@RaviTej62806267", "https://x.com/RaviTej62806267", "fa-brands fa-x-twitter", 4),
    ("Email", "ravitej0407@gmail.com", "mailto:ravitej0407@gmail.com", "fa-solid fa-envelope", 5),
]


def seed_database() -> None:
    """Create schema if needed and upsert all portfolio content idempotently."""
    apply_schema()

    with get_connection() as conn:
        with conn.cursor() as cursor:
            # 1. Site profile
            cursor.execute(
                """
                INSERT INTO site_profile (
                    id, brand_name, brand_handle, logo_short, copyright_year,
                    hero_greeting, hero_name, hero_main_title, hero_tagline,
                    typing_phrases, availability, profile_image, profile_alt,
                    profile_badge, about_eyebrow, about_title, about_paragraphs,
                    about_highlights, about_meta, contact_email
                ) VALUES (
                    %(id)s, %(brand_name)s, %(brand_handle)s, %(logo_short)s, %(copyright_year)s,
                    %(hero_greeting)s, %(hero_name)s, %(hero_main_title)s, %(hero_tagline)s,
                    %(typing_phrases)s, %(availability)s, %(profile_image)s, %(profile_alt)s,
                    %(profile_badge)s, %(about_eyebrow)s, %(about_title)s, %(about_paragraphs)s,
                    %(about_highlights)s, %(about_meta)s, %(contact_email)s
                )
                ON DUPLICATE KEY UPDATE
                    brand_name = VALUES(brand_name),
                    brand_handle = VALUES(brand_handle),
                    logo_short = VALUES(logo_short),
                    copyright_year = VALUES(copyright_year),
                    hero_greeting = VALUES(hero_greeting),
                    hero_name = VALUES(hero_name),
                    hero_main_title = VALUES(hero_main_title),
                    hero_tagline = VALUES(hero_tagline),
                    typing_phrases = VALUES(typing_phrases),
                    availability = VALUES(availability),
                    profile_image = VALUES(profile_image),
                    profile_alt = VALUES(profile_alt),
                    profile_badge = VALUES(profile_badge),
                    about_eyebrow = VALUES(about_eyebrow),
                    about_title = VALUES(about_title),
                    about_paragraphs = VALUES(about_paragraphs),
                    about_highlights = VALUES(about_highlights),
                    about_meta = VALUES(about_meta),
                    contact_email = VALUES(contact_email)
                """,
                {
                    **SITE_PROFILE,
                    "typing_phrases": json.dumps(SITE_PROFILE["typing_phrases"]),
                    "about_paragraphs": json.dumps(SITE_PROFILE["about_paragraphs"]),
                    "about_highlights": json.dumps(SITE_PROFILE["about_highlights"]),
                    "about_meta": json.dumps(SITE_PROFILE["about_meta"]),
                },
            )

            # 2. Education
            for entry in EDUCATION_ENTRIES:
                cursor.execute(
                    """
                    INSERT INTO education_entries (period, degree, institution, score, summary, tags, display_order)
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                    ON DUPLICATE KEY UPDATE
                        period = VALUES(period),
                        institution = VALUES(institution),
                        score = VALUES(score),
                        summary = VALUES(summary),
                        tags = VALUES(tags),
                        display_order = VALUES(display_order)
                    """,
                    (
                        entry["period"],
                        entry["degree"],
                        entry["institution"],
                        entry["score"],
                        entry["summary"],
                        json.dumps(entry["tags"]),
                        entry["display_order"],
                    ),
                )

            # 3. Skill categories & skills
            for cat in SKILL_CATEGORIES:
                cursor.execute(
                    """
                    INSERT INTO skill_categories (slug, label, icon, display_order)
                    VALUES (%s, %s, %s, %s)
                    ON DUPLICATE KEY UPDATE
                        label = VALUES(label),
                        icon = VALUES(icon),
                        display_order = VALUES(display_order)
                    """,
                    (cat["slug"], cat["label"], cat["icon"], cat["display_order"]),
                )
                cursor.execute(
                    "SELECT id FROM skill_categories WHERE slug = %s",
                    (cat["slug"],),
                )
                category_id = cursor.fetchone()["id"]

                for idx, (name, icon, level, tone, accent, desc) in enumerate(cat["items"], start=1):
                    cursor.execute(
                        """
                        INSERT INTO skills (category_id, name, icon, level, tone, accent, description, display_order)
                        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                        ON DUPLICATE KEY UPDATE
                            icon = VALUES(icon),
                            level = VALUES(level),
                            tone = VALUES(tone),
                            accent = VALUES(accent),
                            description = VALUES(description),
                            display_order = VALUES(display_order)
                        """,
                        (category_id, name, icon, level, tone, accent, desc, idx),
                    )

            # 4. Projects & tags
            for proj in PROJECTS:
                cursor.execute(
                    """
                    INSERT INTO projects (
                        slug, title, category, icon, gradient, description,
                        live_url, repo_url, is_featured, display_order
                    ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, TRUE, %s)
                    ON DUPLICATE KEY UPDATE
                        title = VALUES(title),
                        category = VALUES(category),
                        icon = VALUES(icon),
                        gradient = VALUES(gradient),
                        description = VALUES(description),
                        live_url = VALUES(live_url),
                        repo_url = VALUES(repo_url),
                        is_featured = TRUE,
                        display_order = VALUES(display_order)
                    """,
                    (
                        proj["slug"],
                        proj["title"],
                        proj["category"],
                        proj["icon"],
                        proj["gradient"],
                        proj["description"],
                        proj["live_url"] or None,
                        proj["repo_url"] or None,
                        proj["display_order"],
                    ),
                )
                cursor.execute("SELECT id FROM projects WHERE slug = %s", (proj["slug"],))
                project_id = cursor.fetchone()["id"]

                cursor.execute("DELETE FROM project_tags WHERE project_id = %s", (project_id,))
                for tag in proj["tags"]:
                    cursor.execute(
                        "INSERT IGNORE INTO project_tags (project_id, tag) VALUES (%s, %s)",
                        (project_id, tag),
                    )

            # 5. Social links
            for name, handle, url, icon, order in SOCIAL_LINKS:
                cursor.execute(
                    """
                    INSERT INTO social_links (name, handle, url, icon, display_order)
                    VALUES (%s, %s, %s, %s, %s)
                    ON DUPLICATE KEY UPDATE
                        handle = VALUES(handle),
                        url = VALUES(url),
                        icon = VALUES(icon),
                        display_order = VALUES(display_order)
                    """,
                    (name, handle, url, icon, order),
                )

    print("Database schema applied and portfolio data seeded successfully.")


if __name__ == "__main__":
    seed_database()
