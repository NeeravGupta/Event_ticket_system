Tool: Claude (claude.ai), session 1
Keep it small enough that you can explain every file:

Backend: FastAPI, SQLite and SQLAlchemy, in sync code (no async)
Auth: JWT with PyJWT, passwords hashed with bcrypt
Tests: pytest
Frontend: React and Tailwind, using plain useState and fetch (no Redux)
Skip: Alembic, Docker and repository layers
backend/
  app/
    main.py       # app setup
    database.py   # DB connection
    models.py     # User, Event, Booking
    schemas.py    # request validation
    auth.py       # hashing, JWT, admin check
    services.py   # booking rules
    routes.py     # endpoints
  tests/
frontend/

Likely questions

Question	Your answer
Why FastAPI?	Built-in validation, automatic API docs, easy testing.
Why SQLite?	It's a persistent database with no server setup. For heavy concurrent writes I'd move to PostgreSQL.
How do you prevent overselling?	One conditional update: reduce seats only WHERE seats_available >= tickets. If no row changes, reject the booking.
How does JWT work?	Login returns a signed, expiring token. The server verifies it on each protected request.
Why a services file?	It keeps business rules separate from HTTP handling.
Why store total_price?	Later price changes mustn't alter old bookings.
What is TDD?	Write a failing test, make it pass, then clean up.

We'll build one feature at a time: test, code, then you explain it back to me before committing. That's your interview practice. First up is user registration.

lets go

Step 1 is in step1-register-red.zip: the project setup and three registration tests. All three fail here with the endpoint still missing, which is your red stage.

Unzip it into a new folder, copy your unedited chat history into prompts/, then run:

bash
git init
cd backend
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
pytest                         # expect 3 failures

cd ..
git add .gitignore backend/requirements.txt backend/pytest.ini backend/app backend/tests/conftest.py prompts
git commit -m "chore: set up FastAPI project and test harness


Co-authored-by: Claude <AI@users.noreply.github.com>"

git add backend/tests/test_auth.py
git commit -m "test: add failing tests for user registration


Co-authored-by: Claude <AI@users.noreply.github.com>"

Be ready to explain

conftest.py: each test gets its own temporary database, so tests can't affect each other or your real data.
dependency_overrides: swaps the real database for the test one without changing app code.
201 / 409: resource created / conflicts with existing data.
The role test: stops anyone from registering themselves as admin.

Once you've committed, send me the pytest summary and tell me in your own words why we wrote the tests first. Then we'll write the code to make them pass (green).

Step1 register red
ZIP
Step 1 is in step1-register-red.zip: the project setup and three registration tests. All three fail here with the endpoint still missing, which is your red stage.

Unzip it into a new folder, copy your unedited chat history into prompts/, then run:

????whatt

Let's just do one small thing: run the tests and watch them fail.

I wrote 3 tests for "register a user", but not the registration code yet. So they should fail. In TDD that's called red. Next we write the code, and they pass (green).

Download step1-register-red.zip and extract it into a new folder, for example ticket-booking.
Open that folder in VS Code, then open a terminal (Terminal → New Terminal).
Run these one line at a time (Windows):
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
pytest

At the end you should see 3 failed. That means it worked.

Leave Git and the prompts/ folder for after this. If any line shows a different error, paste it here. On Mac or Linux, the third line is source .venv/bin/activate.

PS C:\Users\neera_gdr\Event_Ticket\step1-register-red\backend\app> cd backend
cd : Cannot find path 'C:\Users\neera_gdr\Event_Ticket\step1-r
egister-red\backend\app\backend' because it does not exist.
At line:1 char:1
+ cd backend
+ ~~~~~~~~~~
    + CategoryInfo          : ObjectNotFound: (C:\Users\neera 
   _...end\app\backend:String) [Set-Location], ItemNotFoundE  
  xception
    + FullyQualifiedErrorId : PathNotFound,Microsoft.PowerShe 
   ll.Commands.SetLocationCommand

PS C:\Users\neera_gdr\Event_Ticket\step1-register-red\backend\app> python -m venv .venv
PS C:\Users\neera_gdr\Event_Ticket\step1-register-red\backend\app> .venv\Scripts\activate
(.venv) PS C:\Users\neera_gdr\Event_Ticket\step1-register-red\backend\app> pip install -r requirements.txt
ERROR: Could not open requirements file: [Errno 2] No such file or directory: 'requirements.txt'
WARNING: You are using pip version 21.2.3; however, version 26.3.1 is available.
You should consider upgrading via the 'C:\Users\neera_gdr\Event_Ticket\step1-register-red\backend\app\.venv\Scripts\python.exe -m pip install --upgrade pip' command.
(.venv) PS C:\Users\neera_gdr\Event_Ticket\step1-register-red\backend\app> pytest

Removing the venv folder inside app.

You're just one folder too deep: you're in backend\app, and the commands need to run from backend. Nothing is broken.

If pytest is still running, press Ctrl+C. Then run these one at a time:

deactivate
Remove-Item -Recurse -Force .venv
cd ..
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
pytest

The first three lines remove the .venv created in the wrong folder and move you up to backend. Before the python line, your prompt should end in \backend>.

You can ignore the pip upgrade warning. You should see 3 failed at the end; if you get anything else, paste the last 10 or so lines.

(.venv) PS C:\Users\neera_gdr\Event_Ticket> cd step1-register-red (.venv) PS C:\Users\neera_gdr\Event_Ticket\step1-register-red> cd backend >> python -m venv .venv >> .venv\Scripts\activate >> pip install -r requirements.txt >> pytest Requi
PASTED

