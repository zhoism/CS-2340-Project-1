# Job Board — CS 2340 Second Project

A Django web app connecting early-career **Job Seekers** with **Recruiters**, moderated by
**Administrators**. 

---

## Quick start

```bash
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate           # builds the local SQLite database
python manage.py createsuperuser   # optional: an account that can open /admin/
python manage.py runserver         # http://127.0.0.1:8000/
python manage.py test              # 4 tests, should say OK
```

---

## What exists so far

Right now, there's not much, just a very basic structure. Here's what's here so far


| You can... | URL |
|---|---|
| See a home page | `/` |
| Sign up as a Job Seeker or Recruiter | `/accounts/signup/` |
| Log in / log out | `/accounts/login/`, logout button in the header |
| Manage users as staff | `/admin/` |

---

## Architecture

### The big picture

Similar model to first project

```
URL  →  view  →  (form)  →  model / database  →  template  →  browser
```

generic flow of information. 

- **URLs** map a path like `/accounts/signup/` to a Python function.
- **Views** are those functions. They read the request, talk to models, and pick a template.
- **Forms** validate user input and turn it into model instances.
- **Models** are Python classes that Django turns into database tables.
- **Templates** are HTML with placeholders. All of ours extend one shared `base.html`.

I've added basic documentation to a good amount of the functions. Just a small sentence. 
### Project vs. apps

```
jobboard/        the PROJECT — one per site. Settings and the root URL table.
accounts/        an APP — one per feature area. Owns its models, views, forms, urls, tests.
templates/       shared HTML. base.html is the shell; each app has a subfolder.
static/          CSS (and later JS/images).
```

A Django project is a container; apps are the feature modules inside. Every app manages their own urls.

```
accounts/       users, roles, signup, login              ← exists
profiles/       job seeker profile, privacy settings     ← stories 1, 5
jobs/           postings, search, map pins               ← stories 2, 7–9, 11, 18
applications/   apply, status tracking, pipeline         ← stories 3, 4, 13, 20
moderation/     admin tools, reports, CSV export         ← stories 21–24
```

- rough outlinefor where'd the stories fit in well ^

### custom User with a role

There was one design decision I made already, which is that I extended the "User" model from Django.
A typical user class has username, email, and password. I added a single "role" field which can be
job_seeker, recruiter, or admin. 

These roles drive permission, admins have everything, job seekers just look, and job recruiters can do their own thing


## Adding a story (the pattern to copy)

Every story is the same shape. Using story 11, "Recruiter posts a job" as an example:

1. `python manage.py startapp jobs` → add `'jobs'` to `INSTALLED_APPS`
2. Model in `jobs/models.py` with a `ForeignKey` to `settings.AUTH_USER_MODEL`
3. `makemigrations` + `migrate`
4. A `ModelForm` in `jobs/forms.py`
5. A view in `jobs/views.py` (same GET/POST shape as `accounts.views.signup`)
6. Routes in `jobs/urls.py`, included from `jobboard/urls.py`
7. A template in `templates/jobs/` that `{% extends "base.html" %}`
8. Register the model in `jobs/admin.py`
9. One test that posts the form and checks the row exists

Gate the view by role (`if not request.user.is_recruiter: …`).

---

## Workflow

- Branch from `main`: `git checkout -b yourname/short-task`. One story per branch.
- Open a PR, get a teammate review, then merge. **Never push straight to `main`.**
- Run `python manage.py test` before pushing.
