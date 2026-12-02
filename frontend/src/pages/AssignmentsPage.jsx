import { useEffect, useMemo, useState } from "react";
import { Link } from "react-router-dom";
import { Button, Card, Form } from "react-bootstrap";
import {
  addDays,
  addMonths,
  eachDayOfInterval,
  endOfMonth,
  endOfWeek,
  format,
  isSameDay,
  isSameMonth,
  isToday,
  startOfDay,
  startOfMonth,
  startOfWeek,
  subMonths,
} from "date-fns";
import api from "../api/client";
import { useAuth } from "../context/AuthContext";
import { canStaffClasses, isStudent } from "../auth/permissions";
import { PriorityBadge, StatusBadge } from "../components/Badges";
import Countdown from "../components/Countdown";

function hoursUntil(deadline, now) {
  return (new Date(deadline) - now) / 3600000;
}

function urgencyClass(hours, done) {
  if (done) return "";
  if (hours < 0 || hours <= 24) return "severity-high";
  if (hours <= 72) return "severity-medium";
  if (hours <= 168) return "severity-low";
  return "";
}

function normalize(item, isStudent) {
  if (isStudent) {
    const a = item.assignment || {};
    return {
      id: item.id,
      href: `/assignments/${item.id}`,
      title: a.title,
      className: a.classroom_name,
      subject: a.subject,
      classroomId: a.classroom,
      deadline: a.deadline,
      status: item.status,
      priority: item.priority,
      extra: item.effective_hours ? `Est. ${item.effective_hours}h` : "",
    };
  }
  return {
    id: item.id,
    href: `/assignments/teacher/${item.id}`,
    title: item.title,
    className: item.classroom_name,
    subject: item.subject,
    classroomId: item.classroom,
    deadline: item.deadline,
    status: item.overdue_count > 0 ? "overdue" : "assigned",
    priority: null,
    extra: `${item.completed_count || 0}/${item.student_count || 0} completed`,
  };
}

function parseDay(key) {
  const [y, m, d] = String(key).split("-").map(Number);
  return new Date(y, m - 1, d);
}

function inWindow(hours, window) {
  if (!window) return true;
  if (window === "overdue") return hours < 0;
  if (window === "24h") return hours >= 0 && hours <= 24;
  if (window === "3d") return hours >= 0 && hours <= 72;
  if (window === "7d") return hours >= 0 && hours <= 168;
  return true;
}

