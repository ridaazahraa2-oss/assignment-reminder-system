import { useState } from "react";
import { Link } from "react-router-dom";
import { Alert, Button, Form } from "react-bootstrap";
import api from "../api/client";

export default function ForgotPassword() {
  const [email, setEmail] = useState("");
  const [done, setDone] = useState(false);
  const [error, setError] = useState("");

  const onSubmit = async (e) => {
    e.preventDefault();
    setError("");
    try {
      await api.post("/auth/forgot-password/", { email });
      setDone(true);
    } catch (err) {
      setError(err.response?.data?.error || "Could not send reset email.");
    }
  };

  return (
    <div className="page-center">
      <div className="card-ars p-4" style={{ width: 420 }}>
        <h2 className="page-title">Forgot password</h2>
        {done ? (
          <Alert variant="success">If that email is registered, a reset link was sent. Check your inbox and spam folder.</Alert>
        ) : (
          <Form onSubmit={onSubmit}>
            {error ? <Alert variant="danger">{error}</Alert> : null}
            <Form.Group className="mb-3">
              <Form.Label>Email</Form.Label>
              <Form.Control type="email" required value={email} onChange={(e) => setEmail(e.target.value)} />
            </Form.Group>
            <Button type="submit" className="w-100" style={{ background: "#1b365d", border: 0 }}>
              Send reset link
            </Button>
          </Form>
        )}
        <Link to="/login" className="d-block mt-3">Back to login</Link>
      </div>
    </div>
  );
}
