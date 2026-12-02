# ARS user manual

## Accounts (1.4.1 User Management)

Register as **Student** or **Teacher** using your registration number from the official list. Five failed logins lock the account for 15 minutes. Use **Profile** to change name, password, and email reminders.

Demo logins after `python manage.py seed_demo`:

- Admin `admin@ars.edu` / `Admin123!` — use **[/admin-login](http://localhost:5173/admin-login)** (students/teachers are rejected there)
- Teacher `teacher@ars.edu` / `Teacher123!`
- Student `student@ars.edu` / `Student123!`

Signup cannot self-register as admin. An admin (or anyone granted **manage users**) can open **Users**, create accounts, change roles, and tick extra rights: manage users, all classes, and reports. Admin always has those rights even if a tick is off. The last admin cannot be demoted.

Admins also manage **Departments** at `/admin/departments` and **Subjects** at `/admin/subjects`. Each subject belongs to a department and gets an automatic numeric code. Each class must pick a subject (department is taken from that subject). Opening a department or subject profile lists its linked classes.

## Courses (1.4.1 Course Management)

Teachers create a class by choosing a **department**, then a **subject** from that department, plus category. Students join with a code or are enrolled by email. Open a class for weekly/topic **sections**.

## Assignments (1.4.1 Assignment Management)

Teachers publish work with a deadline. Students upload files before the deadline; late uploads are rejected. ARS extras still apply: priority, estimates, reminders.

## Quizzes (1.4.1 Assessment)

Create MCQ, true/false, short, and essay questions with a time limit. Students take the quiz; the timer auto-submits. MCQ/TF are auto-graded; teachers mark short/essay on **Results**.

## Communication (1.4.1)

Class **Announcements** email enrolled students. **Forum** is a per-class discussion. **Messages** is private chat between any two users.

## Gradebook (1.4.1)

Class **Grades** tab shows assignment % , quiz % , and a weighted final (default 60/40). Teachers export CSV or PDF.

## Content (1.4.1)

Upload PDFs/videos or paste links under a week/topic section. Download counts are stored.

## ARS extras

Student dashboard, colour-coded reminders, and time estimates remain on the original screens.
