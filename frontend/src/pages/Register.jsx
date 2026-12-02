import { useState } from "react";
import { Link, Navigate, useNavigate } from "react-router-dom";
import { Alert, Button, Form } from "react-bootstrap";
import api from "../api/client";
import { useAuth } from "../context/AuthContext";
import { homeFor } from "../auth/permissions";

function errorText(data, fallback) {
  if (!data) return fallback;
  if (typeof data === "string") return data;
  if (data.error) return data.error;
  const first = Object.values(data)[0];
  if (Array.isArray(first)) return first[0];
  if (typeof first === "string") return first;
  return fallback;
}

export default function Register() {
  const { user, register } = useAuth();
  const navigate = useNavigate();
  const [registrationNumber, setRegistrationNumber] = useState("");
  const [record, setRecord] = useState(null);
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  if (user) {
    return <Navigate to={homeFor(user)} replace />;
  }

  const lookup = async (e) => {
    e.preventDefault();
    setError("");
    setRecord(null);
    setBusy(true);
    try {
      const res = await api.get("/auth/lookup/", {
        params: { registration_number: registrationNumber },
      });
      setRecord(res.data);
    } catch (err) {
      setError(errorText(err.response?.data, "Registration number not found."));
    } finally {
      setBusy(false);
    }
  };

  const onSubmit = async (e) => {
    e.preventDefault();
    if (!record) {
      setError("Look up your registration number first.");
      return;
    }
    setError("");
    setBusy(true);
    try {
      const created = await register({
        registration_number: record.registration_number,
        password,
      });
      const dest = homeFor(created);
      navigate(dest);
    } catch (err) {
      setError(errorText(err.response?.data, "Registration failed."));
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="page-center">
      <div className="auth-wrap">
        <div className="auth-hero">
          <h1>Create your ARS account</h1>
          <p>Enter your registration number. We fill your name, email, and role from the official list.</p>
        </div>
        <div className="auth-form">
          <h2>Register</h2>
          {error ? <Alert variant="danger">{error}</Alert> : null}
          <Form onSubmit={record ? onSubmit : lookup}>
            <Form.Group className="mb-3">
              <Form.Label>Registration number</Form.Label>
              <Form.Control
                required
                value={registrationNumber}
                onChange={(e) => {
                  setRegistrationNumber(e.target.value);
                  setRecord(null);
                }}
                placeholder="e.g. your university / staff ID"
              />
            </Form.Group>
            {record ? (
              <>
                <div className="lookup-locked mb-3">
                  <div className="lookup-locked-row">
                    <span className="lookup-locked-label">Full name</span>
                    <span className="lookup-locked-value">{record.name}</span>
                  </div>
                  <div className="lookup-locked-row">
                    <span className="lookup-locked-label">Email</span>
                    <span className="lookup-locked-value">{record.email}</span>
                  </div>
                  <div className="lookup-locked-row">
                    <span className="lookup-locked-label">Role</span>
                    <span className="lookup-locked-value text-capitalize">{record.role}</span>
                  </div>
                </div>
                <Form.Group className="mb-3">
                  <Form.Label>Password</Form.Label>
                  <Form.Control
                    type="password"
                    required
                    minLength={8}
                    value={password}
                    onChange={(e) => setPassword(e.target.value)}
                  />
                </Form.Group>
                <Button type="submit" className="w-100" style={{ background: "#0f766e", border: 0 }} disabled={busy}>
                  {busy ? "Creating…" : "Create account"}
                </Button>
              </>
            ) : (
              <Button type="submit" className="w-100" style={{ background: "#0f766e", border: 0 }} disabled={busy}>
                {busy ? "Looking up…" : "Look up"}
              </Button>
            )}
            <div className="mt-3">
              Already registered? <Link to="/login">Sign in</Link>
            </div>
          </Form>
        </div>
      </div>
    </div>
  );
}
