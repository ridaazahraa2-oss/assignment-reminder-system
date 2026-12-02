import { useState } from "react";
import { Link, Navigate, useNavigate } from "react-router-dom";
import { Alert, Button, Form } from "react-bootstrap";
import { useAuth } from "../context/AuthContext";
import { homeFor } from "../auth/permissions";

export default function Login() {
  const { user, login } = useAuth();
  const navigate = useNavigate();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  if (user) {
    return <Navigate to={homeFor(user)} replace />;
  }

  const onSubmit = async (e) => {
    e.preventDefault();
    setError("");
    setBusy(true);
    try {
      const logged = await login(email, password);
      navigate(homeFor(logged));
    } catch (err) {
      setError(err.response?.data?.error || "Could not log in.");
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="page-center">
      <div className="auth-wrap">
        <div className="auth-hero">
          <p className="mb-1 opacity-75">University of Southern Punjab</p>
          <h1>Stay ahead of every deadline.</h1>
          <p className="mt-3 mb-0">
            Priority tracking, time estimates, and colour-coded reminders for students and teachers.
          </p>
        </div>
        <div className="auth-form">
          <h2>Welcome back</h2>
          <p className="text-muted">Sign in to your ARS account.</p>
          {error ? <Alert variant="danger">{error}</Alert> : null}
          <Form onSubmit={onSubmit}>
            <Form.Group className="mb-3">
              <Form.Label>Email</Form.Label>
              <Form.Control
                type="email"
                required
                value={email}
                onChange={(e) => setEmail(e.target.value)}
              />
            </Form.Group>
            <Form.Group className="mb-3">
              <Form.Label>Password</Form.Label>
              <Form.Control
                type="password"
                required
                value={password}
                onChange={(e) => setPassword(e.target.value)}
              />
            </Form.Group>
            <div className="d-flex justify-content-between mb-3">
              <Link to="/forgot-password">Forgot password?</Link>
              <Link to="/register">Create account</Link>
            </div>
            <Button type="submit" className="w-100" style={{ background: "#1b365d", border: 0 }} disabled={busy}>
              {busy ? "Signing in…" : "Sign in"}
            </Button>
            <div className="text-center mt-3">
              <Link to="/admin-login" className="small">Admin sign in</Link>
            </div>
          </Form>
        </div>
      </div>
    </div>
  );
}