Your setup is fine. This is a known bug where pytest 9.2.0 crashes before collecting tests on early Python 3.10 releases such as 3.10.0. Using pytest 9.1.1 avoids it.
fix(ci): upgrade Python 3.10 image to avoid pytest NodeId startup failure by senanurcetin · Pull Request #1117 · feature-engine/feature_engine · GitHub
 +2

You're already in the right folder, so run these one at a time:

(Get-Content requirements.txt) -replace '^pytest$', 'pytest==9.1.1' | Set-Content requirements.txt
pip install -r requirements.txt
pytest

The first line pins that version in requirements.txt, so anyone else running your project gets it too. You should now see 3 failed, which is the result we want.

If the interviewer asks why pytest is pinned: "9.2.0 crashed on my Python 3.10, so I pinned 9.1.1."

FAILED tests/test_auth.py::test_register_creates_user_without_exposing_password - assert 404 == 201
FAILED tests/test_auth.py::test_register_rejects_duplicate_email - assert 404 == 409
FAILED tests/test_auth.py::test_register_cannot_choose_admin_role - assert 404 == 201
=========================================== 3 failed, 2 warnings in 0.36s

That's red ✅. All three get 404 because the register endpoint doesn't exist yet.

Commit it now, before we write any code. Run these one at a time:

cd ..
git init
git add .gitignore backend/requirements.txt backend/pytest.ini backend/app backend/tests/conftest.py
git commit -m "chore: set up FastAPI project and test harness" -m "Co-authored-by: Claude <AI@users.noreply.github.com>"
git add backend/tests/test_auth.py
git commit -m "test: add failing tests for user registration" -m "Co-authored-by: Claude <AI@users.noreply.github.com>"
git log --oneline

You should see two commits. We'll add your chat history to prompts/ later; just don't lose or edit it.

If asked "why write tests first?", you can say: "The test defines what the code should do, and seeing it fail first proves it's actually checking something."

Send me the git log output and we'll go green: a user model, password hashing and the register endpoint.

Initialized empty Git repository in C:/Users/neera_gdr/Event_Ticket/step1-register-red/.git/
warning: in the working copy of '.gitignore', LF will be replaced by CRLF the next time Git touches it
warning: in the working copy of 'backend/app/.ipynb_checkpoints/database-checkpoint.py', LF will be replaced by CRLF the next time Git touches it
warning: in the working copy of 'backend/app/.ipynb_checkpoints/main-checkpoint.py', LF will be replaced by CRLF the next time Git touches it
warning: in the working copy of 'backend/app/database.py', LF will be replaced by CRLF the next time Git touches it
warning: in the working copy of 'backend/app/main.py', LF will be replaced by CRLF the next time Git touches it
warning: in the working copy of 'backend/pytest.ini', LF will be replaced by CRLF the next time Git touches it
warning: in the working copy of 'backend/tests/conftest.py', LF will be replaced by CRLF the next time Git touches it
[master (root-commit) 16ce8a4] chore: set up FastAPI project and test harness
 10 files changed, 89 insertions(+)
 create mode 100644 .gitignore
 create mode 100644 backend/app/.ipynb_checkpoints/__init__-checkpoint.py
 create mode 100644 backend/app/.ipynb_checkpoints/database-checkpoint.py
 create mode 100644 backend/app/.ipynb_checkpoints/main-checkpoint.py
 create mode 100644 backend/app/__init__.py
 create mode 100644 backend/app/database.py
 create mode 100644 backend/app/main.py
 create mode 100644 backend/pytest.ini
 create mode 100644 backend/requirements.txt
 create mode 100644 backend/tests/conftest.py
warning: in the working copy of 'backend/tests/test_auth.py', LF will be replaced by CRLF the next time Git touches it
[master 06372f1] test: add failing tests for user registration
 1 file changed, 24 insertions(+)
 create mode 100644 backend/tests/test_auth.py
06372f1 (HEAD -> master) test: add failing tests for user registration
16ce8a4 chore: set up FastAPI project and test harness
(.venv) PS C:\Users\neera_gdr\Event_Ticket\step1-register-red>

Both commits are in. One cleanup first: Jupyter's hidden .ipynb_checkpoints copies got committed too. I'll give you the fix along with the green code.

step2-register-green.zip makes all three tests pass in my environment.

1. Remove the checkpoint files (from the step1-register-red folder):

Add-Content .gitignore ".ipynb_checkpoints/"
git rm -r --cached backend/app/.ipynb_checkpoints
git add .gitignore
git commit -m "chore: stop tracking Jupyter checkpoint files" -m "Co-authored-by: Claude <AI@users.noreply.github.com>"

2. Add the code. Extract the zip so its app folder merges into backend\app, and choose Replace for main.py. In the "Extract All" box, set the destination to your backend folder. Then:

cd backend
pytest

3. When you see 3 passed, commit:

git add app/main.py app/models.py app/schemas.py app/auth.py app/services.py app/routes.py
git commit -m "feat: add user registration" -m "Co-authored-by: Claude <AI@users.noreply.github.com>"

How a request flows

routes.py receives it → schemas.py validates it → services.py creates the user → auth.py hashes the password → models.py maps it to the table.

Likely questions

Why hash with bcrypt? If the database leaks, plain passwords aren't exposed. Bcrypt is salted and deliberately slow to crack.
How are duplicates blocked? The email column is unique, so the database rejects them even if two requests arrive together.
Why can't someone register as admin? The request schema has no role field, so it's ignored and defaults to user.

