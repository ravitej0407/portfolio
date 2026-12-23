/**
 * RaviTejCodeSphere — Centralized Portfolio Content & Config
 *
 * Edit this file anytime to update your details, skills, projects,
 * education, or contact form endpoint without touching the React UI.
 *
 * Backend note:
 * When you're ready to connect the FastAPI backend, change
 * `contact.mode` from "formspree" to "fastapi" and set `fastapiEndpoint`
 * (for example, "/api/contact" or "http://127.0.0.1:8000/api/contact").
 */

window.PORTFOLIO_DATA = {
  // Leave blank when served by FastAPI (uses same origin: /api/...).
  // For GitHub Pages calling a deployed API, set e.g. "https://your-api.onrender.com".
  apiBaseUrl: "",

  brand: {
    name: "RG RAVITEJ",
    handle: "RaviTejCodeSphere",
    logoShort: "RG",
    year: 2026,
  },

  hero: {
    greeting: "Hello, I'm",
    name: "RG RAVITEJ",
    mainTitle: "B.Tech CSE Student | AI & ML Enthusiast",
    tagline:
      "Second-year B.Tech CSE (AIML) student at RV University, Bengaluru — building practical software with Python, Machine Learning, SQL, and modern web technologies.",
    typingPhrases: [
      "B.Tech CSE Student | AI & ML Enthusiast",
      "Python & Software Developer",
      "Predictive Analytics & ML Builder",
      "Web Developer (React & FastAPI)",
    ],
    availability: "Available for Internship & Freelancing",
    profileImage: "./profile-pic.jpeg",
    profileAlt: "Portrait of RG RAVITEJ",
    profileBadge: "CSE (AIML) • RV University",
    ctaPrimary: { label: "Explore Projects", href: "#projects" },
    ctaSecondary: { label: "Get In Touch", href: "#contact" },
    quickStats: [
      { value: "Open", label: "For Internships" },
    ],
  },

  about: {
    eyebrow: "About Me",
    title: "Turning ideas into practical AI, ML, and software solutions",
    paragraphs: [
      "I am RG RAVITEJ, a second-year B.Tech Computer Science and Engineering student specializing in Artificial Intelligence and Machine Learning at RV University, Bengaluru.",
      "I am driven by a strong interest in developing practical, reliable software using Python, Machine Learning, SQL, and modern web technologies. My project portfolio spans spam email classification, predictive analytics for hydraulic system health, an e-commerce clone, and interactive web applications.",
      "Alongside coursework, I continuously sharpen my programming fundamentals, analytical thinking, and problem-solving skills while exploring emerging technologies across AI engineering, React frontends, and FastAPI backends.",
    ],
    highlights: [
      {
        icon: "fa-solid fa-brain",
        title: "AI & ML Applications",
        text: "Hands-on project work applying supervised learning, text classification, and predictive analytics with Python and Streamlit.",
      },
      {
        icon: "fa-solid fa-code",
        title: "Software & Web Development",
        text: "Building responsive interfaces and practical software workflows using HTML5, CSS3, JavaScript, and React.",
      },
      {
        icon: "fa-solid fa-database",
        title: "Data & Core Foundations",
        text: "Grounded in Python, C/C++, SQL, DBMS, and Data Structures with an emphasis on clear analytical thinking.",
      },
    ],
    meta: [
      { label: "University", value: "RV University, Bengaluru" },
      { label: "Program", value: "B.Tech CSE (AIML) • 2nd Year" },
      { label: "Focus Areas", value: "AI/ML, Python & Web Dev" },
      { label: "Email", value: "ravitej0407@gmail.com" },
    ],
  },

  education: {
    eyebrow: "Education",
    title: "Academic Journey",
    subtitle: "Formal computer science education paired with continuous project-based learning.",
    items: [
      {
        period: "2nd Year • Ongoing",
        degree: "B.Tech in Computer Science & Engineering (AIML)",
        institution: "RV University, Bengaluru",
        score: "Specialization: AI & ML",
        summary:
          "Focusing on programming fundamentals, Data Structures, SQL & DBMS, Artificial Intelligence, Machine Learning, and practical software engineering through academic and independent projects.",
        tags: ["CSE (AIML)", "Python", "C / C++", "Data Structures", "DBMS"],
        isTemplate: false,
      },
      {
        period: "Self-Driven Learning",
        degree: "Applied AI/ML & Full-Stack Web Development",
        institution: "Independent Projects & Open Source Practice",
        score: "Ongoing",
        summary:
          "Applying concepts hands-on across NLP classification, predictive analytics, responsive web UIs, and evolving this portfolio toward a React frontend paired with a FastAPI backend.",
        tags: ["Machine Learning", "Streamlit", "React", "Git & GitHub", "FastAPI (Next)"],
        isTemplate: false,
      },
    ],
  },

  skills: {
    eyebrow: "Tech Stack",
    title: "Skills & Competencies",
    subtitle: "Technologies and tools I use across coursework and projects.",
    categories: [
      {
        id: "programming",
        label: "Programming",
        icon: "fa-solid fa-terminal",
        items: [
          {
            name: "Python",
            icon: "fa-brands fa-python",
            level: "Core",
            tone: "core",
            accent: "#38bdf8",
            description: "Primary language for AI/ML workflows, scripting, and software projects.",
          },
          {
            name: "C",
            icon: "fa-solid fa-c",
            level: "Working Knowledge",
            tone: "working",
            accent: "#94a3b8",
            description: "Procedural programming fundamentals and low-level problem solving.",
          },
          {
            name: "C++",
            icon: "fa-solid fa-code",
            level: "Working Knowledge",
            tone: "working",
            accent: "#60a5fa",
            description: "Object-oriented concepts and algorithmic practice.",
          },
          {
            name: "JavaScript",
            icon: "fa-brands fa-js",
            level: "Working Knowledge",
            tone: "working",
            accent: "#facc15",
            description: "Interactive logic, DOM handling, events, and async fetch requests.",
          },
        ],
      },
      {
        id: "web",
        label: "Web Development",
        icon: "fa-solid fa-globe",
        items: [
          {
            name: "HTML5",
            icon: "fa-brands fa-html5",
            level: "Core",
            tone: "core",
            accent: "#f97316",
            description: "Semantic structure, accessible forms, and clean page architecture.",
          },
          {
            name: "CSS3",
            icon: "fa-brands fa-css3-alt",
            level: "Core",
            tone: "core",
            accent: "#38bdf8",
            description: "Responsive layouts, Flexbox, Grid, animations, and modern UI styling.",
          },
          {
            name: "JavaScript",
            icon: "fa-brands fa-js",
            level: "Working Knowledge",
            tone: "working",
            accent: "#facc15",
            description: "Dynamic client-side behavior and interactive web applications.",
          },
          {
            name: "React",
            icon: "fa-brands fa-react",
            level: "Working Knowledge",
            tone: "working",
            accent: "#00f2fe",
            description: "Component-based interfaces, hooks, and modular SPA design.",
          },
        ],
      },
      {
        id: "aiml",
        label: "AI & ML",
        icon: "fa-solid fa-brain",
        items: [
          {
            name: "Machine Learning",
            icon: "fa-solid fa-diagram-project",
            level: "Working Knowledge",
            tone: "working",
            accent: "#00f2fe",
            description: "Supervised learning workflows, evaluation, and predictive modeling.",
          },
          {
            name: "TF-IDF",
            icon: "fa-solid fa-align-left",
            level: "Project Exp.",
            tone: "project",
            accent: "#2dd4bf",
            description: "Text feature extraction applied in spam email classification.",
          },
        ],
      },
      {
        id: "data",
        label: "Data",
        icon: "fa-solid fa-database",
        items: [
          {
            name: "SQL",
            icon: "fa-solid fa-table",
            level: "Working Knowledge",
            tone: "working",
            accent: "#2dd4bf",
            description: "Queries, joins, filtering, aggregations, and relational lookups.",
          },
          {
            name: "DBMS",
            icon: "fa-solid fa-server",
            level: "Working Knowledge",
            tone: "working",
            accent: "#818cf8",
            description: "Schema design, normalization, keys, and database fundamentals.",
          },
          {
            name: "NumPy",
            icon: "fa-solid fa-calculator",
            level: "Working Knowledge",
            tone: "working",
            accent: "#38bdf8",
            description: "Numerical arrays and vectorized operations for ML workflows.",
          },
          {
            name: "Pandas",
            icon: "fa-solid fa-table-columns",
            level: "Working Knowledge",
            tone: "working",
            accent: "#a78bfa",
            description: "Data loading, cleaning, transformation, and exploratory analysis.",
          },
        ],
      },
      {
        id: "tools",
        label: "Tools",
        icon: "fa-solid fa-screwdriver-wrench",
        items: [
          {
            name: "Git",
            icon: "fa-brands fa-git-alt",
            level: "Working Knowledge",
            tone: "working",
            accent: "#f97316",
            description: "Version control, commits, branching, and change tracking.",
          },
          {
            name: "GitHub",
            icon: "fa-brands fa-github",
            level: "Working Knowledge",
            tone: "working",
            accent: "#e2e8f0",
            description: "Repository management, project showcase, and GitHub Pages hosting.",
          },
          {
            name: "Streamlit",
            icon: "fa-solid fa-chart-simple",
            level: "Project Exp.",
            tone: "project",
            accent: "#fb7185",
            description: "Interactive Python web interfaces for machine learning demos.",
          },
          {
            name: "FastAPI",
            icon: "fa-solid fa-rocket",
            level: "Working Knowledge",
            tone: "working",
            accent: "#34d399",
            description: "Python REST backend powering contact APIs, analytics, and portfolio data.",
          },
        ],
      },
      {
        id: "other",
        label: "Other Foundations",
        icon: "fa-solid fa-microchip",
        items: [
          {
            name: "Data Structures",
            icon: "fa-solid fa-sitemap",
            level: "Working Knowledge",
            tone: "working",
            accent: "#00f2fe",
            description: "Core structures and algorithmic problem-solving foundations.",
          },
          {
            name: "IoT",
            icon: "fa-solid fa-wifi",
            level: "Working Knowledge",
            tone: "working",
            accent: "#2dd4bf",
            description: "Foundational exploration in connected devices and smart systems.",
          },
        ],
      },
    ],
  },

  projects: {
    eyebrow: "Pinned Repositories",
    title: "Featured Projects",
    subtitle:
      "My five featured GitHub repositories spanning AI/ML, predictive analytics, e-commerce, and web development.",
    items: [
      {
        id: "spam-email-detector",
        title: "Spam Email Detector",
        category: "AI & ML",
        icon: "fa-solid fa-shield-halved",
        gradient: "linear-gradient(135deg, rgba(0, 242, 254, 0.24), rgba(59, 130, 246, 0.22))",
        description:
          "Machine learning project designed to identify and classify spam emails using text vectorization and supervised classification models.",
        tags: ["Python", "Machine Learning", "TF-IDF", "Classification"],
        liveUrl: "",
        repoUrl: "https://github.com/ravitej0407/spam-email-detector",
      },
      {
        id: "zepto-clone",
        title: "Zepto E-commerce Clone",
        category: "E-Commerce",
        icon: "fa-solid fa-bag-shopping",
        gradient: "linear-gradient(135deg, rgba(129, 140, 248, 0.26), rgba(0, 242, 254, 0.18))",
        description:
          "E-commerce clone repository inspired by Zepto, organized with frontend, backend, and database directories. Check the repo for implementation details.",
        tags: ["E-Commerce", "Frontend", "Backend", "Database"],
        liveUrl: "",
        repoUrl: "https://github.com/ravitej0407/zepto-clone",
      },
      {
        id: "restaurant-clone",
        title: "Restaurant Website Clone",
        category: "Web UI",
        icon: "fa-solid fa-utensils",
        gradient: "linear-gradient(135deg, rgba(45, 212, 191, 0.25), rgba(14, 165, 233, 0.2))",
        description:
          "Modern, responsive restaurant website frontend focused on clean layout hierarchy, section flow, and visual appeal across devices.",
        tags: ["HTML5", "CSS3", "Responsive UI"],
        liveUrl: "https://ravitej0407.github.io/Restaurant-website-clone-fronted-/",
        repoUrl: "https://github.com/ravitej0407/Restaurant-website-clone-fronted-",
      },
      {
        id: "hydraulic-system-health",
        title: "Hydraulic System Health",
        category: "Predictive Analytics",
        icon: "fa-solid fa-chart-line",
        gradient: "linear-gradient(135deg, rgba(52, 211, 153, 0.24), rgba(14, 165, 233, 0.2))",
        description:
          "Predictive analytics and machine learning project exploring condition monitoring and health assessment for hydraulic systems.",
        tags: ["Python", "Machine Learning", "Data Analysis"],
        liveUrl: "",
        repoUrl: "https://github.com/ravitej0407/Hydraulic-System-Health",
      },
      {
        id: "qr-code-generator",
        title: "QR Code Generator",
        category: "Utility App",
        icon: "fa-solid fa-qrcode",
        gradient: "linear-gradient(135deg, rgba(56, 189, 248, 0.25), rgba(20, 184, 166, 0.24))",
        description:
          "Practical utility project built to generate QR codes quickly from user input with a straightforward workflow.",
        tags: ["Utility", "Automation", "GitHub"],
        liveUrl: "",
        repoUrl: "https://github.com/ravitej0407/QR-code-generator",
      },
    ],
  },

  contact: {
    eyebrow: "Contact",
    title: "Let's Build Something Together",
    subtitle:
      "Have an internship opportunity, collaboration idea, or question? Send a message below — I'll get back to you soon.",
    /**
     * Contact submission mode:
     * - "fastapi":   posts JSON { name, email, message } to `fastapiEndpoint` (MySQL)
     * - "formspree": posts FormData to `formspreeEndpoint`
     */
    mode: "fastapi",
    formspreeEndpoint: "https://formspree.io/f/xyzzabcd", // Backup if you switch back to Formspree
    fastapiEndpoint: "/api/contact",
    email: "ravitej0407@gmail.com",
    responseTime: "Usually replies within 24–48 hours",
  },

  socials: [
    {
      name: "LinkedIn",
      handle: "ravi-tej-6a62bb36b",
      url: "https://www.linkedin.com/in/ravi-tej-6a62bb36b/",
      icon: "fa-brands fa-linkedin-in",
    },
    {
      name: "GitHub",
      handle: "@ravitej0407",
      url: "https://github.com/ravitej0407",
      icon: "fa-brands fa-github",
    },
    {
      name: "Instagram",
      handle: "@ravi_tej_0407",
      url: "https://www.instagram.com/ravi_tej_0407",
      icon: "fa-brands fa-instagram",
    },
    {
      name: "X",
      handle: "@RaviTej62806267",
      url: "https://x.com/RaviTej62806267",
      icon: "fa-brands fa-x-twitter",
    },
    {
      name: "Email",
      handle: "ravitej0407@gmail.com",
      url: "mailto:ravitej0407@gmail.com",
      icon: "fa-solid fa-envelope",
    },
  ],

  navLinks: [
    { label: "Home", href: "#home" },
    { label: "About", href: "#about" },
    { label: "Education", href: "#education" },
    { label: "Skills", href: "#skills" },
    { label: "Projects", href: "#projects" },
    { label: "Contact", href: "#contact" },
  ],
};
