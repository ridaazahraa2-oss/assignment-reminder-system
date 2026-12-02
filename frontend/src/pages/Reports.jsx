import { useEffect, useState } from "react";
import { Button, Card, Form } from "react-bootstrap";
import { Bar, Line } from "react-chartjs-2";
import {
  BarElement,
  CategoryScale,
  Chart as ChartJS,
  Legend,
  LinearScale,
  LineElement,
  PointElement,
  Tooltip,
} from "chart.js";
import api from "../api/client";

ChartJS.register(CategoryScale, LinearScale, PointElement, LineElement, BarElement, Tooltip, Legend);

export default function Reports() {
  const [period, setPeriod] = useState("weekly");
  const [stats, setStats] = useState(null);

  useEffect(() => {
    api.get("/analytics/", { params: { period } }).then((res) => setStats(res.data));
  }, [period]);

  const download = async () => {
    const res = await api.get("/analytics/pdf/", {
      params: { period },
      responseType: "blob",
    });
    const url = window.URL.createObjectURL(res.data);
    const a = document.createElement("a");
    a.href = url;
    a.download = `ars-${period}-report.pdf`;
    a.click();
    window.URL.revokeObjectURL(url);
  };

  if (!stats) return <p>Loading…</p>;

  const trendLabels = (stats.trend || []).map((d) => d.date.slice(5));
  const lineData = {
    labels: trendLabels,
    datasets: [
      {
        label: "Due",
        data: stats.trend.map((d) => d.due),
        borderColor: "#1b365d",
        backgroundColor: "rgba(27,54,93,0.15)",
        tension: 0.3,
      },
      {
        label: "Completed",
        data: stats.trend.map((d) => d.completed),
        borderColor: "#0f766e",
        tension: 0.3,
      },
      {
        label: "Overdue",
        data: stats.trend.map((d) => d.overdue),
        borderColor: "#b91c1c",
        tension: 0.3,
      },
    ],
  };

  const barSource = stats.by_class || stats.by_subject || [];
  const barData = {
    labels: barSource.map((r) => r["assignment__classroom__name"] || r["assignment__classroom__subject__name"] || r["assignment__classroom__subject"] || r.priority),
    datasets: [
      {
        label: "Total",
        data: barSource.map((r) => r.count),
        backgroundColor: "#1b365d",
      },
      {
        label: "Completed",
        data: barSource.map((r) => r.completed || 0),
        backgroundColor: "#0f766e",
      },
      {
        label: "Overdue",
        data: barSource.map((r) => r.overdue || 0),
        backgroundColor: "#dc2626",
      },
    ],
  };

  return (
    <div>
      <div className="d-flex justify-content-between align-items-center mb-3">
        <h1 className="page-title mb-0">Reports & analytics</h1>
        <div className="d-flex gap-2">
          <Form.Select value={period} onChange={(e) => setPeriod(e.target.value)} style={{ width: 160 }}>
            <option value="weekly">Weekly</option>
            <option value="monthly">Monthly</option>
          </Form.Select>
          <Button style={{ background: "#1b365d", border: 0 }} onClick={download}>Download PDF</Button>
        </div>
      </div>
      <div className="stat-grid mb-4">
        <div className="stat-card"><div className="label">Total</div><div className="value">{stats.total}</div></div>
        <div className="stat-card"><div className="label">Completed</div><div className="value">{stats.completed}</div></div>
        <div className="stat-card"><div className="label">Overdue</div><div className="value">{stats.overdue}</div></div>
        <div className="stat-card"><div className="label">Completion rate</div><div className="value">{stats.completion_rate}%</div></div>
        {stats.quizzes_taken != null ? (
          <div className="stat-card"><div className="label">Quizzes taken</div><div className="value">{stats.quizzes_taken}</div></div>
        ) : null}
      </div>
      <Card className="card-ars p-3 mb-3">
        <h5>Deadline trend</h5>
        <Line data={lineData} />
      </Card>
      {barSource.length ? (
        <Card className="card-ars p-3">
          <h5>{stats.by_class ? "By class" : "By subject"}</h5>
          <Bar data={barData} />
        </Card>
      ) : null}
    </div>
  );
}
