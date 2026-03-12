# MediBot — Complete Project Reference

> Written in plain, human language. No buzzwords. No fluff. Every file, every function, every design choice explained from scratch.

---

## Table of Contents

1. [What This Project Actually Does](#1-what-this-project-actually-does)
2. [Technology Stack — What Each Package Is and Why It Is Here](#2-technology-stack)
3. [Project Folder Structure at a Glance](#3-project-folder-structure)
4. [Root-Level Files](#4-root-level-files)
   - manage.py
   - requirements.txt
   - setup.bat
   - run_medibot.bat
5. [medibot/ — Project Configuration](#5-medibot--project-configuration)
   - settings.py
   - urls.py
   - wsgi.py
   - asgi.py
6. [chatbot_app/ — The Intelligence Layer](#6-chatbot_app--the-intelligence-layer)
   - models.py
   - views.py (the AI engine)
   - urls.py
   - admin.py
   - apps.py
   - signals.py
   - load_medical_data.py
   - setup_database.py
7. [hospital_app/ — The Hospital Directory](#7-hospital_app--the-hospital-directory)
   - models.py
   - views.py
   - urls.py
   - admin.py
   - apps.py
   - load_hospitals.py
   - load_all_district_hospitals.py
8. [templates/ — All HTML Pages](#8-templates--all-html-pages)
9. [static/ — CSS and JavaScript](#9-static--css-and-javascript)
   - style.css
   - main.js
10. [A Full User Interaction — Step by Step](#10-a-full-user-interaction--step-by-step)
11. [The Disease Prediction Algorithm — Deep Dive](#11-the-disease-prediction-algorithm--deep-dive)
12. [The Conversation State Machine — Deep Dive](#12-the-conversation-state-machine--deep-dive)
13. [First-Time Setup Walkthrough](#13-first-time-setup-walkthrough)
14. [Database Relationships Explained](#14-database-relationships-explained)
15. [Important Limitations and Notes](#15-important-limitations-and-notes)
16. [Quick Reference — Every File in One Table](#16-quick-reference--every-file-in-one-table)

---

## 1. What This Project Actually Does

MediBot is a web-based health assistant. A person opens a browser, goes to the site, and types what they are feeling — something like *"I have a headache and fever for two days."* The chatbot reads that sentence, pulls out the symptoms it recognises, and cross-references them against a database of diseases and their associated symptoms. It then tells the user which condition they might have, how confident it is, the risk level, and what kind of doctor to see.

After the prediction, it asks where the user is. The user says something like *"Hyderabad"* or *"I'm in Vijayawada"* and the bot searches for hospitals in that city that have the right specialty department for the predicted disease — a cardiology hospital for heart-related predictions, a pulmonology hospital for respiratory ones, and so on. The user also gets a clickable list of hospitals with addresses, ratings, emergency availability, and links to book an appointment.

All of this runs in a web browser. Nothing needs to be installed by the user. No login is required to chat.

The system currently covers:

- **52+ diseases** — from the Common Cold to Coronary Artery Disease
- **60+ symptoms** — across respiratory, cardiovascular, gastrointestinal, neurological, dermatological, urinary, and other categories
- **146+ hospitals** — across all districts of Telangana and Andhra Pradesh

---

## 2. Technology Stack

### Backend

| Package | Version Required | What It Does in This Project |

|---|---|---|
| **Django** | >=4.2.0 | The entire web framework. Handles URL routing, database access, HTML templating, form handling, the admin panel, session management, and security. It is the foundation everything else is built on. |
| **djangorestframework** | >=3.14.0 | Adds tools for building JSON APIs cleanly. The chat interface talks to the server through POST/GET requests that return JSON — this package makes writing those endpoints much easier and standardises error responses. |
| **mysqlclient** | >=2.2.0 | The main database driver that Django uses at runtime to talk to MySQL. Django's ORM (Object-Relational Mapper) translates Python code like `Disease.objects.filter(risk_level='HIGH')` into SQL and sends it to MySQL through this driver. |
| **mysql-connector-python** | >=8.2.0 | A second MySQL connector, used only in setup scripts (`manage.py` and `setup_database.py`) when the database needs to be created before Django is fully loaded. At that early stage, mysqlclient cannot be used because Django has not yet applied its configuration. |
| **django-cors-headers** | >=4.3.0 | When JavaScript in the browser makes a `fetch()` call to the server, modern browsers enforce a security policy called Same-Origin Policy — they block requests unless the server explicitly says it is OK. This package adds the right HTTP headers (`Access-Control-Allow-Origin`) to every response so those browser-side API calls are not blocked. |
| **Pillow** | >=10.0.0 | An image processing library. The `Hospital` model has an `ImageField` for uploading hospital photos. Django requires Pillow to be installed whenever `ImageField` is used — it uses it to process and validate the uploaded image. |
| **requests** | >=2.31.0 | A Python library for making outbound HTTP calls. Included for any utility script that might fetch external data. |
| **beautifulsoup4** | >=4.12.0 | An HTML parser. Included for any utility that needs to parse or scrape web content. Not heavily used in core runtime. |
| **python-dotenv** | >=1.0.0 | Loads configuration from a `.env` file into environment variables. The current project has database credentials hardcoded in `settings.py`, but this package is installed so you can move them to a `.env` file for better security. |
| **gunicorn** | >=21.2.0 | A production-grade WSGI web server. Django's built-in `runserver` is only for development — it handles one request at a time and is not secure for public deployment. Gunicorn handles multiple concurrent requests properly. |
| **python-dateutil** | >=2.8.0 | Extends Python's standard date library with relative deltas and smarter parsing. |

### Frontend (loaded from CDN, no installation needed)

| Library | Version | What It Does |
|---|---|---|
| **Bootstrap 5** | 5.3.0 | Responsive grid system, pre-built UI components (cards, modals, dropdowns, navbar), and utility classes. Almost all layout in this project uses Bootstrap's grid. |
| **Leaflet.js** | 1.9.4 | An open-source JavaScript library for interactive maps. Used on hospital detail pages to show the hospital's location on a map. |
| **Font Awesome 6** | 6.4.0 | A large icon library delivered as a font. Provides all the small icons used throughout the site (stethoscope, hospital building, robot, etc.). |
| **Google Fonts — Inter** | — | The typeface used across the entire site. Loaded as a web font from Google's CDN. |

---

## 3. Project Folder Structure

```
AI-driven Medical Chatbot/
│
├── manage.py                          ← Django CLI tool + auto-creates the database
├── requirements.txt                   ← All Python packages needed
├── setup.bat                          ← First-time Windows setup script
├── run_medibot.bat                    ← Daily run script for Windows
│
├── medibot/                           ← Django project configuration
│   ├── settings.py                    ← All settings: database, apps, paths, security
│   ├── urls.py                        ← Master URL router
│   ├── wsgi.py                        ← For traditional production servers
│   └── asgi.py                        ← For async production servers
│
├── chatbot_app/                       ← The AI chatbot and disease logic
│   ├── models.py                      ← DB tables: Symptom, Disease, ChatSession, etc.
│   ├── views.py                       ← The AI engine + all chat page/API handlers
│   ├── urls.py                        ← URL routes for chatbot
│   ├── admin.py                       ← Admin panel configuration
│   ├── apps.py                        ← App metadata + signal registration
│   ├── signals.py                     ← Auto-actions on database events
│   └── management/commands/
│       ├── load_medical_data.py       ← Seeds diseases, symptoms, correlations
│       └── setup_database.py          ← Full first-time DB setup in one command
│
├── hospital_app/                      ← The hospital directory
│   ├── models.py                      ← DB tables: Hospital, Appointment, Review, etc.
│   ├── views.py                       ← Hospital list, detail, booking, review
│   ├── urls.py                        ← URL routes for hospitals
│   ├── admin.py                       ← Admin panel configuration
│   ├── apps.py                        ← App metadata
│   └── management/commands/
│       ├── load_hospitals.py          ← Loads main hospital dataset
│       └── load_all_district_hospitals.py  ← Adds district/govt hospitals
│
├── templates/                         ← All HTML files
│   ├── base.html                      ← Shared layout (navbar, footer, scripts)
│   ├── chatbot/
│   │   ├── index.html                 ← Home page
│   │   ├── chat.html                  ← The chat interface
│   │   ├── about.html                 ← About page
│   │   ├── how_it_works.html          ← System explanation
│   │   ├── symptom_list.html          ← Browse all symptoms
│   │   └── disease_detail.html        ← Full info on one disease
│   └── hospital/
│       ├── hospital_list.html         ← Browse/search all hospitals
│       ├── hospital_detail.html       ← Full info + map + booking
│       ├── hospital_by_disease.html   ← Hospitals filtered by disease
│       ├── emergency_hospitals.html   ← 24/7 emergency hospitals
│       └── featured_hospitals.html    ← Featured/highlighted hospitals
│
└── static/
    ├── css/style.css                  ← All styling for the entire site
    └── js/main.js                     ← All browser-side JavaScript
```

---

## 4. Root-Level Files

---

### `manage.py`

This is Django's standard command-line entry point. Every developer action goes through it:

```
python manage.py runserver          ← Start the development web server
python manage.py migrate            ← Apply database schema changes
python manage.py makemigrations     ← Generate migration files from model changes
python manage.py createsuperuser    ← Create an admin account
python manage.py load_medical_data  ← Custom command to seed disease data
python manage.py setup_database     ← Custom command for full first-time setup
```

**What makes this `manage.py` special compared to a default Django one:**

At the very top of the file, before Django even starts, there is a function called `ensure_database_exists()`. It runs before any command executes. It connects directly to the MySQL server (using `mysql-connector-python`) without specifying a database name, then checks if `medibot_db` exists. If it does not, it creates it with `utf8mb4` encoding (which supports all characters including emojis and special medical symbols). Then it disconnects and lets Django proceed normally.

This means a new developer does not need to manually open MySQL Workbench or the MySQL console and type `CREATE DATABASE medibot_db;`. The application handles it automatically.

The function deliberately swallows most errors silently — if MySQL is not running, it prints a warning but still lets Django start (Django will then show its own, more descriptive database error).

---

### `requirements.txt`

A plain text file listing every Python package and the minimum version needed. Running `pip install -r requirements.txt` installs everything in one go.

The `>=` version specifiers mean "this version or newer." This prevents the project from breaking when pip installs a newer package version, as long as there are no major breaking changes.

The packages fall into these categories:

- **Web framework:** `Django`, `djangorestframework`
- **Database:** `mysqlclient`, `mysql-connector-python`
- **Security & networking:** `django-cors-headers`
- **File handling:** `Pillow`
- **Utilities:** `requests`, `beautifulsoup4`, `python-dotenv`, `python-dateutil`
- **Production deployment:** `gunicorn`

---

### `setup.bat`

A Windows batch script for first-time setup. Double-click it and it runs these steps in order:

1. Creates a Python virtual environment in a folder called `venv/`
2. Activates the virtual environment (so packages install there, not globally)
3. Runs `pip install -r requirements.txt` to install all packages
4. Runs `python manage.py setup_database` which handles everything database-related

A virtual environment is an isolated Python installation. It means the packages for this project do not conflict with packages installed for other Python projects on the same machine.

If any step fails (wrong Python version, MySQL not running, bad credentials), the script prints an error message and stops so you can fix the problem before continuing.

---

### `run_medibot.bat`

The daily-use script. After setup is done, run this to start the application. It:

1. Checks Python is available
2. Creates the virtual environment if it does not exist yet (in case setup.bat was not run)
3. Activates the virtual environment
4. Updates packages to match `requirements.txt`
5. Runs `setup_and_run.py` (a helper that handles any pending migrations and starts the server)

Think of `setup.bat` as "do this once" and `run_medibot.bat` as "do this every time."

---

## 5. medibot/ — Project Configuration

The `medibot/` folder is the Django project package. It does not contain business logic — it contains configuration that tells Django how everything fits together.

---

### `medibot/settings.py`

The master configuration file. Everything Django needs to know about how to run this application lives here.

**`SECRET_KEY`**

A random string used by Django to sign cookies, sessions, CSRF tokens, and other cryptographic operations. The current value is a placeholder starting with `django-insecure-`. For production, this must be replaced with a randomly generated secret and stored in an environment variable, never committed to version control.

**`DEBUG = True`**

When `True`, Django shows detailed error pages with full stack traces and local variable values when something crashes. When set to `False` (for production), Django shows a generic error page instead so internal code details are not exposed to users.

**`ALLOWED_HOSTS = ['*']`**

The list of domain names/IP addresses this server is allowed to respond to. `['*']` means accept any host — fine for development, but should be restricted to the actual domain in production to prevent HTTP Host header attacks.

**`INSTALLED_APPS`**

Tells Django which applications to load. Each one registers its models, admin configuration, management commands, and signal handlers:

```
django.contrib.admin        → The /admin/ panel
django.contrib.auth         → User accounts, login/logout, permissions
django.contrib.contenttypes → Tracks which models exist (needed by auth and admin)
django.contrib.sessions     → Session cookies (stores chat session IDs)
django.contrib.messages     → One-time flash notifications
django.contrib.staticfiles  → Serves CSS/JS files in development
rest_framework              → JSON API tools
corsheaders                 → CORS headers for browser API calls
chatbot_app                 → Our chat and disease logic
hospital_app                → Our hospital directory
```

**`MIDDLEWARE`**

Middleware is code that runs on every single request before it reaches a view, and on every response before it goes back to the browser. The order matters — each middleware wraps around everything below it like nested layers:

```
SecurityMiddleware       → Adds security headers (HTTPS redirect, etc.)
SessionMiddleware        → Loads/saves the session data for each request
CorsMiddleware           → Must come before CommonMiddleware to work correctly
CommonMiddleware         → URL normalisation (trailing slashes, etc.)
CsrfViewMiddleware       → Verifies the CSRF token on form/API submissions
AuthenticationMiddleware → Loads the logged-in user into request.user
MessageMiddleware        → Manages flash messages
XFrameOptionsMiddleware  → Prevents your pages from being embedded in iframes (clickjacking protection)
```

**CSRF — What It Is and Why It Matters**

CSRF stands for Cross-Site Request Forgery. Without protection, an attacker could make a malicious page that submits a form to your site in the background, using the visitor's credentials. `CsrfViewMiddleware` prevents this by requiring every non-GET request to include a hidden token that was generated by the server for that specific user session. The chatbot API views use `@csrf_exempt` because they are called from JavaScript with session-based authentication rather than traditional form submissions — but this is acceptable because they do not perform sensitive account operations.

**`DATABASES`**

```python
{
    'ENGINE': 'django.db.backends.mysql',   ← Use MySQL (not SQLite or PostgreSQL)
    'NAME': 'medibot_db',                   ← The database name
    'USER': 'root',                         ← MySQL username
    'PASSWORD': 'root',                     ← MySQL password
    'HOST': '127.0.0.1',                    ← Connect to local machine
    'PORT': '3306',                         ← Default MySQL port
    'OPTIONS': {
        'charset': 'utf8mb4',              ← Support all Unicode characters
        'init_command': "SET sql_mode='STRICT_TRANS_TABLES'",  ← Strict data validation
    },
    'CONN_MAX_AGE': 600,                   ← Reuse DB connections for 10 minutes
}
```

`CONN_MAX_AGE: 600` means Django keeps database connections open for up to 10 minutes instead of opening and closing a new connection for every single request. This significantly improves performance under load.

`STRICT_TRANS_TABLES` means MySQL will reject bad data (like a string in a numeric column) instead of silently inserting a default value. This catches data bugs early.

**`TEMPLATES`**

Tells Django the HTML template files are in the `templates/` folder at the project root. `APP_DIRS: True` also tells it to look inside each app's own `templates/` folder (though this project puts all templates in the root `templates/` folder).

**`STATIC_URL` and `STATICFILES_DIRS`**

Static files (CSS, JavaScript, images) are served from the `static/` folder. During development Django serves them directly. In production you would run `python manage.py collectstatic` and serve the `staticfiles/` folder through Nginx or a CDN.

**`MEDIA_URL` and `MEDIA_ROOT`**

Uploaded files (like hospital photos) go into the `media/` folder. The URL `/media/filename.jpg` maps to `media/filename.jpg` on disk. In production, these would be stored on a file server or cloud storage (S3, Azure Blob, etc.).

**`CORS_ALLOWED_ORIGINS`**

Explicitly allows JavaScript running on `localhost:8000` to make API calls. This is needed because even on the same machine, the browser checks the Origin header.

**`REST_FRAMEWORK`**

- `PAGE_SIZE: 10` — list API endpoints return 10 items per page by default
- `SearchFilter` and `OrderingFilter` — automatically adds `?search=` and `?ordering=` query parameters to list endpoints

**`LOGGING`**

Prints all log messages at INFO level and above to the console. Includes the timestamp, module name, and process ID with each message. The chatbot engine uses `print()` statements for debug output — these would be replaced with `logging.info()` / `logging.debug()` calls in a more polished codebase.

---

### `medibot/urls.py`

The master URL configuration. Django reads this file first for every incoming request and routes it to the right place.

```python
path('admin/', ...)               → Django built-in admin panel
path('api-auth/', ...)            → Login/logout for the browsable REST API
path('', include('chatbot_app.urls'))   → All chatbot URLs (delegated)
path('hospital/', include('hospital_app.urls'))  → All hospital URLs (delegated)
```

The `include()` function delegates routing to each app's own `urls.py`. This keeps things modular — you can add or remove an entire app's URL set in one line.

At the bottom, in `DEBUG` mode, it adds routes for serving uploaded media files and static files. In production, a web server like Nginx handles those directly.

---

### `medibot/wsgi.py`

WSGI stands for Web Server Gateway Interface — the standard way traditional Python web servers talk to web applications. This file exposes the Django application as a WSGI-compatible object. When you run gunicorn, it imports this file and uses the `application` object.

It does three things: sets the environment variable pointing to `medibot.settings`, imports Django, and calls `get_wsgi_application()` which returns the callable that handles HTTP requests.

---

### `medibot/asgi.py`

ASGI is the newer Asynchronous Server Gateway Interface. Same concept as WSGI but supports async operations, long-running connections (WebSockets), and concurrent request handling. This project does not currently use async views or WebSockets, but having this file means it could be deployed on an ASGI server like `uvicorn` or `daphne` without any changes.

---

## 6. chatbot_app/ — The Intelligence Layer

This is the largest and most complex part of the project. It handles the AI chat logic, disease prediction, and all the conversation management.

---

### `chatbot_app/models.py`

Defines the database structure for the chatbot side. Each class becomes a table in MySQL. Django's ORM handles translating Python operations into SQL.

---

#### `Symptom`

Stores the master list of medical symptoms.

| Field | Type | Purpose |
|---|---|---|
| `name` | CharField (unique) | The symptom name, e.g. "Chest Pain". Unique ensures no duplicates. |
| `description` | TextField | Plain-language explanation, e.g. "Pain or discomfort in the chest area" |
| `category` | CharField (choices) | One of: respiratory, digestive, neurological, cardiovascular, musculoskeletal, dermatological, general |
| `severity_indicator` | BooleanField | If `True`, this symptom alone should prompt an urgent doctor visit (e.g., "Blood in Urine", "Chest Pain") |
| `created_at` | DateTimeField (auto) | Set automatically when the record is created. Never changes. |

The `class Meta: ordering = ['name']` means when you do `Symptom.objects.all()`, the results always come back in alphabetical order without having to specify it every time.

The `__str__` method returns just the name — this controls what shows in the Django admin panel dropdowns and list views.

---

#### `Disease`

Stores the master list of diseases.

| Field | Type | Purpose |
|---|---|---|
| `name` | CharField (unique) | Disease name, e.g. "Pneumonia" |
| `description` | TextField | What the disease is in plain language |
| `symptoms` | ManyToManyField | Links to Symptom through the DiseaseSymptom table (see below) |
| `risk_level` | CharField (choices) | LOW, MODERATE, HIGH, or CRITICAL |
| `specialty_required` | CharField | The medical specialty that treats this (e.g., "Pulmonology", "Cardiology") |
| `treatment_overview` | TextField | How it is typically treated |
| `when_to_see_doctor` | TextField | Guidance on urgency |
| `created_at` / `updated_at` | DateTimeField (auto) | Creation and last-update timestamps |

The `ManyToManyField` with `through='DiseaseSymptom'` means the relationship between diseases and symptoms goes through an intermediate table that stores extra data — in this case, the `correlation_strength` value. Without the `through` parameter, a many-to-many would only store which disease links to which symptom, with no extra data.

---

#### `DiseaseSymptom` — The Correlation Table

This is the most important table for the AI functionality. It is the bridge between diseases and symptoms, with extra data on the bridge itself.

| Field | Type | Purpose |
|---|---|---|
| `disease` | ForeignKey → Disease | Which disease this row is about |
| `symptom` | ForeignKey → Symptom | Which symptom this row is about |
| `correlation_strength` | FloatField | A number from 0.0 to 1.0 saying how strongly this symptom is associated with this disease |

Examples of correlation strengths in the data:
- Fever → Influenza: `0.9` (very high — fever is a primary indicator)
- Fever → Hypertension: `0.2` (low — fever can occur but is not a defining symptom)
- Chest Pain → Coronary Artery Disease: `0.95` (very high — chest pain is the hallmark symptom)
- Cough → Common Cold: `0.85` (high — cough is a core symptom)

This table drives the entire prediction algorithm. The higher quality and more medically accurate these values are, the better the chatbot's predictions will be.

---

#### `ChatSession`

One row per conversation. Created when a user opens the chat page.

| Field | Type | Purpose |
|---|---|---|
| `user` | ForeignKey → User (nullable) | Can be linked to a Django user account, but is optional — anonymous sessions are allowed |
| `session_id` | CharField (unique) | A UUID like `a1b2c3d4-e5f6-...`. Stored in the user's browser cookie and sent with every chat API call to identify the conversation |
| `symptoms` | ManyToManyField → Symptom | All symptoms collected so far in this conversation |
| `predicted_disease` | ForeignKey → Disease (nullable) | Set once the bot runs analysis |
| `risk_level` | CharField | Copied from the predicted disease's risk level |
| `user_location` | CharField | Text like "Hyderabad" or "Vijayawada" extracted from the conversation |
| `user_latitude` / `user_longitude` | FloatField (nullable) | GPS coordinates if the user shares their location |
| `confidence_score` | FloatField | The confidence percentage for the prediction (0.0 to 1.0) |
| `conversation_state` | CharField (choices) | Where in the conversation flow we currently are (see State Machine section) |
| `is_completed` | BooleanField | True once feedback is submitted or session concludes |
| `created_at` / `updated_at` | DateTimeField (auto) | Timestamps |

The `ManyToManyField` on `symptoms` is a simple many-to-many (no through table) because we just need to know which symptoms belong to the session — no extra data needed on the relationship.

---

#### `ChatMessage`

Every individual message in a conversation, both from the user and from the bot.

| Field | Type | Purpose |
|---|---|---|
| `session` | ForeignKey → ChatSession | Which conversation this belongs to. `related_name='messages'` means you can do `session.messages.all()` |
| `sender` | CharField (choices) | Either `'user'` or `'bot'` |
| `message` | TextField | The full text of the message |
| `message_type` | CharField (choices) | `text`, `prediction`, `recommendation`, `clarification`, or `symptom_suggestion` — used by the frontend to decide how to render the message |
| `metadata` | JSONField | A flexible JSON blob for extra structured data alongside the message (e.g., confidence scores, hospital IDs) |
| `created_at` | DateTimeField (auto) | Timestamp |

The `message_type` is particularly important. When the frontend JavaScript receives a response with `message_type = 'symptom_suggestion'`, it knows to extract bullet-point items from the message text and render them as clickable blue buttons instead of plain text.

---

#### `Feedback`

One row per completed session, capturing user feedback on the prediction quality.

| Field | Type | Purpose |
|---|---|---|
| `session` | OneToOneField → ChatSession | Each session can have at most one feedback record |
| `helpful` | BooleanField (nullable) | Was the chatbot helpful? |
| `accurate` | BooleanField (nullable) | Was the prediction accurate? |
| `comments` | TextField | Free-text comments |
| `actual_diagnosis` | CharField | What the user was actually diagnosed with (for future model improvement) |
| `rating` | IntegerField (1–5) | Overall star rating |
| `created_at` | DateTimeField (auto) | Timestamp |

`OneToOneField` is like `ForeignKey` with `unique=True` — it enforces that each session can link to only one feedback record.

---

#### `PredictionHistory`

Every candidate disease the prediction engine considered gets a row here.

| Field | Type | Purpose |
|---|---|---|
| `session` | ForeignKey → ChatSession | Which conversation |
| `disease` | ForeignKey → Disease (nullable) | Which disease was considered |
| `confidence` | FloatField | The confidence score at the time |
| `rank` | IntegerField | 1 = top prediction, 2 = second, etc. |
| `is_final` | BooleanField | `True` for the disease actually shown to the user |
| `created_at` | DateTimeField (auto) | Timestamp |

This is an audit trail. Even if the bot changes its mind as more symptoms come in, this table records every prediction it made. Useful for improving the algorithm over time.

---

### `chatbot_app/views.py`

The largest file in the project. Contains the `ChatbotEngine` class (the AI logic) and the Django view functions (the web endpoints).

---

#### The `ChatbotEngine` Class

A regular Python class where every method is a `@staticmethod` — meaning you never create an instance, you just call the methods directly like `ChatbotEngine.predict_disease(symptoms)`. This is a design choice that keeps the code simple since the engine does not need to maintain any state between calls (the state is stored in the database).

---

##### `extract_symptoms_from_text(text)`

**What it does:** Takes a raw user message and returns a list of `Symptom` objects found in it.

**How it works in detail:**

1. Fetches all symptoms from the database.
2. For each symptom, converts its name to lowercase and builds a regex pattern with word boundary markers: `\b` + symptom name + `\b`.
3. Word boundaries (`\b`) are critical. Without them, searching for the symptom "Pain" would match inside "chest pain", "abdominal pain", and "back pain" — causing false and duplicate matches. With `\b`, it only matches the standalone word "pain".
4. For multi-word symptoms like "Chest Pain" or "Shortness of Breath", it checks if **all** significant words appear in the message using word boundary matching for each word.
5. Deduplicates results (the double-pass can sometimes find the same symptom twice) using a set of seen IDs.

**Example:**

User says: *"I have chest pain and shortness of breath"*

- It checks: does `\bchest\b` AND `\bpain\b` both appear? Yes → adds "Chest Pain" symptom
- It checks: does `\bshortness\b` AND `\bof\b` AND `\bbreath\b` all appear? Yes → adds "Shortness of Breath" symptom
- It checks: does standalone `\bpain\b` appear? Yes, it does — but "Chest Pain" was already added, and the deduplication step removes any repeat

---

##### `predict_disease(symptoms_list)`

**(See also the deep-dive in Section 11)**

**What it does:** Takes a list of `Symptom` objects and returns the top 5 most likely diseases with confidence scores.

**The algorithm step by step:**

1. For each symptom, query `DiseaseSymptom.objects.filter(symptom=symptom)` to get all diseases associated with that symptom and their correlation strengths.
2. Accumulate a running score and count per disease in a dictionary keyed by disease ID.
3. After all symptoms are processed, calculate a final confidence for each disease:
   - `average_correlation = total_score / matching_symptom_count`
   - `symptom_boost = min((matching_count / 5) * 0.2, 0.2)` — a bonus up to +20% for having more matching symptoms
   - `final_confidence = min(average_correlation + symptom_boost, 1.0)` — capped at 100%
4. Sort by confidence descending and return the top 5.

---

##### `analyze_user_intent(text)`

**What it does:** Reads the user's message and figures out what kind of response is needed before looking at symptoms.

Returns a dictionary with these keys:

| Key | Type | Meaning |
|---|---|---|
| `has_symptoms` | bool | Did they describe symptoms? |
| `greeting` | bool | Are they just saying hi? |
| `direct_hospital_query` | bool | Are they asking directly for hospitals without any symptoms? |
| `has_duration` | bool | Did they say how long they've had the symptom? |
| `has_severity` | bool | Did they say mild/moderate/severe? |
| `asking_question` | bool | Is this a question? |
| `duration_text` | str / None | The extracted duration phrase, e.g. "since last week" |
| `severity_level` | str / None | "mild", "moderate", or "severe" |

A `direct_hospital_query` is detected when:
- The message contains hospital keywords (hospital, clinic, medical center, doctor) **AND** a location indicator (in, at, near, around, suggest, find), **OR**
- The message contains hospital keywords but no symptom words, and is a short message (≤10 words)

Duration is extracted using regex patterns like:
- `since yesterday`, `for 3 days`, `past two weeks`, `started last Monday`

Severity keywords:
- Severe: "severe", "intense", "extreme", "unbearable", "terrible", "worst"
- Moderate: "moderate", "uncomfortable", "bothering", "troubling"
- Mild: "mild", "slight", "little", "bit of"

---

##### `generate_contextual_response(session, user_message, extracted_symptoms, intent)`

**What it does:** Decides what the bot should say. Returns a tuple of `(response_text, message_type)`.

It handles these cases in priority order:

1. **User says "no more symptoms" / "only these" / "that's all":**
   - If fewer than 2 symptoms collected → tell them we need at least 2 more, show related symptom suggestions
   - If 2 or more symptoms → trigger analysis ("Understood. Let me analyze your symptoms now...")

2. **User is asking a general question (no symptoms):**
   - Respond explaining what MediBot does and ask them to describe symptoms

3. **User is greeting (no symptoms):**
   - Give the welcome message

4. **New symptoms found:**
   - Acknowledge the symptoms by name
   - If duration was mentioned, include it ("...for the past 3 days")
   - If severity was mentioned, include it ("...you mentioned it's severe")
   - If fewer than 2 symptoms total → ask for more, show related symptom suggestions as bullet points
   - If 2 or more → ask if there are any more, still showing suggestions, but now offer "analyze now"

5. **Repeated symptom (already collected):**
   - Tell the user it was already noted, still offer related suggestions

6. **No symptoms detected:**
   - If the message was longer than 3 words → guide the user with examples
   - If short → ask them to describe in more detail

The related symptom suggestions that appear as bullet points are generated by `suggest_related_symptoms()` — these become the clickable blue buttons in the frontend.

---

##### `suggest_related_symptoms(current_symptoms)`

**What it does:** Given the symptoms already collected, suggests other symptoms the user might also have.

**How it works:**

1. For each current symptom, find all diseases that include that symptom via `DiseaseSymptom`.
2. For each of those diseases, get all their other symptoms.
3. Return the first 6 symptoms that are not already in the current symptom list.

**Why this matters:** If someone says "I have a fever", MediBot knows fever is associated with Flu, Common Cold, COVID-19, Malaria, etc. All of those diseases also involve symptoms like Cough, Sore Throat, Body Aches, Fatigue. So the bot suggests those as clickable buttons. This helps users who might not know the medical name for what they're feeling — they can just click a button rather than type.

---

##### `extract_location_from_text(text)`

**What it does:** Finds a city or district name in the user's message.

**Three-stage lookup:**

1. **Typo dictionary:** Checks for common misspellings first, e.g. "vizag" → "Visakhapatnam", "hyd" → "Hyderabad", "vijayavada" → "Vijayawada"

2. **Database lookup:** Queries all distinct city and district values from the Hospital table, then checks if any of them appear as whole words in the message (word-boundary regex again)

3. **Pattern matching:** If no direct match, tries phrases like:
   - "I am in [location]"
   - "I live in [location]"
   - "near [location]"
   - "my location is [location]"

Returns the correctly-capitalised location string (using `.title()`), or `None` if nothing was found.

---

##### `find_nearby_hospitals(disease, user_lat, user_lon, user_location_text, max_distance=50)`

**What it does:** Finds hospitals that can treat the predicted disease, filtered by the user's location.

**Step by step:**

1. Gets the `specialty_required` for the disease (e.g., "Pulmonology" for Pneumonia)
2. Queries hospitals that have that specialty using OR logic:
   - `specializations__specialty_name__icontains=specialty` (full specialty name)
   - `specializations__specialty_name__icontains=specialty.split()[0]` (first word, e.g. "Cardiology" also matches "Cardiology & Cardiac Surgery")
3. If `user_location_text` was provided, further filters to only hospitals in that city or district
4. For each matching hospital, if both the user and hospital have GPS coordinates, calculates the distance using the Haversine formula and skips hospitals beyond 50km
5. Sorts results: hospitals with known distance come first (sorted by distance), then hospitals without distance data (sorted by rating)
6. Returns the top 5

---

##### `calculate_distance(lat1, lon1, lat2, lon2)`

Implements the **Haversine Formula** — a mathematical method for calculating the great-circle distance between two points on a sphere (the Earth), given their latitude and longitude.

The formula in plain terms:
- Convert all latitudes and longitudes from degrees to radians (because trig functions require radians)
- Calculate the difference in latitude and longitude
- Use the Haversine formula: `a = sin²(Δlat/2) + cos(lat1) × cos(lat2) × sin²(Δlon/2)`
- Calculate `c = 2 × atan2(√a, √(1−a))`
- Multiply by Earth's radius (6,371 km): `distance = 6371 × c`

This gives the straight-line (as the crow flies) distance. It is not road distance, but is accurate enough for filtering "is this hospital roughly within 50km of me?"

---

##### `process_user_message(session, user_message)`

The main dispatch function. Called every time the user sends a message.

1. Saves the user's message to `ChatMessage` table
2. Calls `analyze_user_intent()` and `extract_symptoms_from_text()`
3. Adds any new symptoms to the session's symptom list
4. Tries to extract a location and save it to the session if not already set
5. Checks for restart keywords ("hello", "hi", "start over") — if found and the bot was mid-conversation, clears all symptoms and resets to `greeting` state
6. Passes to the conversation state machine (see Section 12)
7. Saves the bot's response to `ChatMessage` table
8. Returns `(bot_response_text, message_type)` to the view function that called it

---

#### View Functions

These are the standard Django functions that handle HTTP requests.

---

**`index(request)`**

Renders the home page. Queries the database for the count of diseases and hospitals to display in the hero statistics. Returns a rendered HTML response.

---

**`chatbot_interface(request)`**

Handles GET requests to `/chat/`. When called:
- Generates a new UUID using Python's `uuid.uuid4()`
- Creates a new `ChatSession` in the database with that UUID as the `session_id`
- Passes the session object to the `chat.html` template
- The template embeds the `session_id` in a hidden HTML input field
- JavaScript reads this on page load and attaches it to every subsequent API call

This is how the server knows which conversation each message belongs to — by the session ID sent with every request.

---

**`process_message(request)`**

The core chat API endpoint, called via POST from JavaScript.

1. Reads the JSON body: `{ "session_id": "...", "message": "..." }`
2. Looks up the session: `ChatSession.objects.get(session_id=session_id)`
3. Calls `ChatbotEngine.process_user_message(session, message)`
4. Returns `JsonResponse({ "response": bot_text, "message_type": type })`

If the session does not exist, returns a 404 JSON error. If any other error occurs, returns a 500 JSON error with the error message.

---

**`get_session_data(request, session_id)`**

Returns a JSON snapshot of the current session state:
- Session ID, state, location
- List of symptom names collected
- Predicted disease name and confidence score
- Whether it is completed

Useful for debugging or for a future "resume conversation" feature.

---

**`submit_feedback(request)`**

Receives feedback JSON: `{ "session_id": "...", "helpful": true, "accurate": false, "rating": 4, "comments": "..." }`. Creates a `Feedback` record. The `signals.py` listener then automatically marks the session as completed.

---

**`symptom_list(request)`**

Fetches all symptoms from the database and groups them by category using a Python dictionary. Passes the grouped data to `symptom_list.html`. For example:

```python
{
    'respiratory': [Cough, Wheezing, Shortness of Breath, ...],
    'cardiovascular': [Chest Pain, Heart Palpitations, ...],
    ...
}
```

---

**`disease_detail(request, disease_id)`**

Fetches a single disease and:
- Gets all symptoms linked to it (via DiseaseSymptom) with their correlation strengths
- Gets hospitals that have the specialty required by this disease
- Passes everything to `disease_detail.html`

---

### `chatbot_app/urls.py`

```
URL                              View Function         Description
/                                index                 Home page
/about/                          about                 About page
/how-it-works/                   how_it_works          Explanation page
/chat/                           chatbot_interface     The chat page
/api/process-message/            process_message       POST — send a message, get response
/api/session/<session_id>/       get_session_data      GET — current session state JSON
/api/feedback/                   submit_feedback       POST — submit feedback
/symptoms/                       symptom_list          Browse all symptoms
/disease/<disease_id>/           disease_detail        Full disease information
```

The `app_name = 'chatbot'` line at the top namespaces these URLs. This means in templates and code you reference them as `chatbot:index`, `chatbot:chat` etc. instead of just `index` or `chat`, which avoids name collisions between apps.

---

### `chatbot_app/admin.py`

Registers each model with Django's admin panel and configures how it looks.

For **SymptomAdmin**: shows name, category, severity_indicator columns in the list. Has sidebar filters for category and severity. Search works on name and description.

For **DiseaseAdmin**: shows name, risk_level, specialty_required columns. Can filter by risk level. The fieldsets group related fields into collapsible sections (Basic Info, Classification, Medical Guidance).

For **ChatSessionAdmin**: The admin lets staff look up a session by its UUID and see exactly which symptoms were collected, what was predicted, and how confident the system was. This is useful for investigating complaints or unusual predictions.

For **FeedbackAdmin**: Lets staff see all user feedback in one place, filter by rating, and export it.

---

### `chatbot_app/apps.py`

```python
class ChatbotAppConfig(AppConfig):
    name = 'chatbot_app'
    
    def ready(self):
        import chatbot_app.signals
```

The `ready()` method is called by Django once, when the application finishes loading. The import of `chatbot_app.signals` triggers Python to execute that file, which registers the signal handlers. **If this import is removed, signals will never fire** — the session will never be marked as completed when feedback is submitted, and the `post_save` listeners will never run.

---

### `chatbot_app/signals.py`

Django signals are a publish-subscribe system built into the ORM. You register a function to be called automatically when a specific database event happens, without the code that saves the object needing to know about it.

**`update_session_completion`**

```python
@receiver(post_save, sender=Feedback)
def update_session_completion(sender, instance, created, **kwargs):
    if created and instance.session:
        session = instance.session
        session.is_completed = True
        session.save(update_fields=['is_completed', 'updated_at'])
```

- `@receiver(post_save, sender=Feedback)` — run this function after any Feedback record is saved
- `created` is `True` only on the first save (insert), not on subsequent updates
- Uses `update_fields` to only update `is_completed` and `updated_at` — not the entire row — for efficiency

**`initialize_session_data`**

```python
@receiver(post_save, sender=ChatSession)
def initialize_session_data(sender, instance, created, **kwargs):
    if created:
        pass
```

Currently a placeholder but the structure is in place. Future use cases: logging new session creation, sending a welcome email if the user has an account, initialising related records, triggering analytics events.

---

### `chatbot_app/management/commands/load_medical_data.py`

This is a Django management command — invoked with `python manage.py load_medical_data`. Management commands extend `BaseCommand` and implement a `handle()` method.

**What it loads:**

The file contains two large Python lists hardcoded at the top:

- `SYMPTOMS_DATA` — 60+ symptom dictionaries, each with name, description, category, and severity flag
- `DISEASES_DATA` — 52+ disease dictionaries, each with name, description, risk level, specialty, treatment, and when-to-see-doctor text

Below the disease list, there is a symptom-mapping section that links each disease to its symptoms with correlation strengths.

**The loading process:**

```
For each symptom in SYMPTOMS_DATA:
    Symptom.objects.get_or_create(name=symptom['name'], ...)
    → Creates if not exists, returns existing if it does

For each disease in DISEASES_DATA:
    Disease.objects.get_or_create(name=disease['name'], ...)
    → Creates if not exists

For each disease-symptom mapping:
    DiseaseSymptom.objects.update_or_create(
        disease=disease, symptom=symptom,
        defaults={'correlation_strength': strength}
    )
    → Creates if not exists, updates correlation_strength if it does
```

Using `get_or_create` and `update_or_create` means this command is safe to run multiple times. Running it again will not create duplicates — it will update existing records to match the file.

---

### `chatbot_app/management/commands/setup_database.py`

A Django management command that orchestrates the entire initial setup in one call. Run as `python manage.py setup_database`.

**Steps it executes:**

1. **Read database settings** from `settings.py`
2. **Connect to MySQL** using `pymysql` (pure-Python MySQL driver) at the server level without specifying a database
3. **Create the database** if it does not exist:
   ```sql
   CREATE DATABASE IF NOT EXISTS medibot_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci
   ```
4. **Grant all privileges** on the new database to the configured user
5. **Call `makemigrations`** — scans all models and generates migration files
6. **Call `migrate`** — applies the migration files, creating all tables
7. **Call `load_medical_data`** — seeds diseases and symptoms
8. **Call `load_hospitals`** — seeds hospital data

It prints coloured status messages at each step using Django's `self.style.SUCCESS()`, `self.style.ERROR()`, and `self.style.MIGRATE_HEADING()`. If any step fails, it calls `sys.exit(1)` to stop the process so partial setups do not leave the database in a broken state.

---

## 7. hospital_app/ — The Hospital Directory

---

### `hospital_app/models.py`

Defines the database structure for hospitals and appointments.

---

#### `Hospital`

The main hospital table with 14 hospital types: super specialty, multi specialty, general, government general, district, area, community health center, PHC, urban PHC, clinic, eye, maternity, children, and teaching.

| Field | Type | Purpose |
|---|---|---|
| `name` | CharField | Hospital name |
| `hospital_type` | CharField (choices) | One of the 14 types |
| `address` | TextField | Full street address |
| `district` | CharField | Administrative district |
| `city` | CharField | City name |
| `mandal` | CharField | Sub-district administrative unit (specific to AP/Telangana) |
| `village` | CharField | Village name for rural hospitals |
| `pincode` | CharField | Postal code |
| `state` | CharField | State (default: Andhra Pradesh) |
| `latitude` / `longitude` | FloatField (nullable) | GPS coordinates for map display and distance calculation |
| `phone_number` | CharField | Contact number |
| `email` | EmailField | Contact email |
| `website` | URLField | Website URL |
| `emergency_available` | BooleanField | Is 24/7 emergency available? |
| `bed_count` | IntegerField (nullable) | Number of beds |
| `rating` | FloatField | Rating out of 5 |
| `image` | ImageField (nullable) | Uploaded hospital photo |
| `image_url` | URLField | URL to an external hospital image |
| `maps_link` | URLField | Auto-generated Google Maps link |
| `description` | TextField | Free-text description |
| `established_year` | IntegerField (nullable) | Year founded |
| `is_featured` | BooleanField | Show on featured hospitals page? |

**Database indexes** are defined on `district`, `city`, `state`, `mandal`, and `hospital_type`. When you filter hospitals by city (which happens on almost every hospital query), MySQL uses these indexes to find matching rows directly instead of scanning the entire table row by row. With 146+ hospitals this makes little difference, but with hundreds of thousands it would be critical.

The `get_type_display_short()` method returns a short label for the hospital type (e.g., `'community'` → `'CHC'`), used in template display.

---

#### `HospitalSpecialization`

What medical departments a hospital has. Each is one row.

| Field | Type | Purpose |
|---|---|---|
| `hospital` | ForeignKey → Hospital | Parent hospital |
| `specialty_name` | CharField | e.g., "Cardiology", "Neurology", "Orthopedics" |
| `department_head` | CharField | Doctor's name (optional) |
| `availability` | CharField | e.g., "24x7", "Mon-Sat 9am-5pm" |

`unique_together = ('hospital', 'specialty_name')` prevents a hospital having the same specialty listed twice.

---

#### `HospitalFacility`

Physical facilities available at the hospital.

| Field | Type | Purpose |
|---|---|---|
| `hospital` | ForeignKey → Hospital | Parent hospital |
| `facility_name` | CharField | e.g., "ICU", "MRI Machine", "Blood Bank", "Dialysis Center" |
| `description` | TextField | Optional detail |

---

#### `HospitalReview`

Patient reviews.

| Field | Type | Purpose |
|---|---|---|
| `hospital` | ForeignKey → Hospital | The hospital being reviewed |
| `reviewer_name` | CharField | Name of the reviewer |
| `rating` | IntegerField (1–5) | Star rating |
| `review_text` | TextField | Written review |
| `is_verified` | BooleanField | Whether the review has been verified by staff |
| `created_at` | DateTimeField (auto) | Date posted |

---

#### `DiseaseSpecialtyMapping`

A lookup table connecting disease names to the specialties that treat them.

| Field | Type | Purpose |
|---|---|---|
| `disease_name` | CharField | e.g., "Pneumonia" |
| `specialty_name` | CharField | e.g., "Pulmonology" |
| `priority` | IntegerField | If multiple specialties treat a disease, which is most important |

This is separate from the `specialty_required` field on the `Disease` model — it allows more granular many-to-many mappings between diseases and specialties.

---

#### `Appointment`

An appointment booking record.

| Field | Type | Purpose |
|---|---|---|
| `hospital` | ForeignKey → Hospital | The hospital |
| `patient_name` | CharField | Patient full name |
| `patient_email` | EmailField | Patient email |
| `patient_phone` | CharField | Patient phone |
| `appointment_date` | DateField | Date of appointment |
| `appointment_time` | TimeField | Time of appointment |
| `specialty` | CharField | Which department the appointment is for |
| `reason` | TextField | Why the patient wants to come |
| `status` | CharField (choices) | pending, confirmed, completed, or cancelled |
| `notes` | TextField | Internal staff notes |
| `created_at` / `updated_at` | DateTimeField (auto) | Timestamps |

---

### `hospital_app/views.py`

---

**`hospital_list(request)`**

Renders `/hospital/` with a paginated, filterable list.

- Reads query parameters: `?district=Hyderabad`, `?specialty=Cardiology`, `?search=Apollo`
- Filters the queryset using Django ORM:
  - `district__iexact` — exact district match, case-insensitive
  - `specializations__specialty_name__icontains` — partial match on specialty name, through the related table (Django joins automatically)
  - `Q(name__icontains=search) | Q(address__icontains=search) | Q(city__icontains=search)` — OR search across multiple fields
- Uses Django's `Paginator` to split results into pages of 12
- Passes available districts and specialties (as flat value lists) to the template for the filter dropdowns

**`hospital_detail(request, hospital_id)`**

Renders `/hospital/<id>/`. Uses `get_object_or_404()` — if no hospital with that ID exists, Django automatically returns a 404 HTTP response instead of crashing.

Gets related data through the ForeignKey relationships:
- `hospital.specializations.all()` — all specialization rows for this hospital
- `hospital.facilities.all()` — all facility rows
- `hospital.reviews.all()[:10]` — latest 10 reviews
- `reviews.aggregate(Avg('rating'))` — calculates the average rating in a single SQL query: `SELECT AVG(rating) FROM hospital_reviews WHERE hospital_id = X`

**`hospital_search_by_disease(request, disease_name)`**

First tries to find a `Disease` object matching the name to get the correct `specialty_required`. Falls back to using `disease_name` directly as the specialty if no disease record is found. Then queries hospitals with that specialty.

**`book_appointment(request)`**

A JSON API endpoint:
- Decorated with `@csrf_exempt` (safe here since it does not affect account credentials) and `@require_http_methods(["POST"])`
- Reads JSON body, validates all required fields are present
- Uses `Hospital.objects.get(id=hospital_id)` — raises `Hospital.DoesNotExist` if invalid, which is caught and returns a 404
- Creates the `Appointment` with `status='confirmed'`
- Returns JSON confirmation

**`submit_review(request)`**

Similar pattern. Validates that `rating` is between 1 and 5 before creating the `HospitalReview` record. If the rating is outside range, returns a 400 Bad Request with an error message.

**`get_hospitals_by_location(request)`**

A lightweight autocomplete/AJAX endpoint:
- Returns `{ 'hospitals': [] }` immediately if the search string is less than 2 characters (avoids unnecessary database queries on single keystrokes)
- Queries hospitals by city or district containing the search string
- Returns only `id`, `name`, `city`, `district` using `.values()` — does not load the full model objects into memory, which is more efficient

**`emergency_hospitals(request)` and `featured_hospitals(request)`**

Simple filter views — `emergency_available=True` and `is_featured=True` respectively. Support optional location filter.

**`hospital_specialties(request, hospital_id)`**

Returns the specializations for a specific hospital as JSON. Used by the appointment booking modal to populate the specialty dropdown dynamically after the user selects a hospital.

---

### `hospital_app/urls.py`

```
URL (all prefixed with /hospital/)            View Function             Description
/hospital/                                    hospital_list             Browse all hospitals
/hospital/<id>/                               hospital_detail           One hospital's page
/hospital/search/disease/<name>/              hospital_search_by_disease  By disease
/hospital/emergency/                          emergency_hospitals       24/7 emergency only
/hospital/featured/                           featured_hospitals        Featured only
/hospital/api/appointment/                    book_appointment          POST — book
/hospital/api/review/                         submit_review             POST — review
/hospital/api/location/                       get_hospitals_by_location GET — autocomplete
/hospital/api/<id>/specializations/           hospital_specialties      GET — specialty list
```

---

### `hospital_app/admin.py`

Registers all hospital-related models. Key configuration choices:

- `HospitalAdmin` shows name, city, district, rating, emergency flag, and featured flag in the list — the columns most useful for at a glance review
- `HospitalSpecializationInline` and `HospitalFacilityInline` are TabularInline classes — they appear as embedded table rows directly on the hospital detail edit page, so you can add/edit specializations and facilities without navigating away
- Search on `name`, `city`, `district`, `address` allows finding a hospital by any of these fields
- `readonly_fields` on latitude/longitude — these are auto-populated from the data loader and should not be edited manually

---

### `hospital_app/apps.py`

Simple metadata for the app — sets `name = 'hospital_app'` and `verbose_name = 'Hospital Directory Application'`. No `ready()` method needed because this app has no signals.

---

### `hospital_app/management/commands/load_hospitals.py`

Loads the main, curated hospital dataset. This covers the most prominent hospitals in the two states, primarily in Hyderabad and major cities.

**What it does:**

1. Deletes all existing hospital records (clean slate)
2. Iterates through a large `hospitals_data` list defined in `get_hospitals_data()`
3. For each hospital entry, pops out the `specializations` and `facilities` lists, auto-generates the Google Maps link from coordinates, sets a placeholder image URL, then calls `Hospital.objects.create(**hospital_data)`
4. Creates `HospitalSpecialization` and `HospitalFacility` rows for each hospital

The dataset includes real hospitals: Apollo, KIMS, Yashoda, Care, Continental, Medicover, AIG, Gandhi Hospital, Osmania General, and many more, with real addresses, phone numbers, GPS coordinates, and specialization lists.

---

### `hospital_app/management/commands/load_all_district_hospitals.py`

A supplementary command that adds government/district hospitals across all 59 districts (33 Telangana + 26 Andhra Pradesh).

**Key difference from `load_hospitals.py`:** This command does **not** wipe existing data. Instead, for each hospital it checks:

```python
existing = Hospital.objects.filter(
    name=hospital_data['name'],
    city=hospital_data['city']
).first()
if existing:
    skipped_count += 1
    continue
```

This makes it safe to run after `load_hospitals.py`. It only inserts hospitals that do not already exist. At the end it prints how many were created versus how many were skipped.

The data uses pre-defined common specialization and facility lists:
- `general_specs` — basic outpatient care: General Practice, Emergency Medicine, Pediatrics, Gynecology
- `govt_specs` — general + Orthopedics, ENT, Dermatology
- `multi_specs` — all of the above + Cardiology, Neurology, Gastroenterology, Pulmonology, Nephrology

---

## 8. templates/ — All HTML Pages

Django templates use a simple but powerful inheritance system. Every page `extends` a parent template and fills in `blocks`. This prevents repeating the navbar, footer, and script imports on every page.

---

### `templates/base.html`

The parent template that all other pages inherit from. It defines the full HTML skeleton.

**In the `<head>`:**
- Bootstrap 5 CSS (from cdnjs CDN)
- Leaflet.js CSS (from unpkg CDN)
- Font Awesome 6 CSS (from cdnjs CDN)
- Google Fonts — Inter
- Our custom `style.css`
- A `{% block extra_head %}` slot for page-specific `<style>` or `<meta>` tags

**The navigation bar:**
- Responsive Bootstrap navbar that collapses to a hamburger menu on small screens
- Each link uses `{% url 'appname:viewname' %}` — Django generates the correct URL from the URL name, not a hardcoded string. This means if you change the URL path in `urls.py`, all links update automatically.
- Active link detection: `{% if request.path == '/' %}active{% endif %}` adds the `active` CSS class to highlight the current page's link
- Sticky top positioning (stays at the top when scrolling)

**The main content area:**
- `{% block content %}{% endblock %}` — each child template fills in this block

**The footer:**
- Four columns: brand description + social links, quick navigation, resources, contact info
- Emergency number `108` as a clickable tel: link
- Medical disclaimer: prominently states this tool is not a substitute for medical advice

**At the bottom of `<body>`:**
- Bootstrap 5 JS bundle (includes Popper.js for modals/dropdowns)
- Leaflet.js
- Our custom `main.js`
- `{% block extra_js %}` slot for page-specific scripts

---

### `templates/chatbot/index.html`

The home page. Uses `{% extends 'base.html' %}` and fills in `{% block content %}`.

**Hero section:** Full-width banner with headline, subtitle, two CTA buttons ("Start Chat Now" and "How It Works"), and three statistic counters (diseases, hospitals, districts served). Statistics are pulled from the database by the `index()` view.

**Features grid:** Six cards in a 3-column Bootstrap grid (2 columns on tablet, 1 on mobile), each with an icon, title, and description. Staggered animation delays so they appear sequentially as they scroll into view.

**How It Works preview:** Four steps shown as circles with progression: Describe Symptoms → AI Analysis → Get Prediction → Find Hospitals.

---

### `templates/chatbot/chat.html`

The main chat interface. Everything on this page serves one purpose: let the user type messages and see responses.

**Structure:**
- Orange disclaimer banner at the top
- Chat container with a header bar ("MediBot Assistant" with a green online dot), scrollable message area, and a text input with send button
- Hidden input: `<input type="hidden" id="sessionId" value="{{ session.session_id }}">`
  - This embeds the current session's UUID into the HTML
  - JavaScript reads it on page load and attaches it to every API call
- Three utility buttons: New Chat (reloads page, which creates a new session), Symptom Tips (opens a modal), Download History (placeholder)

**The Symptom Tips modal:** A Bootstrap modal explaining how to describe symptoms well, with formatted example inputs. Helps users who are unsure how to interact.

**Inline JavaScript at the bottom:**
```javascript
document.addEventListener('DOMContentLoaded', function() {
    const sessionId = document.getElementById('sessionId').value;
    window.chatManager = new ChatManager(sessionId);
});
```
This creates the `ChatManager` object from `main.js` once the page is loaded, passing in the session ID. All chat interactions go through this object.

---

### `templates/chatbot/about.html`

A static informational page about the project. No database queries needed. Contains the project description, the team, and the purpose.

---

### `templates/chatbot/how_it_works.html`

Explains the system in detail to the user. Contains an expanded four-step walkthrough, a section on what happens behind the scenes (symptom matching, disease scoring), and a note about the limitations of the tool. Entirely static.

---

### `templates/chatbot/symptom_list.html`

Renders all symptoms available in the system, grouped by category. Each category is a section with symptom cards. Severity-indicator symptoms are highlighted in red as a warning that they need urgent medical attention.

---

### `templates/chatbot/disease_detail.html`

Full detail for one disease, including:
- Name, description, risk level (displayed as a coloured badge — green for LOW, red for CRITICAL)
- Specialty required and how to treat it
- Symptoms associated with this disease with their correlation strength shown as a progress bar
- When to see a doctor (formatted with an icon)
- List of hospitals in the database that can treat this disease, with links to their detail pages

---

### `templates/hospital/hospital_list.html`

Hospital search and browse page with three filter inputs (search text, district dropdown, specialty dropdown). All three filters work together — selecting a district narrows the results, then applying a specialty filter narrows further. The form submits as a GET request so filtered results have shareable URLs (`/hospital/?district=Hyderabad&specialty=Cardiology`).

Results display as Bootstrap cards in a responsive grid. Each card shows: name, city, hospital type badge, rating stars, bed count, emergency badge if applicable, and a "View Details" button.

At the bottom: pagination controls (Previous / page numbers / Next).

---

### `templates/hospital/hospital_detail.html`

The most feature-rich template.

- **Header:** Hospital name, address, phone, email, website
- **Info cards:** Bed count, emergency status, established year, rating
- **Leaflet map:** If the hospital has GPS coordinates, an interactive map is rendered and centred on those coordinates with a marker. JavaScript reads the lat/lon from `data-` attributes on a hidden element.
- **Specializations:** Displayed as light-colored Bootstrap badges
- **Facilities:** Displayed as a grid of small icon-card items (ICU, Blood Bank, etc.)
- **Reviews section:** Star ratings and text, sorted newest first
- **Book Appointment button:** Opens a Bootstrap modal form with fields for: patient name, email, phone, date, time, specialty (dropdown loaded dynamically), and reason. On submit, the form data is serialised to JSON and sent to `/hospital/api/appointment/` via `HospitalManager.bookAppointment()`.

---

### `templates/hospital/hospital_by_disease.html`

Displayed when the chatbot recommends hospitals for a specific disease. Shows the disease name and required specialty at the top, then lists matching hospitals. Has a location filter so the user can narrow to their city.

---

### `templates/hospital/emergency_hospitals.html`

Lists only hospitals where `emergency_available = True`. Contains a prominent message about the India emergency number (108) at the top. Filterable by city.

---

### `templates/hospital/featured_hospitals.html`

Lists premium/featured hospitals. These are the ones with `is_featured = True` in the database — set manually by whoever loaded the data.

---

## 9. static/ — CSS and JavaScript

---

### `static/css/style.css`

All visual styling for the entire website in one file.

**CSS Custom Properties (variables):**

Defined at the top in `:root {}`, these act as the entire design system's colour palette and constants. Changing one variable updates every element that uses it:

```css
--primary-teal: #00A8A8;         ← Main brand colour
--primary-teal-dark: #008080;    ← Hover states
--deep-blue: #1976D2;            ← Secondary colour
--medical-green: #4CAF50;        ← Success states
--warning-amber: #FFA726;        ← Warnings
--error-red: #EF5350;            ← Errors/critical
--shadow-sm / --shadow-md / --shadow-lg  ← Drop shadows
--transition-fast / --transition-normal  ← Animation speeds
```

**Animations (`@keyframes`):**

| Animation | Effect | Used on |
|---|---|---|
| `fadeInUp` | Appears while rising from below | Feature cards, sections on scroll |
| `fadeIn` | Appears with no movement | General reveal |
| `slideInRight` | Slides in from the right | Side panels |
| `pulse` | Gentle scale in/out loop | The navbar logo icon |
| `float` | Bobs up and down | Decorative elements |
| `shimmer` | Left-to-right shimmer | Loading skeleton placeholders |

**The IntersectionObserver JS hook:** Elements with class `fade-in-up` start with `opacity: 0` and `transform: translateY(30px)` applied by JavaScript. The CSS animation class is a fallback — the real animation trigger is JavaScript adding inline styles when the element scrolls into the viewport.

**Navigation bar:** Uses `backdrop-filter: blur(20px)` for the frosted-glass effect (requires a slightly transparent background colour). The gradient brand logo uses a Chrome trick: the gradient is applied to the background of the text element, then the text is made transparent, revealing the gradient behind it:
```css
background: var(--gradient-primary);
-webkit-background-clip: text;
-webkit-text-fill-color: transparent;
```

**Chat interface:**

The chat window has:
- A fixed-height scrollable message container
- User messages: right-aligned, teal background, white text
- Bot messages: left-aligned, light gray background, dark text
- Each message has a slight border-radius creating speech-bubble corners
- The loading indicator: three small circles that bounce in sequence using staggered CSS animation delays

**Symptom suggestion buttons:** Styled as rounded pill buttons (`border-radius: 20px`) with hover state scaling and colour transition. The `'Only these symptoms'` button is intentionally gray to distinguish it from the teal symptom buttons.

**Responsive design:** Media queries adjust the layout at three breakpoints:
- `< 768px` (mobile): full-width columns, smaller text, stacked navigation
- `768px–992px` (tablet): two-column grids
- `> 992px` (desktop): three or four column grids as designed

---

### `static/js/main.js`

All browser-side JavaScript. No external JS frameworks (no React, Vue, etc.) — just vanilla JavaScript using modern ES6+ syntax.

---

#### Page Animation System

Uses the browser's `IntersectionObserver` API to trigger animations as elements scroll into view:

```javascript
const observer = new IntersectionObserver(function(entries) {
    entries.forEach(entry => {
        if (entry.isIntersecting) {
            entry.target.style.opacity = '1';
            entry.target.style.transform = 'translateY(0)';
        }
    });
}, { threshold: 0.1, rootMargin: '0px 0px -50px 0px' });
```

- `threshold: 0.1` — fires when 10% of the element is visible
- `rootMargin: '0px 0px -50px 0px'` — adds a 50px offset so the animation triggers just before the element fully enters the viewport

On page load, all `.fade-in-up` elements are set to invisible with a downward offset. When the observer fires, it sets them back to fully visible and no offset, and the CSS transition (0.6s ease-out) animates the change smoothly.

---

#### `ChatManager` Class

Created once per page load in `chat.html`. Stores the session ID and references to the DOM elements it needs.

**`sendMessage()`:**

1. Gets the message text from the input field
2. Returns immediately if the message is empty
3. Calls `displayMessage(message, 'user')` to show the typed message right away (feels responsive)
4. Clears the input field
5. Calls `showLoadingIndicator()` — a bot message with three bouncing dots
6. Makes a `fetch()` POST request to `/api/process-message/`:
   ```javascript
   fetch('/api/process-message/', {
       method: 'POST',
       headers: { 'Content-Type': 'application/json' },
       body: JSON.stringify({ session_id: this.sessionId, message: message })
   })
   ```
7. When the response arrives:
   - Calls `removeLoadingIndicator()`
   - Calls `displayMessage(data.response, 'bot', data.message_type)`
8. On network error: removes loading, shows an error message

**`displayMessage(message, sender, type)`:**

Creates a new `<div class="message user">` or `<div class="message bot">` element and appends it to the messages container.

For `symptom_suggestion` messages:
1. Extracts bullet point items using regex: `message.match(/• ([^\n]+)/g)`
2. Removes the bullet-point lines from the text (they become buttons instead)
3. Formats the remaining text with `formatMessage()` and sets it as innerHTML
4. Calls `addSymptomButtons()` to append the button group

Scrolls the messages container to the bottom after every message so the latest message is always visible.

**`addSymptomButtons(contentElement, message)`:**

Extracts symptom names from bullet points and creates a button for each:
```javascript
button.addEventListener('click', () => {
    this.inputField.value = symptomName;
    this.sendMessage();
});
```
Clicking a button pre-fills the input with the symptom name and immediately calls `sendMessage()` — the user does not need to press Enter or click Send.

Also adds an "Only these symptoms" gray button that sends the text "only these symptoms" which the bot recognises as "I have no more symptoms to add."

**`formatMessage(message)`:**

Converts simple Markdown-like syntax to HTML:
- `**bold text**` → `<strong>bold text</strong>`
- `__italic text__` → `<em>italic text</em>`
- `[link text](url)` → `<a href="url">link text</a>` — used for the "View Details" links in hospital recommendations
- `\n` → `<br>` — preserves line breaks
- Emoji colour codes (🔴🟠🟡🟢⚪) → wrapped in `<span>` with matching colours for risk level indicators

**`showLoadingIndicator()` / `removeLoadingIndicator()`:**

The loading indicator is a bot message containing a `<div class="loading"></div>` — the CSS makes three pseudo-elements inside it that bounce in sequence. It is given a specific ID (`loadingMessage`) so it can be found and removed once the real response arrives.

---

#### `HospitalManager` Class

Handles hospital interactions that are triggered from the hospital detail template.

**`bookAppointment(hospitalId, formData)`:**

Serialises the appointment form data to JSON and POSTs to `/hospital/api/appointment/`. On success, calls `showNotification('success', message)`. On failure, shows an error notification.

**`submitReview(hospitalId, formData)`:**

Same pattern — POSTs to `/hospital/api/review/`.

**`getSpecialties(hospitalId)`:**

GETs `/hospital/api/<id>/specializations/` and returns the specialization list. Called when the booking modal opens to populate the specialty `<select>` dropdown with the actual specializations for that hospital.

---

#### `showNotification(type, message)`

Creates a toast notification (a small popup in the corner of the screen). The `type` parameter sets the background colour — green for `'success'`, red for `'error'`, blue for `'info'`. The notification auto-removes itself after 3 seconds using `setTimeout`.

---

#### `initMap(lat, lon, hospitalName)`

Called from the hospital detail page template when coordinates exist. Initialises a Leaflet map centred on the given coordinates, adds a tile layer from OpenStreetMap (free, no API key needed), places a marker at the hospital's location, and opens a popup with the hospital name.

---

## 10. A Full User Interaction — Step by Step

This traces every code file involved when a user chats with MediBot.

1. **User navigates to `/chat/`**
   - Django routes to `chatbot_interface()` in `chatbot_app/views.py`
   - A new UUID is generated: `session_id = str(uuid.uuid4())`
   - A `ChatSession` row is created with `conversation_state = 'greeting'`
   - The `signals.py` `initialize_session_data` handler fires (currently no-op)
   - `chat.html` is rendered with the session embedded in it
   - Browser loads the page, creates a `ChatManager(sessionId)` instance

2. **User types "I have a headache and fever" → presses Enter**
   - `ChatManager.sendMessage()` runs
   - User message bubble appears immediately
   - Loading dots appear
   - `fetch('/api/process-message/', { method: 'POST', body: JSON.stringify({...}) })` fires

3. **Server receives POST at `/api/process-message/`**
   - `process_message()` view runs
   - Reads JSON body: `session_id` and `message`
   - Loads the `ChatSession` from the database
   - Calls `ChatbotEngine.process_user_message(session, "I have a headache and fever")`

4. **Inside `process_user_message()`:**
   - `ChatMessage.objects.create(session=session, sender='user', message=...)` — saves to DB
   - `analyze_user_intent()` → `greeting: False`, `direct_hospital_query: False`, no severity/duration
   - `extract_symptoms_from_text("I have a headache and fever")` → finds "Headache" and "Fever" symptom objects
   - Both symptoms are added to `session.symptoms` (ManyToMany)
   - `extract_location_from_text()` → returns `None`
   - State is `'greeting'` → enters the greeting branch
   - Extracted symptoms found → updates state to `'collecting_symptoms'`
   - Calls `generate_contextual_response()`

5. **Inside `generate_contextual_response()`:**
   - 2 symptoms found, so `all_symptoms` has 2 items
   - Calls `suggest_related_symptoms([Headache, Fever])`
   - That function finds diseases associated with Headache + Fever (Flu, Common Cold, COVID-19), then finds their other symptoms: Cough, Sore Throat, Body Aches, Fatigue, etc.
   - Returns response acknowledging "Headache, Fever" and asking if they also have any of: Cough, Sore Throat, Body Aches, Fatigue, Congestion, Runny Nose (as bullet points)
   - Returns `message_type = 'symptom_suggestion'`

6. **Back in `process_user_message()`:**
   - Saves bot response as `ChatMessage`
   - Saves session state
   - Returns `(response_text, 'symptom_suggestion')`

7. **Back in `process_message()` view:**
   - Returns `JsonResponse({ "response": "...", "message_type": "symptom_suggestion" })`

8. **Back in the browser:**
   - `fetch()` promise resolves
   - Loading dots removed
   - `displayMessage(data.response, 'bot', 'symptom_suggestion')` called
   - `addSymptomButtons()` creates blue clickable buttons for Cough, Sore Throat, Body Aches, etc. plus a gray "Only these symptoms" button

9. **User clicks "Body Aches" button**
   - `inputField.value = 'Body Aches'` then `sendMessage()` fires automatically
   - Same flow repeats — "Body Aches" is added to session symptoms

10. **User clicks "Only these symptoms"**
    - Sends "only these symptoms"
    - `generate_contextual_response()` detects the phrase
    - 3 symptoms available → triggers analysis
    - Returns "Understood. Let me analyze your symptoms now..."
    - State changes to `'analyzing_symptoms'`

11. **System runs prediction**
    - `predict_disease([Headache, Fever, Body Aches])` runs
    - For each symptom, queries `DiseaseSymptom` table for associated diseases and strengths
    - Scores accumulated: Influenza scores highest, Common Cold second, COVID-19 third
    - Returns top 5 with confidence percentages

12. **Bot presents prediction**
    - "Based on your symptoms, here are the possible conditions:
      1. 🟠 Influenza (Flu) — 78% confidence (MODERATE risk)"
    - Asks "Where are you located?"

13. **User types "Hyderabad"**
    - `extract_location_from_text("Hyderabad")` detects "Hyderabad"
    - `find_nearby_hospitals(influenza_disease, None, None, "Hyderabad")` runs
    - Finds hospitals in Hyderabad with "General Practice" specialty
    - Returns top 5 sorted by rating

14. **Bot shows hospitals**
    - Formatted list: Apollo Hospitals, KIMS, Yashoda, etc. with addresses, ratings, emergency badges, and "View Details" links

15. **User clicks a "View Details" link**
    - Navigates to `/hospital/1/`
    - `hospital_detail()` view loads the hospital's full data
    - Template renders the Leaflet map, specializations, facilities, reviews
    - "Book Appointment" button visible

16. **User books an appointment**
    - Clicks button → Bootstrap modal opens
    - `HospitalManager.getSpecialties(1)` fetches the specialty list from the API
    - User fills in details and clicks "Confirm"
    - `HospitalManager.bookAppointment(1, formData)` POSTs to `/hospital/api/appointment/`
    - `Appointment` record created in database with `status='confirmed'`
    - Success notification shown

---

## 11. The Disease Prediction Algorithm — Deep Dive

The prediction is not machine learning in the traditional sense. There is no training data, no neural network, no model file. It is a **weighted scoring algorithm** based on hand-curated correlation strengths stored in the database.

### How Scores Are Calculated

Given symptoms: [Fever (strength with Flu = 0.9), Cough (strength with Flu = 0.85), Body Aches (strength with Flu = 0.8)]

For **Influenza**:
```
total_score = 0.9 + 0.85 + 0.8 = 2.55
matching_count = 3
average_correlation = 2.55 / 3 = 0.85
symptom_boost = min((3/5) * 0.2, 0.2) = min(0.12, 0.2) = 0.12
final_confidence = min(0.85 + 0.12, 1.0) = 0.97 = 97%
```

For **Common Cold** (same symptoms, lower correlations — Cold is less severe):
```
total_score = 0.75 + 0.90 + 0.60 = 2.25   ← cough stronger, body aches weaker for cold
average_correlation = 2.25 / 3 = 0.75
symptom_boost = 0.12 (same count)
final_confidence = min(0.75 + 0.12, 1.0) = 0.87 = 87%
```

Influenza wins: 97% vs 87%.

### Why the Symptom Boost Exists

A disease that matches 5 symptoms with moderate correlation should rank higher than a disease that matches 1 symptom with a very high correlation. More symptoms = more certainty. The boost rewards diseases with broader symptom coverage.

### The Upper Bound

The `min(..., 1.0)` cap prevents the algorithm from reporting more than 100% confidence, which would be meaningless.

### The Limitation

The accuracy of this system is entirely dependent on how accurately the correlation strengths in `load_medical_data.py` reflect real-world medicine. If "Fever → Malaria" has `correlation_strength = 0.5` but in the real world fever is an extremely strong indicator of malaria in endemic areas, then the system will underweight malaria predictions compared to a clinically accurate model.

---

## 12. The Conversation State Machine — Deep Dive

The `conversation_state` field on `ChatSession` controls what the chatbot does next. Think of it as a flowchart with six positions.

```
                        ┌─────────────┐
                        │   greeting  │ ← All new sessions start here
                        └──────┬──────┘
             ┌─────────────────┼────────────────────┐
             │                 │                    │
    Direct hospital      Symptoms             General text
    query detected        found              (no symptoms)
             │                 │                    │
             ▼                 ▼                    ▼
     ┌───────────────┐  ┌─────────────────┐  ┌─────────────────┐
     │asking_location│  │collecting_symptoms│  │collecting_symptoms│
     └───────┬───────┘  └────────┬────────┘  └────────┬────────┘
             │                   │                     │
     Location provided     Enough symptoms       More symptoms
             │              (≥2) or user says    added over time
             ▼              "only these"              │
    ┌──────────────────┐          │                   │
    │suggesting_hospitals│◄────────┘◄──────────────────┘
    └────────┬──────────┘
             │
        Feedback
        submitted
             │
             ▼
       ┌──────────┐
       │ completed│
       └──────────┘
```

**`greeting`** — Initial state. The bot decides: is the user asking for hospitals directly? Do they have symptoms? Are they just greeting?

**`collecting_symptoms`** — The bot is gathering symptom information. It keeps suggesting related symptoms and waits for the user to say "only these" or "analyze now" or provide enough symptoms (the threshold is 2).

**`analyzing_symptoms`** — Intermediate state while the bot runs prediction. In practice this resolves in the same request since there is no async processing.

**`asking_location`** — The bot has the prediction but needs the user's city to recommend hospitals. If the user mentioned a city in their message, this state may be skipped.

**`suggesting_hospitals`** — The bot has predicted the disease and found hospitals. It shows them and the conversation is effectively complete.

**`completed`** — Set automatically by the signal when feedback is submitted.

**The reset mechanism:** If the user says "hello" or "hi" while in any non-greeting state, the bot resets: clears all symptoms, clears the predicted disease, clears the location, and returns to `greeting`. This allows starting a new consultation without reloading the page.

---

## 13. First-Time Setup Walkthrough

### Prerequisites

- Python 3.8 or newer installed
- MySQL Server installed and running on port 3306
- MySQL root password set to `root` (or update `settings.py` to match)

### Step 1 — Run `setup.bat`

Double-click the file or run it in a terminal. It:
```
Creates venv\
Activates venv\Scripts\activate.bat
pip install -r requirements.txt
python manage.py setup_database
```

### What `setup_database` does inside

```
1. Reads HOST/PORT/USER/PASSWORD/NAME from settings.py
2. Connects to MySQL as root at 127.0.0.1:3306
3. CREATE DATABASE IF NOT EXISTS medibot_db CHARACTER SET utf8mb4
4. GRANT ALL PRIVILEGES ON medibot_db.* TO 'root'@'127.0.0.1'
5. python manage.py makemigrations  → creates migration files in migrations/
6. python manage.py migrate         → runs migrations, creates all tables:
       chatbot_app_symptom
       chatbot_app_disease
       chatbot_app_diseasesymptom
       chatbot_app_chatsession
       chatbot_app_chatmessage
       chatbot_app_feedback
       chatbot_app_predictionhistory
       hospital_app_hospital
       hospital_app_hospitalspecialization
       hospital_app_hospitalfacility
       hospital_app_hospitalreview
       hospital_app_diseasespecialtymapping
       hospital_app_appointment
       django_session (for session cookies)
       django_admin_log (for admin audit trail)
       auth_user, auth_permission, auth_group (Django auth system)
7. python manage.py load_medical_data  → inserts 52+ diseases, 60+ symptoms
8. python manage.py load_hospitals     → inserts 146+ hospitals
```

### Step 2 — Start the Server

```bash
python manage.py runserver
```

### Step 3 — Open in Browser

```
http://127.0.0.1:8000/       ← Home page
http://127.0.0.1:8000/admin/ ← Admin panel (needs superuser)
```

### Create Admin User (Optional)

```bash
python manage.py createsuperuser
```

Then log in at `/admin/` to manage diseases, hospitals, view chat sessions, read feedback.

---

## 14. Database Relationships Explained

```
Symptom ──────────────────────────────────────────────┐
   │                                                   │
   │ many-to-many through DiseaseSymptom               │ many-to-many
   │                                                   │
Disease ──── specialty_required ─────────────────────► Hospital
   │                                                   │
   │ ForeignKey (SET_NULL)                             │ ForeignKey (CASCADE)
   │                                                   │
ChatSession ─── symptoms ──► Symptom (many-to-many)   HospitalSpecialization
   │
   │ ForeignKey (CASCADE, related_name='messages')
   │
ChatMessage

ChatSession ──── ForeignKey (CASCADE)
   │
PredictionHistory

ChatSession ──── OneToOne (CASCADE)
   │
Feedback

Hospital ──── ForeignKey (CASCADE, related_name='reviews')
   │
HospitalReview

Hospital ──── ForeignKey (CASCADE, related_name='facilities')
   │
HospitalFacility

Hospital ──── ForeignKey (CASCADE, related_name='appointments')
   │
Appointment
```

**`CASCADE`** on a ForeignKey means: if the parent is deleted, all children are automatically deleted too. So if a `ChatSession` is deleted, all its `ChatMessage` rows and `PredictionHistory` rows are deleted automatically.

**`SET_NULL`** on a ForeignKey means: if the parent is deleted, the child row is kept but the foreign key field is set to NULL. Used on `ChatSession.predicted_disease` — if a Disease record is removed from the database, existing chat sessions are not deleted; they just lose their disease reference.

**`related_name`** gives you a reverse accessor. `hospital.reviews.all()` works because `HospitalReview.hospital` has `related_name='reviews'`. Without it you'd have to write `hospital.hospitalreview_set.all()`.

---

## 15. Important Limitations and Notes

**Not real medical diagnosis.** The system uses a weighted scoring algorithm against pre-programmed correlations. It has no access to lab data, imaging, patient history, or any clinical information. The results are suggestions for informational purposes only. Every page prominently displays a disclaimer.

**Hardcoded database credentials.** Username `root`, password `root` are in `settings.py`, `manage.py`, and the setup commands. This is appropriate for local development only. Before any public deployment, these must be moved into environment variables and never committed to version control.

**Hardcoded `SECRET_KEY`.** The Django secret key is committed to the repository as a placeholder. For production it must be a genuinely random string stored in an environment variable.

**`DEBUG = True`.** Must be `False` in production. In debug mode, Django shows full stack traces to anyone who triggers an error — including database structure and environment details. That is a serious security risk on a public server.

**No user authentication on chat.** Sessions are tracked by UUID cookies. Anyone can open the chat. The `user` field in `ChatSession` is optional so anonymous use is by design.

**Region-specific.** The hospital database only covers Telangana and Andhra Pradesh. The location detection knows only cities and districts from those states. A user in Delhi, Mumbai, or Chennai will find no hospitals.

**No real-time ML.** There is no external API call for prediction. No OpenAI, no TensorFlow, no scikit-learn. The "AI" is entirely the weighted correlation database and text-matching logic written in plain Python. Adding real ML would require training data, a model training pipeline, and model serving infrastructure.

**Hospital images are placeholders.** The `image_url` fields are set to `via.placeholder.com` URLs. Real hospital photographs would need to be sourced and uploaded.

**`DEBUG print()` statements in production.** `views.py` contains several `print(f"DEBUG: ...")` calls that would spam a production server's logs. These should be replaced with `logging.debug()` calls before deployment.

---

## 16. Quick Reference — Every File in One Table

| File | Category | One-Line Purpose |
|---|---|---|
| `manage.py` | Root | Django CLI tool; auto-creates MySQL database before any command runs |
| `requirements.txt` | Root | All Python package dependencies |
| `setup.bat` | Root | One-click first-time setup for Windows (venv + packages + database + data) |
| `run_medibot.bat` | Root | One-click daily server start for Windows |
| `medibot/settings.py` | Config | All project settings: database, apps, middleware, paths, security |
| `medibot/urls.py` | Config | Master URL router — maps URL prefixes to each app's url file |
| `medibot/wsgi.py` | Config | Entry point for traditional (synchronous) production web servers |
| `medibot/asgi.py` | Config | Entry point for async production web servers |
| `chatbot_app/models.py` | Chatbot | Database tables: Symptom, Disease, DiseaseSymptom, ChatSession, ChatMessage, Feedback, PredictionHistory |
| `chatbot_app/views.py` | Chatbot | The complete AI engine (ChatbotEngine class) plus all chat page and API view functions |
| `chatbot_app/urls.py` | Chatbot | URL-to-view mapping for chatbot pages and APIs |
| `chatbot_app/admin.py` | Chatbot | Configures how chatbot data appears in the Django admin panel |
| `chatbot_app/apps.py` | Chatbot | App metadata; triggers signal registration by importing signals.py in ready() |
| `chatbot_app/signals.py` | Chatbot | Automatically marks chat sessions as completed when user submits feedback |
| `chatbot_app/management/commands/load_medical_data.py` | Chatbot | Seeds 52+ diseases, 60+ symptoms, and disease-symptom correlation strengths |
| `chatbot_app/management/commands/setup_database.py` | Chatbot | Full automated first-time setup: create DB → migrate → load medical data → load hospitals |
| `hospital_app/models.py` | Hospital | Database tables: Hospital, HospitalSpecialization, HospitalFacility, HospitalReview, DiseaseSpecialtyMapping, Appointment |
| `hospital_app/views.py` | Hospital | Hospital list, detail, disease-based search, booking, review submission, location autocomplete |
| `hospital_app/urls.py` | Hospital | URL-to-view mapping for hospital pages and APIs |
| `hospital_app/admin.py` | Hospital | Configures how hospital data appears in the admin panel; uses inline editors for specializations and facilities |
| `hospital_app/apps.py` | Hospital | App metadata |
| `hospital_app/management/commands/load_hospitals.py` | Hospital | Loads 146+ real hospitals in Telangana and Andhra Pradesh with full data |
| `hospital_app/management/commands/load_all_district_hospitals.py` | Hospital | Adds government/district hospitals for all 59 districts; skip-duplicates safe |
| `templates/base.html` | Templates | Shared site layout: navbar, footer, all CDN imports, content block slot |
| `templates/chatbot/index.html` | Templates | Home page: hero section, feature grid, how-it-works preview |
| `templates/chatbot/chat.html` | Templates | Chat interface: message bubbles, session ID embedding, symptom tips modal |
| `templates/chatbot/about.html` | Templates | Static about page |
| `templates/chatbot/how_it_works.html` | Templates | Static system explanation page |
| `templates/chatbot/symptom_list.html` | Templates | Browse all symptoms grouped by category |
| `templates/chatbot/disease_detail.html` | Templates | Full disease info, symptoms with correlation bars, related hospitals |
| `templates/hospital/hospital_list.html` | Templates | Paginated hospital browser with search and filter dropdowns |
| `templates/hospital/hospital_detail.html` | Templates | Full hospital page: map, specializations, facilities, reviews, appointment booking modal |
| `templates/hospital/hospital_by_disease.html` | Templates | Hospitals filtered for a specific disease |
| `templates/hospital/emergency_hospitals.html` | Templates | 24/7 emergency hospitals only, with number-108 callout |
| `templates/hospital/featured_hospitals.html` | Templates | Featured/premium hospitals |
| `static/css/style.css` | Static | Complete site styling: CSS variables design system, animations, chat bubbles, responsive layout |
| `static/js/main.js` | Static | All browser JavaScript: ChatManager class, HospitalManager class, animations, map initialisation, notifications |
