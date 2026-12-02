import { Navigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import { canManageUsers, canStaffClasses, homeFor } from "../auth/permissions";

export default function ProtectedRoute({ children, role }) {
  const { user, loading } = useAuth();
  if (loading) {
    return <div className="page-center text-muted">Loading…</div>;
  }
  if (!user) return <Navigate to="/login" replace />;
  if (role === "teacher" && canStaffClasses(user)) return children;
  if (role === "admin" && canManageUsers(user)) return children;
  if (role && user.role !== role) {
    return <Navigate to={homeFor(user)} replace />;
  }
  return children;
}
