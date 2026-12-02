import { useEffect, useState } from "react";
import { Button, Card, Form } from "react-bootstrap";
import { useParams } from "react-router-dom";
import api from "../api/client";

export default function ForumTopicPage() {
  const { id } = useParams();
  const [topic, setTopic] = useState(null);
  const [body, setBody] = useState("");

  const load = () => api.get(`/communication/forum/topics/${id}/`).then((r) => setTopic(r.data));
  useEffect(() => { load(); }, [id]);

  const reply = async (e) => {
    e.preventDefault();
    await api.post(`/communication/forum/topics/${id}/`, { body });
    setBody("");
    load();
  };

  if (!topic) return <p>Loading…</p>;
  return (
    <div style={{ maxWidth: 760 }}>
      <h1 className="page-title">{topic.title}</h1>
      {(topic.posts || []).map((p) => (
        <Card key={p.id} className="card-ars p-3 mb-2">
          <div className="small text-muted">{p.author_name} · {new Date(p.created_at).toLocaleString()}</div>
          <p className="mb-0">{p.body}</p>
        </Card>
      ))}
      <Form onSubmit={reply}>
        <Form.Control as="textarea" rows={3} className="mb-2" value={body} onChange={(e) => setBody(e.target.value)} />
        <Button type="submit" style={{ background: "#0f766e", border: 0 }}>Reply</Button>
      </Form>
    </div>
  );
}