export default function AssignmentsPage() {
  const { user } = useAuth();
  const studentView = isStudent(user);
  const canCreate = canStaffClasses(user);
  const [raw, setRaw] = useState([]);
  const [now, setNow] = useState(() => new Date());

  useEffect(() => {
    const id = setInterval(() => setNow(new Date()), 30000);
    return () => clearInterval(id);
  }, []);
  const [filters, setFilters] = useState({
    classroom: "",
    status: "",
    window: "",
    day: "",
  });
  const [month, setMonth] = useState(() => startOfMonth(new Date()));

  useEffect(() => {
    const url = studentView ? "/assignments/student/" : "/assignments/teacher/";
    api.get(url).then((res) => setRaw(res.data || []));
  }, [studentView]);

  const items = useMemo(
    () => raw.map((row) => normalize(row, studentView)),
    [raw, studentView]
  );

  const classes = useMemo(() => {
    const map = new Map();
    items.forEach((i) => {
      if (i.classroomId) map.set(String(i.classroomId), i.className || i.subject);
    });
    return [...map.entries()];
  }, [items]);

  const filtered = useMemo(() => {
    return items
      .filter((i) => {
        const hours = hoursUntil(i.deadline, now);
        if (filters.classroom && String(i.classroomId) !== filters.classroom) return false;
        if (filters.status && i.status !== filters.status) return false;
        if (!inWindow(hours, filters.window)) return false;
        if (filters.day && !isSameDay(new Date(i.deadline), parseDay(filters.day))) return false;
        return true;
      })
      .sort((a, b) => {
        const byDeadline = new Date(a.deadline) - new Date(b.deadline);
        if (byDeadline !== 0) return byDeadline;
        const rank = { high: 0, medium: 1, low: 2 };
        return (rank[a.priority] ?? 3) - (rank[b.priority] ?? 3);
      });
  }, [items, filters, now]);

  const stats = useMemo(() => {
    const open = items.filter((i) => i.status !== "completed" && i.status !== "submitted");
    return {
      overdue: open.filter((i) => hoursUntil(i.deadline, now) < 0).length,
      h24: open.filter((i) => {
        const h = hoursUntil(i.deadline, now);
        return h >= 0 && h <= 24;
      }).length,
      week: open.filter((i) => {
        const h = hoursUntil(i.deadline, now);
        return h > 24 && h <= 168;
      }).length,
      later: open.filter((i) => hoursUntil(i.deadline, now) > 168).length,
    };
  }, [items, now]);

  const groups = useMemo(() => {
    const today = startOfDay(now);
    const weekEnd = addDays(today, 7);
    const buckets = { overdue: [], today: [], week: [], upcoming: [] };
    filtered.forEach((i) => {
      const due = startOfDay(new Date(i.deadline));
      const done = i.status === "completed" || i.status === "submitted";
      if (due < today && !done) buckets.overdue.push(i);
      else if (isSameDay(due, today)) buckets.today.push(i);
      else if (due < weekEnd && due >= today) buckets.week.push(i);
      else buckets.upcoming.push(i);
    });
    return buckets;
  }, [filtered, now]);

  const dueDays = useMemo(
    () => new Set(items.map((i) => format(new Date(i.deadline), "yyyy-MM-dd"))),
    [items]
  );

  const calendarDays = useMemo(() => {
    const start = startOfWeek(startOfMonth(month), { weekStartsOn: 1 });
    const end = endOfWeek(endOfMonth(month), { weekStartsOn: 1 });
    return eachDayOfInterval({ start, end });
  }, [month]);

  return (
    <div>
      <div className="d-flex justify-content-between align-items-start flex-wrap gap-2 mb-3">
        <div>
          <h1 className="page-title mb-1">Assignments</h1>
          <p className="text-muted mb-0">Deadlines, countdowns, and due dates in one place.</p>
        </div>
        {canCreate ? (
          <Link to="/assignments/new">
            <Button style={{ background: "#0f766e", border: 0 }}>Create assignment</Button>
          </Link>
        ) : null}
      </div>

      <div className="stat-grid mb-4">
        <div className="stat-card"><div className="label">Overdue</div><div className="value text-danger">{stats.overdue}</div></div>
        <div className="stat-card"><div className="label">Due in 24h</div><div className="value">{stats.h24}</div></div>
        <div className="stat-card"><div className="label">Due this week</div><div className="value">{stats.week}</div></div>
        <div className="stat-card"><div className="label">Later</div><div className="value">{stats.later}</div></div>
      </div>

      <div className="row g-3 mb-3">
        <div className="col-lg-8">
          <Card className="card-ars p-3">
            <div className="row g-2">
              <div className="col-md-4">
                <Form.Select
                  value={filters.classroom}
                  onChange={(e) => setFilters({ ...filters, classroom: e.target.value })}
                >
                  <option value="">All classes</option>
                  {classes.map(([id, name]) => (
                    <option key={id} value={id}>{name}</option>
                  ))}
                </Form.Select>
              </div>
              <div className="col-md-4">
                <Form.Select
                  value={filters.status}
                  onChange={(e) => setFilters({ ...filters, status: e.target.value })}
                >
                  <option value="">All statuses</option>
                  {studentView ? (
                    <>
                      <option value="assigned">Assigned</option>
                      <option value="in_progress">In progress</option>
                      <option value="submitted">Submitted</option>
                      <option value="completed">Completed</option>
                      <option value="overdue">Overdue</option>
                    </>
                  ) : (
                    <>
                      <option value="assigned">On track</option>
                      <option value="overdue">Has overdue work</option>
                    </>
                  )}
                </Form.Select>
              </div>
              <div className="col-md-4">
                <Form.Select
                  value={filters.window}
                  onChange={(e) => setFilters({ ...filters, window: e.target.value, day: "" })}
                >
                  <option value="">All deadlines</option>
                  <option value="overdue">Overdue</option>
                  <option value="24h">Within 24 hours</option>
                  <option value="3d">Within 3 days</option>
                  <option value="7d">Within 7 days</option>
                </Form.Select>
              </div>
            </div>
            {filters.day ? (
              <div className="mt-2 small">
                Showing {format(parseDay(filters.day), "d MMM yyyy")}{" "}
                <Button size="sm" variant="link" onClick={() => setFilters({ ...filters, day: "" })}>Clear day</Button>
              </div>
            ) : null}
          </Card>
        </div>
        <div className="col-lg-4">
          <Card className="card-ars p-3">
            <div className="d-flex justify-content-between align-items-center mb-2">
              <Button size="sm" variant="outline-secondary" onClick={() => setMonth(subMonths(month, 1))}>‹</Button>
              <strong>{format(month, "MMMM yyyy")}</strong>
              <Button size="sm" variant="outline-secondary" onClick={() => setMonth(addMonths(month, 1))}>›</Button>
            </div>
            <div className="deadline-cal">
              {["Mo", "Tu", "We", "Th", "Fr", "Sa", "Su"].map((d) => (
                <div key={d} className="deadline-cal-head">{d}</div>
              ))}
              {calendarDays.map((day) => {
                const key = format(day, "yyyy-MM-dd");
                const hasDue = dueDays.has(key);
                const selected = filters.day === key;
                return (
                  <button
                    type="button"
                    key={key}
                    className={[
                      "deadline-cal-day",
                      !isSameMonth(day, month) ? "muted" : "",
                      isToday(day) ? "today" : "",
                      hasDue ? "has-due" : "",
                      selected ? "selected" : "",
                    ].join(" ")}
                    onClick={() => setFilters({ ...filters, day: selected ? "" : key, window: "" })}
                  >
                    {format(day, "d")}
                  </button>
                );
              })}
            </div>
          </Card>
        </div>
      </div>

      <Group title="Overdue" rows={groups.overdue} now={now} />
      <Group title="Due today" rows={groups.today} now={now} />
      <Group title="This week" rows={groups.week} now={now} />
      <Group title="Upcoming" rows={groups.upcoming} now={now} />
      {filtered.length === 0 ? <p className="text-muted">No assignments match these filters.</p> : null}
    </div>
  );
}

function Group({ title, rows, now }) {
  if (!rows.length) return null;
  return (
    <div className="mb-4">
      <h5 className="mb-2">{title}</h5>
      <div className="d-flex flex-column gap-2">
        {rows.map((row) => {
          const hours = hoursUntil(row.deadline, now);
          const done = row.status === "completed" || row.status === "submitted";
          return (
            <Link key={row.id} to={row.href} className="text-decoration-none text-dark">
              <Card className={`card-ars p-3 ${urgencyClass(hours, done)}`}>
                <div className="d-flex justify-content-between flex-wrap gap-2">
                  <div>
                    <h5 className="mb-1">{row.title}</h5>
                    <div className="small text-muted">{row.subject} · {row.className}</div>
                    <div className="mt-2 d-flex gap-2 flex-wrap">
                      {row.priority ? <PriorityBadge value={row.priority} /> : null}
                      {row.status ? <StatusBadge value={row.status} /> : null}
                    </div>
                  </div>
                  <div className="text-end">
                    <Countdown deadline={row.deadline} showExact />
                    {row.extra ? <div className="small text-muted mt-1">{row.extra}</div> : null}
                  </div>
                </div>
              </Card>
            </Link>
          );
        })}
      </div>
    </div>
  );
}
