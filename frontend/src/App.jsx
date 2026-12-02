import { BrowserRouter, Navigate, Route, Routes, useParams } from "react-router-dom";
import { AuthProvider, useAuth } from "./context/AuthContext";
import ProtectedRoute from "./components/ProtectedRoute";
import Layout from "./components/Layout";
import Login from "./pages/Login";
import AdminLogin from "./pages/AdminLogin";
import Register from "./pages/Register";
import ForgotPassword from "./pages/ForgotPassword";
import ResetPassword from "./pages/ResetPassword";
import StudentDashboard from "./pages/StudentDashboard";
import TeacherDashboard from "./pages/TeacherDashboard";
import AdminUsers from "./pages/AdminUsers";
import AdminDepartments from "./pages/AdminDepartments";
import AdminDepartmentDetail from "./pages/AdminDepartmentDetail";
import AdminSubjects from "./pages/AdminSubjects";
import AdminSubjectDetail from "./pages/AdminSubjectDetail";
import ClassesPage from "./pages/ClassesPage";
import ClassDetail from "./pages/ClassDetail";
import AssignmentForm from "./pages/AssignmentForm";
import AssignmentsPage from "./pages/AssignmentsPage";
import StudentAssignmentDetail, { TeacherAssignmentDetail } from "./pages/AssignmentDetail";
import Reminders from "./pages/Reminders";
import Reports from "./pages/Reports";
import Profile from "./pages/Profile";
import QuizForm from "./pages/QuizForm";
import TakeQuiz from "./pages/TakeQuiz";
import QuizResults from "./pages/QuizResults";
import ForumTopicPage from "./pages/ForumTopicPage";
import { homeFor } from "./auth/permissions";

function HomeRedirect() {
  const { user, loading } = useAuth();
  if (loading) return <div className="page-center">Loading…</div>;
  if (!user) return <Navigate to="/login" replace />;
  return <Navigate to={homeFor(user)} replace />;
}

function EditAssignment() {
  const { id } = useParams();
  return <AssignmentForm editId={id} />;
}

export default function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <Routes>
          <Route path="/" element={<HomeRedirect />} />
          <Route path="/login" element={<Login />} />
          <Route path="/admin-login" element={<AdminLogin />} />
          <Route path="/register" element={<Register />} />
          <Route path="/forgot-password" element={<ForgotPassword />} />
          <Route path="/reset-password" element={<ResetPassword />} />
          <Route
            element={
              <ProtectedRoute>
                <Layout />
              </ProtectedRoute>
            }
          >
            <Route path="/student" element={<ProtectedRoute role="student"><StudentDashboard /></ProtectedRoute>} />
            <Route path="/teacher" element={<ProtectedRoute role="teacher"><TeacherDashboard /></ProtectedRoute>} />
            <Route path="/admin-panel" element={<ProtectedRoute role="admin"><AdminUsers /></ProtectedRoute>} />
            <Route path="/admin/departments" element={<ProtectedRoute role="admin"><AdminDepartments /></ProtectedRoute>} />
            <Route path="/admin/departments/:id" element={<ProtectedRoute role="admin"><AdminDepartmentDetail /></ProtectedRoute>} />
            <Route path="/admin/subjects" element={<ProtectedRoute role="admin"><AdminSubjects /></ProtectedRoute>} />
            <Route path="/admin/subjects/:id" element={<ProtectedRoute role="admin"><AdminSubjectDetail /></ProtectedRoute>} />
            <Route path="/classes" element={<ClassesPage />} />
            <Route path="/classes/:id" element={<ClassDetail />} />
            <Route path="/assignments" element={<AssignmentsPage />} />
            <Route path="/assignments/new" element={<ProtectedRoute role="teacher"><AssignmentForm /></ProtectedRoute>} />
            <Route path="/assignments/:id/edit" element={<ProtectedRoute role="teacher"><EditAssignment /></ProtectedRoute>} />
            <Route path="/assignments/teacher/:id" element={<TeacherAssignmentDetail />} />
            <Route path="/assignments/:id" element={<StudentAssignmentDetail />} />
            <Route path="/quizzes/new" element={<ProtectedRoute role="teacher"><QuizForm /></ProtectedRoute>} />
            <Route path="/quizzes/:id/take" element={<TakeQuiz />} />
            <Route path="/quizzes/:id/results" element={<QuizResults />} />
            <Route path="/forum/:id" element={<ForumTopicPage />} />
            <Route path="/reminders" element={<Reminders />} />
            <Route path="/reports" element={<Reports />} />
            <Route path="/profile" element={<Profile />} />
          </Route>
        </Routes>
      </BrowserRouter>
    </AuthProvider>
  );
}
