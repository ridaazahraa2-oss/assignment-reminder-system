import { useState } from "react";
import { Alert, Button, Form } from "react-bootstrap";
import api from "../api/client";
import { useAuth } from "../context/AuthContext";

export default function Profile() {
  const { user, refreshUser } = useAuth();
  const [name, setName] = useState(user.name);
  const [emailNotifications, setEmailNotifications] = useState(user.email_notifications);
  const [passwords, setPasswords] = useState({ current_password: "", new_password: "" });
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");

  const saveProfile = async (e) => {
    e.preventDefault();
    setError("");
    try {
      await api.patch("/auth/me/", { name, email_notifications: emailNotifications });
      await refreshUser();
      setMessage("Profile saved.");
    } catch {
      setError("Could not save profile.");
    }
  };

  const changePassword = async (e) => {
    e.preventDefault();
    setError("");
    try {
      await api.post("/auth/change-password/", passwords);
      setPasswords({ current_password: "", new_password: "" });
      setMessage("Password updated.");
    } catch (err) {
      setError(err.response?.data?.error || "Could not change password.");
    }
  };

  return (
    <div style={{ maxWidth: 640 }}>
      <h1 className="page-title">Profile & settings</h1>
      {message ? <Alert variant="success">{message}</Alert> : null}
      {error ? <Alert variant="danger">{error}</Alert> : null}
      <Form className="card-ars p-4 mb-3" onSubmit={saveProfile}>
        <Form.Group className="mb-3">
          <Form.Label>Name</Form.Label>
          <Form.Control value={name} onChange={(e) => setName(e.target.value)} />
        </Form.Group>
        <Form.Group className="mb-3">
          <Form.Label>Email</Form.Label>
          <Form.Control value={user.email} disabled />
        </Form.Group>
        <Form.Group className="mb-3">
          <Form.Label>Role</Form.Label>
          <Form.Control value={user.role} disabled className="text-capitalize" />
        </Form.Group>
        <Form.Check
          className="mb-3"
          type="switch"
          label="Email deadline reminders"
          checked={emailNotifications}
          onChange={(e) => setEmailNotifications(e.target.checked)}
        />
        <Button type="submit" style={{ background: "#1b365d", border: 0 }}>Save profile</Button>
      </Form>
      <Form className="card-ars p-4" onSubmit={changePassword}>
        <h5>Change password</h5>
        <Form.Group className="mb-3">
          <Form.Label>Current password</Form.Label>
          <Form.Control type="password" required value={passwords.current_password} onChange={(e) => setPasswords({ ...passwords, current_password: e.target.value })} />
        </Form.Group>
        <Form.Group className="mb-3">
          <Form.Label>New password</Form.Label>
          <Form.Control type="password" required minLength={8} value={passwords.new_password} onChange={(e) => setPasswords({ ...passwords, new_password: e.target.value })} />
        </Form.Group>
        <Button type="submit" variant="outline-secondary">Update password</Button>
      </Form>
    </div>
  );
}
