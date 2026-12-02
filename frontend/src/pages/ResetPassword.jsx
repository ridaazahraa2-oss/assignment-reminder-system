import { useState } from "react";
import { Link, useSearchParams } from "react-router-dom";
import { Alert, Button, Form } from "react-bootstrap";
import api from "../api/client";

export default function ResetPassword() {
  const [params] = useSearchParams();
  const [password, setPassword] = useState("");
  const [done, setDone] = useState(false);
  const [error, setError] = useState("");

  const onSubmit = async (e) => {
    e.preventDefault();
    try {
      await api.post("/auth/reset-password/", {
        uid: params.get("uid"),
        token: params.get("token"),
        new_password: password,
      });
      setDone(true);
    } catch (err) {
      setError(err.response?.data?.error || "Reset failed.");
    }
  };

  return (
    <div className="page-center">
      <div className="card-ars p-4" style={{ width: 420 }}>
        <h2 className="page-title">Set a new password</h2>
        {done ? (
          <Alert variant="success">
            Password updated. <Link to="/login">Sign in</Link>
          </Alert>
        ) : (
          <Form onSubmit={onSubmit}>
            {error ? <Alert variant="danger">{error}</Alert> : null}
            <Form.Group className="mb-3">
              <Form.Label>New password</Form.Label>
              <Form.Control type="password" required minLength={8} value={password} onChange={(e) => setPassword(e.target.value)} />
            </Form.Group>
            <Button type="submit" className="w-100" style={{ background: "#1b365d", border: 0 }}>
              Update password
            </Button>
          </Form>
        )}
      </div>
    </div>
  );
}
