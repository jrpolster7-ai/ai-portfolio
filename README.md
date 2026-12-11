# Joe Polster: AI Portfolio

A Django website that showcases the AI and automation projects I built as a Finance and Management Information Systems student at Baylor University.

**Live site:** https://joe-polster-ai-portfolio-r2n9.onrender.com

![Machine learning project visual](static/img/projects/machine-learning.png)

## Projects featured

| Project | What it does | Tools |
|---|---|---|
| **Chatbot** | "Joe in a Nutshell": answers questions about me, trained on my resume, transcript, and background | Chatbase |
| **n8n Agent Workflow** | Four AI agents turn a handyman company's customer requests into itemized estimates with proposed appointment times, then email the customer | n8n, OpenAI, Google Sheets, Gmail, JavaScript |
| **LangChain Agent** | A chat agent that searches live job listings and saves new results to a Google Sheet | Python, LangChain, OpenAI, Adzuna API, Google Sheets API |
| **Google AI Studio Media** | A realistic AI-generated movie trailer with matching posters (group project; I was chief director) | Google Gemini, Descript, Canva |
| **Machine Learning** | Two classification and two regression models, including a California housing price model | scikit-learn, pandas, Matplotlib, Seaborn |
| **Pickleball Tournament** | "Dinkology": organizes tournaments for the Waco Regional Tennis and Fitness Center, from sign-up to the final bracket | Claude Code, Django, PostgreSQL, HTMX, Tailwind CSS |

Each project has its own page with the business problem, tools, key features, my role, my biggest challenge, what I learned, a screenshot or video, and links.

## Site features

- **Pages:** Home, About, Projects (filterable by category), a detail page for each project, Skills, Resume (with PDF download), and Contact.
- **Database-driven content:** projects, skills, and resume entries are Django models, loaded from one YAML file.
- **Contact form:** messages are validated and saved to the database. A hidden "honeypot" field quietly discards simple spam bots.
- **Authentication:** a login-protected, staff-only inbox for reading, marking, and deleting contact messages.
- **Live demos:** the chatbot can be opened from any page, and the trailer plays in the page.
- **Responsive design:** Bootstrap 5, checked on phone and desktop layouts.
- **Tested:** 24 automated tests cover every page, the contact form, inbox access rules, and the content itself.

## Tech stack

- **Backend:** Python 3.13, Django 5.2 (LTS)
- **Frontend:** Django templates, Bootstrap 5, Bootstrap Icons
- **Database:** PostgreSQL on Render (selected through `DATABASE_URL`), SQLite for local development
- **Production:** Gunicorn, WhiteNoise for static files, hosted on Render

## How it's organized

```
config/                 Django settings and top-level URLs
portfolio/
  models.py             Project, Skill, Experience, ContactMessage
  views.py              Page views, contact form, staff inbox
  forms.py              Contact form with spam trap
  tests.py              Automated tests
  management/commands/
    seed_portfolio.py   Loads content/portfolio.yaml into the database
content/portfolio.yaml  All site content: projects, skills, resume
templates/              HTML templates (base layout, pages, login, error pages)
static/                 CSS, project images, resume PDF
```

### Why the content lives in a YAML file

All portfolio content is kept in `content/portfolio.yaml` and loaded with one command. This keeps the content in version control, makes it easy to edit in one place, and means a fresh deployment always rebuilds the same content. The loader is safe to run repeatedly: it updates existing entries, adds new ones, and removes anything deleted from the file.

## Run it locally

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows  (macOS/Linux: source .venv/bin/activate)
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_portfolio
python manage.py createsuperuser   # to log in and read contact messages
python manage.py runserver
```

Then open http://127.0.0.1:8000/. Run the tests with `python manage.py test`.

## Configuration

Settings come from environment variables, so no secrets are stored in the code.

| Variable | Purpose |
|---|---|
| `SECRET_KEY` | Django secret key (required in production) |
| `DEBUG` | `True` or `False`. Defaults to `False` on Render, `True` locally |
| `DATABASE_URL` | PostgreSQL connection string. If it's missing, SQLite is used |

## Deployment (Render)

`render.yaml` defines a PostgreSQL database and the web service, and connects them through `DATABASE_URL`. `build.sh` runs on every deploy: it installs packages, collects static files, applies migrations, loads the content, and creates the staff login from the `DJANGO_SUPERUSER_*` environment variables. Contact messages are stored in PostgreSQL, so they survive redeploys.

In production the site redirects to HTTPS, uses secure cookies, sends HSTS headers, and passes Django's `check --deploy`.

## About me

I'm a Finance and MIS student at Baylor University (BBA, May 2027) looking for roles in project management or finance.

[LinkedIn](https://www.linkedin.com/in/joe-polster/) · joe_polster1@baylor.edu
