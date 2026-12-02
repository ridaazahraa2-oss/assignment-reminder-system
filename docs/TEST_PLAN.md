# ARS test plan

## Automated (Django)

```powershell
cd backend
python manage.py test
```

Covered:

| Area | Assertion |
|---|---|
| FR-01 | Register and login return JWT |
| NFR lockout | 5 failed logins → 403 LOCKED |
| FR-02 | Student cannot create assignments |
| Classes | Join code enrolls the student |
| FR-03 | Create fans out `StudentAssignment` rows |
| Time estimate | Teacher hours win; otherwise heuristic ≥ 1h |
| FR-09 | Past deadline unmarked work becomes overdue |
| FR-08 | Severity windows 24h / 3d / 7d; high priority escalates |
| Dedup | Second reminder run creates 0 extra rows |

## Integration (manual)

1. Register teacher + student in the browser.
2. Create class, copy code, join as student.
3. Publish assignment with a file and a deadline 20 hours away.
4. Student sets High priority; estimate is visible.
5. Teacher runs reminder job; student sees a red in-app reminder.
6. Mark complete; reports completion rate increases; PDF downloads.

## UAT checklist

- [ ] Login / register screens (WF-01)
- [ ] Student dashboard filters and countdown (WF-02)
- [ ] Teacher dashboard workload (WF-03)
- [ ] Create assignment + attachments (WF-04)
- [ ] Priority & status (WF-05)
- [ ] Reminders colours (WF-06)
- [ ] Charts + PDF (WF-07)
- [ ] Profile & password (WF-08)
- [ ] Chrome, Firefox, Edge smoke test
- [ ] Phone-width layout (sidebar stacks)