Before you commit, open services.py and tell me in your own words what register_user does. Next is login with JWT, tests first.

Step2 register green
ZIP

git commit -m "feat: add user registration" -m "Co-authored-by: Claude <AI@users.noreply.github.com>"

warning: in the working copy of 'backend/app/main.py', LF will be replaced by CRLF the next time Git touches it
warning: in the working copy of 'backend/app/auth.py', LF will be replaced by CRLF the next time Git touches it
warning: in the working copy of 'backend/app/models.py', LF will be replaced by CRLF the next time Git touches it
warning: in the working copy of 'backend/app/routes.py', LF will be replaced by CRLF the next time Git touches it
warning: in the working copy of 'backend/app/schemas.py', LF will be replaced by CRLF the next time Git touches it
warning: in the working copy of 'backend/app/services.py', LF will be replaced by CRLF the next time Git touches it
[master 1b54538] feat: add user registration
 6 files changed, 88 insertions(+), 1 deletion(-)
 create mode 100644 backend/app/auth.py
 create mode 100644 backend/app/models.py
 create mode 100644 backend/app/routes.py
 create mode 100644 backend/app/schemas.py
 create mode 100644 backend/app/services.py
(.venv) PS C:\Users\neera_gdr\Event_Ticket\step1-register-red\backend>

Registration is done: red → green is now in your history ✅. The line-ending warnings are harmless.

Next is login, tests first. Open backend\tests\test_auth.py, paste this at the bottom and save:

python


def test_login_returns_token(client):
    client.post("/api/auth/register", json=USER)

    response = client.post("/api/auth/login", json=USER)

    assert response.status_code == 200
    assert response.json()["token_type"] == "bearer"
    assert response.json()["access_token"]


def test_login_rejects_wrong_password(client):
    client.post("/api/auth/register", json=USER)

    response = client.post("/api/auth/login", json={**USER, "password": "wrong-pass"})

    assert response.status_code == 401


def test_login_rejects_unknown_email(client):
    response = client.post("/api/auth/login", json=USER)

    assert response.status_code == 401

Then run:

pytest

You should see 3 failed, 3 passed. If so, commit:

git add tests/test_auth.py
git commit -m "test: add failing tests for login" -m "Co-authored-by: Claude <AI@users.noreply.github.com>"

One question to answer: why should a wrong password and an unknown email both return the same 401? Interviewers like this one, so try it in your own words and send it with your test result.

=================== 3 failed, 3 passed, 2 warnings in 2.23s ===================
(.venv) PS C:\Users\neera_gdr\Event_Ticket\step1-register-red\backend> git add tests/test_auth.py

git commit -m "test: add failing tests for login" -m "Co-authored-by: Claude <AI@users.noreply.github.com>"

warning: in the working copy of 'backend/tests/test_auth.py', LF will be replaced by CRLF the next time Git touches it
[master f5c77e0] test: add failing tests for login
 1 file changed, 25 insertions(+)
(.venv) PS C:\Users\neera_gdr\Event_Ticket\step1-register-red\backend>

Red is committed. Here's the code to turn it green.

step3-login-green.zip passes all six tests here. Extract it into your backend folder as before, choosing Replace for all four files, then run:

pytest

When you see 6 passed:

git add app/auth.py app/services.py app/schemas.py app/routes.py
git commit -m "feat: add login with JWT" -m "Co-authored-by: Claude <AI@users.noreply.github.com>"

Likely questions

