import { NavLink, Outlet, useNavigate } from "react-router-dom";
import { useEffect, useState } from "react";
import { useAuth } from "../context/AuthContext";
import api from "../api/client";
import {
  canManageUsers,
  canStaffClasses,
  canViewReports,
  isAdmin,
  isStudent,
} from "../auth/permissions";

export default function Layout() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const [unread, setUnread] = useState(0);

  useEffect(() => {
    api
      .get("/notifications/")
      .then((res) => setUnread(res.data.unread_count || 0))
      .catch(() => {});
  }, []);

  const onLogout = () => {
    logout();
    navigate("/login");
  };

  const teacherLinks = [
    { to: "/teacher", label: "Dashboard" },
    { to: "/classes", label: "Classes" },
    { to: "/assignments", label: "Assignments" },
    { to: "/assignments/new", label: "Create assignment" },
    { to: "/quizzes/new", label: "Create quiz" },
    { to: "/reports", label: "Reports" },
    { to: "/reminders", label: "Reminders" },
    { to: "/profile", label: "Profile" },
  ];
  const studentLinks = [
    { to: "/student", label: "Dashboard" },
    { to: "/classes", label: "My classes" },
    { to: "/assignments", label: "Assignments" },
    { to: "/reminders", label: "Reminders" },
    { to: "/reports", label: "Reports" },
    { to: "/profile", label: "Profile" },
  ];
  const adminLinks = [
    { to: "/admin-panel", label: "Users" },
    { to: "/admin/departments", label: "Departments" },
    { to: "/admin/subjects", label: "Subjects" },
    { to: "/classes", label: "Classes" },
    { to: "/assignments", label: "Assignments" },
    { to: "/reports", label: "Reports" },
    { to: "/profile", label: "Profile" },
  ];

  let links;
  if (isAdmin(user)) {
    links = adminLinks;
  } else if (canStaffClasses(user) && !isStudent(user)) {
    links = teacherLinks;
    if (canManageUsers(user) && !links.some((l) => l.to === "/admin-panel")) {
      links = [
        { to: "/admin-panel", label: "Users" },
        { to: "/admin/departments", label: "Departments" },
        { to: "/admin/subjects", label: "Subjects" },
        ...links,
      ];
    }
  } else {
    links = studentLinks.filter((l) => l.to !== "/reports" || canViewReports(user) || isStudent(user));
  }

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div className="brand">
          <span className="brand-mark">ARS</span>
          <div>
            <strong>Assignify</strong>
            <div className="brand-sub">Assignment Reminder System</div>
          </div>
        </div>
        <nav className="side-nav">
          {links.map((link) => (
            <NavLink
              key={link.to}
              to={link.to}
              end={link.to === "/teacher" || link.to === "/student" || link.to === "/assignments" || link.to === "/admin-panel"}
              className={({ isActive }) => (isActive ? "nav-item active" : "nav-item")}
            >
              {link.label}
              {link.to === "/reminders" && unread > 0 ? (
                <span className="badge-count">{unread}</span>
              ) : null}
            </NavLink>
          ))}
        </nav>
        <div className="side-user">
          <div>
            <div className="fw-semibold">{user?.name}</div>
            <div className="small text-capitalize opacity-75">{user?.role}</div>
          </div>
          <button className="btn btn-sm btn-outline-light" onClick={onLogout}>
            Log out
          </button>
        </div>
      </aside>
      <main className="main-pane">
        <Outlet />
      </main>
    </div>
  );
}
