export function isAdmin(user) {
  return user?.role === "admin";
}

export function isTeacher(user) {
  return user?.role === "teacher";
}

export function isStudent(user) {
  return user?.role === "student";
}

export function isTeacherOrAdmin(user) {
  return isTeacher(user) || isAdmin(user);
}

export function canManageUsers(user) {
  return Boolean(user?.can_manage_users || isAdmin(user) || user?.perm_manage_users);
}

export function canManageAllClasses(user) {
  return Boolean(user?.can_manage_all_classes || isAdmin(user) || user?.perm_manage_all_classes);
}

export function canViewReports(user) {
  return Boolean(user?.can_view_reports || isAdmin(user) || isTeacher(user) || user?.perm_view_reports);
}

export function canStaffClasses(user) {
  return isTeacher(user) || canManageAllClasses(user);
}

export function homeFor(user) {
  if (!user) return "/login";
  if (isAdmin(user)) return "/admin-panel";
  if (isTeacher(user)) return "/teacher";
  return "/student";
}