Why the same 401 for a wrong password and an unknown email? Different messages would let an attacker find out which emails are registered. (Registration's 409 still reveals this, a trade-off worth admitting if asked.)
What's inside the token? The user's ID and an expiry time. It's signed but not encrypted, so no secrets go in it.
How is the password checked? bcrypt.checkpw hashes the attempt with the stored salt and compares. Nothing is ever decrypted.
What about the default SECRET_KEY? It's only for local use. A deployed app must set it as an environment variable, or anyone who reads the code could forge tokens.

Next is protecting endpoints: the token check and the admin-only rule, tested through "create event". Send me the 6 passed result, plus your own one-line answer to the first question.

Step3 login green
ZIP

======================================================= 6 passed, 2 warnings in 2.42s ========================================================
(.venv) PS C:\Users\neera_gdr\Event_Ticket\step1-register-red\backend> git add app/auth.py app/services.py app/schemas.py app/routes.py

git commit -m "feat: add login with JWT" -m "Co-authored-by: Claude <AI@users.noreply.github.com>"

warning: in the working copy of 'backend/app/auth.py', LF will be replaced by CRLF the next time Git touches it
warning: in the working copy of 'backend/app/routes.py', LF will be replaced by CRLF the next time Git touches it
warning: in the working copy of 'backend/app/schemas.py', LF will be replaced by CRLF the next time Git touches it
warning: in the working copy of 'backend/app/services.py', LF will be replaced by CRLF the next time Git touches it
[master 99277e7] feat: add login with JWT
 4 files changed, 54 insertions(+), 3 deletions(-)
(.venv) PS C:\Users\neera_gdr\Event_Ticket\step1-register-red\backend>

Login is done ✅. Next are protected endpoints, red first.

Extract step4-events-red.zip into your backend folder (Replace conftest.py), then run:

pytest

You should see 4 failed, 6 passed. Then commit:

git add tests/conftest.py tests/test_events.py
git commit -m "test: add failing tests for creating events" -m "Co-authored-by: Claude <AI@users.noreply.github.com>"

What the tests say

Who	Result
Admin	201 created
Normal user	403 forbidden
Not logged in	401 unauthorised
Repeated event code	409 conflict

Likely questions

401 vs 403? 401 means "I don't know who you are". 403 means "I know who you are, but you're not allowed".
What is a fixture? Reusable test setup. admin_headers registers and logs in an admin so each test doesn't repeat it.
How is an admin created? Directly in the database, never through the API. We'll add a small seed script for the real app.

Send me the result and I'll give you the green code.

Step4 events red
ZIP

done

Here's the green code.

step5-events-green.zip passes all 10 tests here. Extract it into backend, Replace all five files, then run:

pytest

When you see 10 passed:

git add app/models.py app/schemas.py app/auth.py app/services.py app/routes.py
git commit -m "feat: add admin-only event creation" -m "Co-authored-by: Claude <AI@users.noreply.github.com>"

The access check, in order

The request carries Authorization: Bearer <token>.
get_current_user verifies the signature and expiry, then loads the user. If that fails, it returns 401.
require_admin checks the role. If the user isn't an admin, it returns 403.

Likely questions

What is Depends? FastAPI runs that function before the endpoint, so the auth check is written once and reused.
Where is the role read from? The database, not the token, so a role change takes effect immediately.
How are times handled? The API requires a time zone, converts to UTC for storage and returns UTC.
Why is the price an integer? To avoid float rounding errors. I've assumed whole rupees.

This version doesn't yet reject blank names or negative prices and seats; we'll add those tests with event update and delete. After the commit, send me the result and we'll do list and search.

Step5 events green
ZIP

done

Event creation is committed. Next are list and search, red first.

Extract step6-search-red.zip into backend (it only adds one new test file), then run:

pytest

You should see 10 failed, 10 passed. These tests create several events each time, so they run slower, which is normal. Then commit:

git add tests/test_event_search.py
git commit -m "test: add failing tests for listing and searching events" -m "Co-authored-by: Claude <AI@users.noreply.github.com>"

What the tests cover

List: only upcoming events, soonest first. The test data includes a past event that must not appear.
Search: name, venue, category, price range and date range, plus combined filters.
Login: both endpoints require it.

Decisions to be ready to defend

Past events are hidden from list and search, because the product is "upcoming events".
Name and venue match partially, ignoring letter case, so "python" finds "Python Conference".
The end date is inclusive: date_to=2030-02-01 includes events that day.

Send me the result and we'll make them green.

Step6 search red
ZIP

-- Docs: https://docs.pytest.org/en/stable/how-to/capture-warnings.html
======================================= short test summary info =======================================
ERROR step1-register-red/backend/tests - ModuleNotFoundError: No module named 'sqlalchemy'
!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!! Interrupted: 1 error during collection !!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!
===================================== 1 warning, 1 error in 1.63s =====================================
PS C:\Users\neera_gdr\Event_Ticket>

Nothing is broken. You ran pytest from Event_Ticket, outside your project, and your virtual environment isn't active (the (.venv) is missing from your prompt).

Run these one at a time:

cd step1-register-red\backend
.venv\Scripts\activate
pytest

Your prompt should now start with (.venv) and end in \backend>. You should then see 10 failed, 10 passed.

You'll need these two lines at the start of every work session, so it's worth remembering them.

yess

Here's the green code.

step7-search-green.zip passes all 20 tests here. Extract it into backend, Replace both files, then run:

pytest

When you see 20 passed:

git add app/services.py app/routes.py
git commit -m "feat: add upcoming events list and search" -m "Co-authored-by: Claude <AI@users.noreply.github.com>"

How it works

search_events starts with "events that haven't started yet", then adds one WHERE condition for each filter that was given. Filters you leave out are skipped, so filters combine naturally. The same function serves both endpoints: list is just search with no filters.

Likely questions

Why is /events/search declared before /events/{id}? Otherwise FastAPI would treat "search" as an event ID. We'll add the {id} routes next.
Why autoescape=True? So a % or _ typed by a user is matched literally, not as a wildcard.
Why filter in SQL, not Python? The database does the filtering, so the app never loads every event into memory.
What time zone do date filters use? UTC. A limitation I'd mention honestly.

Send me the result, then we'll do update and delete (admin only), including validation for blank names and negative prices or seats.

Step7 search green
ZIP

done

Search is committed. Now update, delete and validation, red first.

Extract step8-manage-events-red.zip into backend (it adds one new test file), then run:

pytest

You should see 11 failed, 22 passed. Then commit:

git add tests/test_event_management.py
git commit -m "test: add failing tests for event update, delete and validation" -m "Co-authored-by: Claude <AI@users.noreply.github.com>"

Two tests ("update unknown event" and "delete unknown event") already pass, but only because the routes don't exist yet, so FastAPI answers 404 by itself. They become meaningful once the routes exist. Mention that if asked about green-by-accident tests.

Design decisions to defend

Validation: blank names or codes, negative prices and negative seats get 422. Free events (price 0) and zero seats are allowed.
Update never changes seats. Suppose an admin opens an edit form showing 100 seats and someone books 5 meanwhile. Saving the form would reset seats to 100. Seats change only through bookings and add-seats, so there's one safe path.
Updating with an event's own code is allowed, but another event's code gets 409.
Delete returns 204 (success, no body).

Send me the result and we'll make it green. Deleting an event that already has bookings is something we'll handle when bookings exist.

Step8 manage events red
ZIP

done

step9-manage-events-green.zip passes all 33 tests here. Extract it into backend, Replace all three files, then run:

pytest

When you see 33 passed:

git add app/schemas.py app/services.py app/routes.py
git commit -m "feat: add event update, delete and input validation" -m "Co-authored-by: Claude <AI@users.noreply.github.com>"

What changed

schemas.py: EventBase holds the editable fields, with validation. EventCreate adds seats on top. EventUpdate leaves seats out, so any seats sent with an update are ignored.
services.py: _save_event is shared by create and update, so the duplicate-code handling lives in one place. This was the refactor step.
routes.py: PUT returns 404 for an unknown event and 409 for a code clash. DELETE returns 204.

Likely questions

Why a separate EventUpdate? It makes an invalid request impossible: seats can't be edited through update, so stale form data can't overwrite bookings.
Why StringConstraints(strip_whitespace=True)? "   " counts as blank, and names are saved without stray spaces.
Why 422 for bad input? The request is well-formed but its values are invalid. FastAPI generates it automatically.

Send me the result and we'll start bookings, the core of the assessment: booking rules, seats and add-seats. That's where the overselling protection comes in.

Step9 manage events green
ZIP

done

Update and delete are committed. Now booking and add-seats, red first.

Extract step10-booking-red.zip into backend (one new test file), then run:

pytest

You should see 16 failed, 35 passed. The whole suite now takes about 40 seconds, which is normal. Then commit:

git add tests/test_booking.py
git commit -m "test: add failing tests for booking and adding seats" -m "Co-authored-by: Claude <AI@users.noreply.github.com>"

What the tests lock in

Situation	Result
Valid booking	201, total = price × tickets, seats go down
Tickets 0, -3, 1.5, "two", true	422, seats unchanged
More than the seats left	409, seats unchanged
Event already started	409
Unknown event	404
Add seats: admin / normal user / bad number	200 / 403 / 422

The test to focus on: test_booking_uses_current_seat_count_not_a_stale_read. It sets up two buyers where the second one's session still "remembers" 10 seats after the first took 6. The booking must still fail. This is the overselling question, and I checked that it passes against my version of the code.

Two tests (unknown event for booking and for add-seats) pass already, only because the routes don't exist yet. Send me your result and I'll give you the green code.

Step10 booking red
ZIP

git commit -m "test: add failing tests for booking and adding seats" -m "Co-authored-by: Claude <AI@users.noreply.github.com>"

On branch master
Untracked files:
  (use "git add <file>..." to include in what will be committed)
        tests/test_event_search.py

nothing added to commit but untracked files present (use "git add" to track)
(.venv) PS C:\Users\neera_gdr\Event_Ticket\step1-register-red\backend>

Two things to sort out. Run these from backend:

git log --oneline
dir tests

1. The search tests were never committed. tests/test_event_search.py shows as untracked, so your history has the search feature commit but not its tests. Commit them now:

git add tests/test_event_search.py
git commit -m "test: add tests for listing and searching events" -m "Committed after the feature, so this feature's history is not strictly red-then-green." -m "Co-authored-by: Claude <AI@users.noreply.github.com>"

Leave that message as it is. It's true, and honesty about the AI process is what this assessment rewards. Don't backdate or reorder commits to hide it.

2. Check the booking tests. nothing added to commit means tests/test_booking.py is either already committed or missing. In the git log output, look for a test: add failing tests for booking and adding seats commit.

If it's there: you're fine.
If not: the file is missing, so extract step10-booking-red.zip again and repeat the earlier add and commit.

The green code is ready, so you don't have to wait. Once pytest has shown 16 failed with the booking tests in place, extract step11-booking-green.zip and Replace all four files:

step11-booking-green.zip is the booking code; it passes all 51 tests here. After extracting it, run:

pytest

When you see 51 passed:

git add app/models.py app/schemas.py app/services.py app/routes.py
git commit -m "feat: add ticket booking and add-seats" -m "Co-authored-by: Claude <AI@users.noreply.github.com>"

The overselling question

In book_tickets, one UPDATE ... WHERE seats_available >= tickets both checks the rules and takes the seats. If two buyers race, the database runs them one at a time, so the second sees the lower number and updates nothing. The code then works out why: sold out, started, or not found.

Likely questions

Why not read the seats, check in Python, then write? Between the read and the write, someone else could book, and both would succeed (a "race condition").
Why is the price copied into the booking? Later price changes don't alter old bookings.
Why strict=True on ticket counts? It rejects 1.5, "2" and true instead of quietly converting them.
What's the limit of SQLite here? It handles one writer at a time. On PostgreSQL the same UPDATE approach works under real concurrency, with row-level locking.

Send me the git log --oneline output and the 51 passed result, and we'll do My Bookings and cancellation.

Step11 booking green
ZIP

(.venv) PS C:\Users\neera_gdr\Event_Ticket\step1-register-red\backend> git log --oneline

dir tests

bc3d766 (HEAD -> master) test: add failing tests for booking and adding seats
42159e0 feat: add event update, delete and input validation
cf526a3 test: add failing tests for event update, delete and validation
cfd57ef feat: add upcoming events list and search
d86fd00 feat: add admin-only event creation
ce8dbd0 test: add failing tests for creating events
99277e7 feat: add login with JWT
f5c77e0 test: add failing tests for login
1b54538 feat: add user registration
eebc2be chore: stop tracking Jupyter checkpoint files
06372f1 test: add failing tests for user registration
16ce8a4 chore: set up FastAPI project and test harness

    Directory: C:\Users\neera_gdr\Event_Ticket\step1-register-red\backend\tests

Mode                 LastWriteTime         Length Name                                                 
----                 -------------         ------ ----                                                 
d-----        12-12-2026  01:55 PM                __pycache__                                          
-a----        11-12-2026  08:04 PM           1652 conftest.py                                          
-a----        11-12-2026  08:01 PM           1414 test_auth.py                                         
-a----        12-12-2026  01:55 PM           5136 test_booking.py                                      
-a----        11-12-2026  08:04 PM           1056 test_events.py                                       
-a----        12-12-2026  01:49 PM           3663 test_event_management.py                             
-a----        12-12-2026  01:37 PM           2184 test_event_search.py                                 

(.venv) PS C:\Users\neera_gdr\Event_Ticket\step1-register-red\backend>

The history looks good, and the booking tests are committed (bc3d766). The one gap is still the search tests: there's no test: add tests for listing and searching events commit yet, because test_event_search.py is still untracked. Run these in order:

git add tests/test_event_search.py
git commit -m "test: add tests for listing and searching events" -m "Committed after the feature, so this feature's history is not strictly red-then-green." -m "Co-authored-by: Claude <AI@users.noreply.github.com>"

Then extract step11-booking-green.zip into backend (Replace all four files) and run:

pytest
git add app/models.py app/schemas.py app/services.py app/routes.py
git commit -m "feat: add ticket booking and add-seats" -m "Co-authored-by: Claude <AI@users.noreply.github.com>"

Send me the pytest summary line; it should say 51 passed. After that: My Bookings and cancellation, red first.

done

Booking is in. Now My Bookings and cancellation, red first.

Extract step12-cancel-red.zip into backend. It replaces conftest.py (one added fixture for a second user) and adds test_my_bookings.py. Then run:

pytest

You should see 11 failed, 52 passed. Then commit:

git add tests/conftest.py tests/test_my_bookings.py
git commit -m "test: add failing tests for my bookings and cancellation" -m "Co-authored-by: Claude <AI@users.noreply.github.com>"

What the tests lock in

Situation	Result
Owner cancels	200, status cancelled, seats come back
Cancel twice	409, seats not returned twice
Someone else's booking	403
Unknown booking	404
Event already started	409, booking stays confirmed
Event price changes later	old booking keeps its total price
Delete an event that has bookings	409

Decisions to be ready to defend

Deleting an event with bookings is blocked. This is the rule I flagged at the start: it preserves booking history.
The API sends can_cancel. The server decides, so the frontend's "Cancel" button just follows it instead of guessing from the browser's clock.
How to test "started"? The test moves the event into the past with an admin update.

One test (cancel unknown booking) already passes only because the route doesn't exist. I have the green code ready and it passes all 63 tests here. Send me your red result and I'll send it.

Step12 cancel red
ZIP

done

Presented file

step13-cancel-green.zip passes all 63 tests here. Extract it into backend, Replace all four files, then run:

pytest

When you see 63 passed:

git add app/models.py app/schemas.py app/services.py app/routes.py
git commit -m "feat: add my bookings, cancellation and delete protection" -m "Co-authored-by: Claude <AI@users.noreply.github.com>"

How cancellation works

Load the booking and check the rules in order: it exists, it's yours, it isn't already cancelled, and the event hasn't started.
Run one atomic update: status = cancelled WHERE status = confirmed.
If it changed a row, add the tickets back to the event's seats and commit. If it changed zero rows, someone else cancelled first, so we refuse.

Likely questions

How do you stop seats being returned twice? Step 2: only one request can switch the status, and only that request returns the seats.
Why 403 and not 404 for someone else's booking? It's clearer for the client. The trade-off is that it reveals the booking ID exists, which is acceptable for sequential IDs in this scope.
What's can_cancel on the model? A property computed from the status and the event's start time, so the rule lives in one place.
How would you scale this? Move to PostgreSQL, since the same atomic UPDATE approach works with row locking.

Backend status: every endpoint in the spec now exists. What remains on the backend is small:

A seed script to create the first admin.
Coverage and a test report for the README.

Then the React frontend. Want to do the seed script and coverage next? Send me your 63 passed result.

Step13 cancel green
ZIP

done

Every endpoint in the spec now exists. Two small things remain on the backend, and I've found a real bug to fix with them.

The bug: a password longer than 72 bytes currently crashes registration with a server error, because bcrypt can't handle it. There's also no minimum length. Accented characters make it easy to hit by accident: 40 of them are already 80 bytes.

Also, there's still no way to create the first admin. The new tests cover a create_admin function plus the password rules.

Extract step14-admin-and-passwords-red.zip into backend (it adds two new test files), then run:

pytest

You should see 6 failed, 64 passed. The 72-byte test passes already, which is fine because it guards the boundary. Then commit:

git add tests/test_password_rules.py tests/test_seed_admin.py
git commit -m "test: add failing tests for password rules and admin creation" -m "Co-authored-by: Claude <AI@users.noreply.github.com>"

What the tests lock in

Situation	Result
Password under 8 characters	422
Over 72 bytes (including 40 accented characters)	422, not a crash
Exactly 72 bytes	accepted
Login with a 100-character password	401
create_admin	creates a working admin, or promotes an existing user without changing their password

Send me the result and I'll give you the green code. It also adds a python -m app.seed_admin command that asks for an email and a hidden password, and a coverage setting. I've run it here: all 70 tests pass at 98% coverage.

Step14 admin and passwords red
ZIP

done

Presented file

Extract step15-admin-and-passwords-green.zip into backend. Replace the existing files, and note it also adds app/seed_admin.py and .coveragerc. Then run:

pytest --cov=app --cov-report=term-missing

You should see 70 passed and roughly 98% coverage. If so:

git add app/auth.py app/schemas.py app/services.py app/seed_admin.py .coveragerc
git commit -m "feat: add password rules and admin seed command" -m "Co-authored-by: Claude <AI@users.noreply.github.com>"

Try the admin command (you'll need this to demo the app):

python -m app.seed_admin

It asks for an email and a hidden password, and creates tickets.db in backend. The password is typed hidden, so it never lands in your shell history.

What changed

Login vs register: register enforces 8 to 72 bytes. Login accepts any password and returns 401 if it's wrong, so there's no crash and no hint about the password rules.
Why bytes, not characters? bcrypt's limit is in bytes, and é takes 2.
Why is seed_admin.py excluded from coverage? It's an interactive command-line wrapper. The logic it calls (create_admin) is tested.

A gap in the coverage report: auth.py lines 55–56 and 59 are untested. They handle forged or expired tokens and tokens for deleted users. Interviewers like security tests, so I suggest one more quick red/green round for these before the frontend.

Send me the coverage output, and tell me whether you want that token-test round first or to go straight to the React frontend.

Step15 admin and passwords green
ZIP

create mode 100644 backend/app/seed_admin.py
(.venv) PS C:\Users\neera_gdr\Event_Ticket\step1-register-red\backend> python -m app.seed_admin
Admin email: 
what should i do should i type my real email

You don't need your real email. It's only the login name for your local database, which stays on your machine (*.db is in .gitignore, so it won't be committed). Use something simple like:

Email: admin@example.com
Password: something 8+ characters you'll remember, such as Admin@12345

The password stays blank as you type; that's the hidden input working. Press Enter and you should see admin@example.com is now an admin.

Don't reuse a real password from another account. This one will appear in your demo, screenshots and README.

Write both down, because you'll log in with them in the frontend and screenshots. If you ever deploy online, you'd run the command again there with a new strong password.

Send me the coverage output when you have it, and say whether you want the token-security tests first or to go straight to the frontend.

done

Good, the admin exists. I went ahead with the token-security tests, since that's the gap I flagged.

Extract step16-token-security-tests.zip into backend (one new test file), then run:

pytest --cov=app --cov-report=term-missing

You should see 74 passed and about 99% coverage. These tests pass immediately because the behaviour already existed; they only add protection against future breakage. So commit them with an honest message:

git add tests/test_token_security.py
git commit -m "test: cover forged, expired and orphaned tokens" -m "These cover behaviour that already existed, so they pass on arrival (not red-first)." -m "Co-authored-by: Claude <AI@users.noreply.github.com>"

What they prove

Token	Result
Garbage text	401
Signed with a different key (forged)	401
Expired	401
Valid, but its user was deleted	401

Coverage: the only lines still missed are get_db in database.py, which tests replace with a temporary database, and one rare race-condition branch in services.py. Both are defensible if asked.

The backend is done. Run it once to check, with two terminals in the long run:

uvicorn app.main:app --reload

Then open http://127.0.0.1:8000/docs for the automatic API page. Log in there with your admin account to try the endpoints. That page makes a good screenshot too.

Next is the React frontend. Check that you have Node installed by running node -v, and send me the version it prints.

Step16 token security tests
ZIP

done

Packaging the last pieces: the frontend and a small backend endpoint it needs.

Presented 3 files

The frontend is built, and I tested a full journey against the real backend: log in, add an event, add seats, search, book, cancel, and see the seats return. It passes here.

1. One small backend addition first. The frontend needs to know whether you're an admin, so I added GET /api/auth/me, with tests first as usual.

Extract step17-me-endpoint-red.zip into backend, then run pytest. You should see 3 failed, 74 passed.

git add tests/test_me.py
git commit -m "test: add failing tests for the me endpoint" -m "Co-authored-by: Claude <AI@users.noreply.github.com>"

Then extract step18-me-endpoint-green.zip into backend (Replace routes.py), run pytest, and expect 77 passed:

git add app/routes.py
git commit -m "feat: add me endpoint" -m "Co-authored-by: Claude <AI@users.noreply.github.com>"

2. The frontend. Extract step19-frontend.zip into your project's top folder, so frontend sits next to backend. Run node -v first: you need Node 18 or newer, and if it isn't installed, get the LTS version from nodejs.org.

cd frontend
npm install
npm run dev

3. Run both servers. Keep a second terminal open in backend with .venv activated:

uvicorn app.main:app --reload

Then open http://localhost:5173.

Try it:

Log in with your admin account → Admin → + Add event (use a future date)
Go to Events, search, and book tickets
Check My Bookings and cancel one

Commit once it works:

git add frontend
git commit -m "feat: add React and Tailwind frontend" -m "Co-authored-by: Claude <AI@users.noreply.github.com>"

Likely questions

Why Vite's proxy? The browser sees one origin, so no CORS setup is needed in development. A deployed version would need CORS or a reverse proxy.
Why keep the token in localStorage? It's simple, and it survives a refresh. The trade-off is that XSS could read it. React escapes output by default, but an httpOnly cookie is safer.
Where does the API code live? All in api.js. Components never call fetch directly, so error handling and the token header are written once.
How does "Book" get disabled? EventCard checks seats_available === 0 and the start time. The server still enforces both, so the button is only a convenience.

Honest limitations

The admin page shows upcoming events only, because the API hides past ones.
The frontend has no automated test suite yet. My journey test isn't in your repo; I can add a proper one if you want.

Send me a screenshot or any error, and tell me whether you want the README next. It needs the setup steps, the "My AI Usage" section, screenshots and the test report.

Step17 me endpoint red
ZIP
Step18 me endpoint green
ZIP
Step19 frontend
ZIP

(.venv) PS C:\Users\neera_gdr\Event_Ticket\step1-register-red\backend> git add tests/test_me.py

git commit -m "test: add failing tests for the me endpoint" -m "Co-authored-by: Claude <AI@users.noreply.github.com>"

On branch master
Changes not staged for commit:
  (use "git add <file>..." to update what will be committed)
  (use "git restore <file>..." to discard changes in working directory)
        modified:   app/routes.py

no changes added to commit (use "git add" and/or "git commit -a")
(.venv) PS C:\Users\neera_gdr\Event_Ticket\step1-register-red\backend>

Most likely this is fine. Git has nothing to add for test_me.py because it was already committed, and routes.py is "modified" because you've already extracted the green code. Confirm with:

git log --oneline -3

If the top commit is test: add failing tests for the me endpoint, the red step is recorded. Then finish the green step:

pytest
git add app/routes.py
git commit -m "feat: add me endpoint" -m "Co-authored-by: Claude <AI@users.noreply.github.com>"

You should see 77 passed from pytest.

If the git log output doesn't show a me endpoint test commit, paste the output here. The tests file would then need committing together with the feature, and I'll give you an honest commit message for that.

v24.6.0

Node 24 works with this setup. From the project's top folder (where backend and frontend sit side by side):

cd frontend
npm install
npm run dev

Wait for a line like Local: http://localhost:5173/, then open it in your browser.

The page will only work with the backend running, so keep a second terminal open:

cd backend
.venv\Scripts\activate
uvicorn app.main:app --reload

You should see a login page. Log in with the admin account you created (admin@example.com, or whichever email you used).

If npm install prints warnings, ignore them. Errors in red are the ones to send me.

Please also send the git log --oneline -3 output from the last step, so I know your history is in order.

in admin i entered email but didnt add password

Then the admin wasn't created. An empty password fails the 8-character check, so the command stopped with an error. Running it again is safe, so run it from backend with .venv active:

python -m app.seed_admin
Admin email: type admin@example.com and press Enter.
Admin password (hidden): type a password of 8 or more characters, for example Admin@12345, and press Enter.

The password won't show anything as you type, not even dots. That's normal, and it is still being entered. Just type it and press Enter.

You should see admin@example.com is now an admin. Then go to http://localhost:5173 and log in with that email and password.

If you still get a red error, paste it here.

RemoteSigned) ; (& c:\Users\neera_gdr\Event_Ticket\.venv\Scripts\Activate.ps1)
(.venv) PS C:\Users\neera_gdr\Event_Ticket> python -m app.seed_admin
C:\Users\neera_gdr\Event_Ticket\.venv\Scripts\python.exe: Error while finding module specification for 'app.seed_admin' (ModuleNotFoundError: No module named 'app')
(.venv) PS C:\Users\neera_gdr\Event_Ticket>

You're in the wrong folder, and VS Code activated a different virtual environment (Event_Ticket\.venv). The command has to run from backend, with that folder's own .venv. Run these one at a time:

cd step1-register-red\backend
.venv\Scripts\activate
python -m app.seed_admin

Before the last line, your prompt should end in \backend>. Then enter:

Email: admin@example.com
Password (hidden): 8 or more characters, for example Admin@12345

You should see admin@example.com is now an admin.

Use this same backend terminal (with .venv activated) for uvicorn and pytest too. If the other environment gets in the way again, you can ignore it.

password is not being entered

That's getpass misbehaving in some terminals. It hides what you type, and in some terminals, pasting with right-click doesn't register at all.

Skip the prompt and create the admin with one command. From backend, with .venv active (the prompt should end in \backend>):

python -c "from app import services; from app.database import Base, SessionLocal, engine; Base.metadata.create_all(engine); db = SessionLocal(); services.create_admin(db, 'admin@example.com', 'Admin@12345'); print('admin created')"

You should see admin created. Then log in at http://localhost:5173 with:

Email: admin@example.com
Password: Admin@12345

The password is visible in your command history, but it's only a local demo account, so that's fine. Don't commit tickets.db; it's already ignored by Git.

If you see a red error instead, paste it here.

it says admin created but i dont know the passwor

The password is the one inside the command: Admin@12345. Try logging in with that and admin@example.com.

If it says "Invalid email or password", a half-finished earlier attempt probably created that email with a password you don't know. create_admin keeps an existing user's password, which is by design. The fix is to start the local database fresh, and nothing important is in it yet:

Stop the backend server in its terminal with Ctrl+C.
From backend, with .venv active, run:
del tickets.db
python -c "from app import services; from app.database import Base, SessionLocal, engine; Base.metadata.create_all(engine); db = SessionLocal(); services.create_admin(db, 'admin@example.com', 'Admin@12345'); print('admin created')"
uvicorn app.main:app --reload

Then log in at http://localhost:5173 with admin@example.com and Admin@12345.

Deleting tickets.db is safe because the database is rebuilt automatically and it isn't part of Git. Tell me if it works, and I'll move on to the README.