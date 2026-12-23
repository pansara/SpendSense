
import { useEffect, useMemo, useState } from "react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Legend,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

import { getTransactions, uploadTransactions } from "./services/api";
import type { Transaction } from "./types/transaction";
import "./App.css";

function App() {
  const [transactions, setTransactions] = useState<Transaction[]>([]);
  const [loading, setLoading] = useState(true);
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");

  async function loadTransactions() {
    try {
      setError("");
      const result = await getTransactions();
      setTransactions(result.transactions);
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Something went wrong."
      );
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    void loadTransactions();
  }, []);

  async function handleUpload(
    event: React.ChangeEvent<HTMLInputElement>
  ) {
    const file = event.target.files?.[0];

    if (!file) return;

    setError("");
    setMessage("");

    if (!file.name.toLowerCase().endsWith(".csv")) {
      setError("Please select a CSV file.");
      event.target.value = "";
      return;
    }

    try {
      setUploading(true);

      const result = await uploadTransactions(file);

      setMessage(
        `Upload complete. ${result.inserted_rows ?? 0} new transactions saved, ` +
        `${result.duplicate_rows ?? 0} duplicates skipped.`
      );

      await loadTransactions();
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Upload failed."
      );
    } finally {
      setUploading(false);
      event.target.value = "";
    }
  }

  const summary = useMemo(() => {
    const income = transactions
      .filter((t) => t.amount > 0)
      .reduce((sum, t) => sum + t.amount, 0);

    const expenses = transactions
      .filter((t) => t.amount < 0)
      .reduce((sum, t) => sum + Math.abs(t.amount), 0);

    return {
      income,
      expenses,
      balance: income - expenses,
    };
  }, [transactions]);

  const CATEGORY_COLORS = [
    "#4786c7",
    "#269b75",
    "#e58a60",
    "#9575cd",
    "#d6a746",
    "#5bafbd",
    "#cf718d",
  ];

  const categoryData = useMemo(() => {
    const totals: Record<string, number> = {};

    transactions
      .filter((transaction) => transaction.amount < 0)
      .forEach((transaction) => {
        totals[transaction.category] =
          (totals[transaction.category] || 0) +
          Math.abs(transaction.amount);
      });

    return Object.entries(totals).map(([name, value], index) => ({
      name,
      value: Number(value.toFixed(2)),
      fill: CATEGORY_COLORS[index % CATEGORY_COLORS.length],
    }));
  }, [transactions]);

  const monthlyData = useMemo(() => {
    const totals: Record<string, { income: number; expenses: number }> = {};

    transactions.forEach((t) => {
      const month = t.transaction_date.slice(0, 7);

      if (!totals[month]) {
        totals[month] = { income: 0, expenses: 0 };
      }

      if (t.amount > 0) {
        totals[month].income += t.amount;
      } else {
        totals[month].expenses += Math.abs(t.amount);
      }
    });

    return Object.entries(totals)
      .sort(([a], [b]) => a.localeCompare(b))
      .map(([month, values]) => ({
        month,
        income: Number(values.income.toFixed(2)),
        expenses: Number(values.expenses.toFixed(2)),
      }));
  }, [transactions]);

  const currency = (value: number) =>
    new Intl.NumberFormat("en-CA", {
      style: "currency",
      currency: "CAD",
    }).format(value);

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-icon">S</div>
          <span>SpendSense</span>
        </div>

        <nav>
          <a className="nav-link active" href="#overview">Overview</a>
          <a className="nav-link" href="#import">Import data</a>
          <a className="nav-link" href="#analytics">Analytics</a>
          <a className="nav-link" href="#transactions">Transactions</a>
        </nav>

        <div className="sidebar-note">
          <strong>Your money, clearer.</strong>
          <p>Understand your spending with SpendSense.</p>
        </div>
      </aside>

      <main className="main-content">
        <header className="topbar">
          <div>
            <p className="eyebrow">PERSONAL FINANCE</p>
            <h1>Overview</h1>
          </div>
          <span className="status-pill">Local demo</span>
        </header>

        <section id="overview">
          <div className="section-heading">
            <div>
              <h2>Your financial snapshot</h2>
              <p>A summary of your imported transactions.</p>
            </div>
          </div>

          <div className="summary-grid">
            <div className="summary-card">
              <span>Total income</span>
              <strong>{currency(summary.income)}</strong>
              <small>Money received</small>
            </div>

            <div className="summary-card">
              <span>Total expenses</span>
              <strong>{currency(summary.expenses)}</strong>
              <small>Money spent</small>
            </div>

            <div className="summary-card">
              <span>Net balance</span>
              <strong>{currency(summary.balance)}</strong>
              <small>Income minus expenses</small>
            </div>

            <div className="summary-card">
              <span>Transactions</span>
              <strong>{transactions.length}</strong>
              <small>Imported records</small>
            </div>
          </div>
        </section>

        <section id="import" className="upload-panel">
          <div>
            <h2>Import transactions</h2>
            <p>Upload a bank transaction CSV to update your dashboard.</p>
          </div>

          <label className="upload-button">
            {uploading ? "Uploading..." : "Choose CSV file"}
            <input
              type="file"
              accept=".csv"
              onChange={handleUpload}
              disabled={uploading}
            />
          </label>

          {message && <p className="success-message">{message}</p>}
          {error && <p className="error-message">{error}</p>}
        </section>

        <section id="analytics">
          <div className="section-heading">
            <div>
              <h2>Spending analytics</h2>
              <p>Explore where your money goes.</p>
            </div>
          </div>

          <div className="chart-grid">
            <div className="chart-card">
              <h3>Income vs expenses</h3>

              {monthlyData.length === 0 ? (
                <p className="empty-state">Upload transactions to see your chart.</p>
              ) : (
                <ResponsiveContainer width="100%" height={280}>
                  <BarChart data={monthlyData}>
                    <CartesianGrid strokeDasharray="3 3" vertical={false} />
                    <XAxis dataKey="month" />
                    <YAxis />
                    <Tooltip formatter={(value) => currency(Number(value))} />
                    <Legend />
                    <Bar dataKey="income" fill="#269b75" radius={[5, 5, 0, 0]} />
                    <Bar dataKey="expenses" fill="#e58a60" radius={[5, 5, 0, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              )}
            </div>

            <div className="chart-card">
              <h3>Expenses by category</h3>

              {categoryData.length === 0 ? (
                <p className="empty-state">No expense categories to display yet.</p>
              ) : (
                <ResponsiveContainer width="100%" height={280}>
                  <PieChart>
                    <Pie
                      data={categoryData}
                      dataKey="value"
                      nameKey="name"
                      cx="50%"
                      cy="50%"
                      outerRadius={90}
                      label
                      stroke="#ffffff"
                      strokeWidth={2}
                    />
                    <Tooltip formatter={(value) => currency(Number(value))} />
                  </PieChart>
                </ResponsiveContainer>
              )}
            </div>
          </div>
        </section>

        <section id="transactions">
          <div className="section-heading">
            <div>
              <h2>Recent transactions</h2>
              <p>Your latest imported activity.</p>
            </div>
            <span className="record-count">{transactions.length} records</span>
          </div>

          <div className="table-card">
            {loading ? (
              <p className="empty-state">Loading transactions...</p>
            ) : transactions.length === 0 ? (
              <p className="empty-state">
                No transactions yet. Import a CSV to get started.
              </p>
            ) : (
              <div className="table-scroll">
                <table>
                  <thead>
                    <tr>
                      <th>Date</th>
                      <th>Description</th>
                      <th>Category</th>
                      <th>Type</th>
                      <th className="amount-column">Amount</th>
                    </tr>
                  </thead>
                  <tbody>
                    {transactions.slice(0, 20).map((t) => (
                      <tr key={t.id}>
                        <td>{t.transaction_date}</td>
                        <td>{t.description}</td>
                        <td><span className="category-pill">{t.category}</span></td>
                        <td>{t.transaction_type}</td>
                        <td className={`amount-column ${t.amount >= 0 ? "income" : "expense"}`}>
                          {currency(t.amount)}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </div>
        </section>

        <footer>
          SpendSense · Personal finance analytics · Portfolio MVP
        </footer>
      </main>
    </div>
  );
}

export default App;
