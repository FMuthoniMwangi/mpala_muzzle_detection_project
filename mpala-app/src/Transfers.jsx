
import { useMemo, useState } from "react";
import {
  ArrowLeftRight,
  Plus,
  Search,
  CheckCircle2,
  Clock3,
  XCircle,
  X,
  ShieldCheck,
} from "lucide-react";
import "./index.css";

const initialTransfers = [
  {
    id: 1,
    animalId: "066",
    seller: "Demo Seller",
    buyer: "Demo Buyer",
    date: "2026-12-18",
    status: "Pending",
  },
  {
    id: 2,
    animalId: "M118",
    seller: "Demo Seller",
    buyer: "Demo Buyer 2",
    date: "2026-12-12",
    status: "Accepted",
  },
];

export default function Transfers() {
  const [transfers, setTransfers] = useState(initialTransfers);
  const [showForm, setShowForm] = useState(false);
  const [search, setSearch] = useState("");
  const [filter, setFilter] = useState("All");

  const [form, setForm] = useState({
    animalId: "",
    seller: "",
    buyer: "",
    date: new Date().toISOString().slice(0, 10),
  });

  const filteredTransfers = useMemo(() => {
    return transfers.filter((transfer) => {
      const matchesSearch =
        transfer.animalId.toLowerCase().includes(search.toLowerCase()) ||
        transfer.seller.toLowerCase().includes(search.toLowerCase()) ||
        transfer.buyer.toLowerCase().includes(search.toLowerCase());

      const matchesFilter =
        filter === "All" || transfer.status === filter;

      return matchesSearch && matchesFilter;
    });
  }, [transfers, search, filter]);

  const updateForm = (field, value) => {
    setForm((previous) => ({
      ...previous,
      [field]: value,
    }));
  };

  const submitTransfer = (event) => {
    event.preventDefault();

    if (!form.animalId.trim() || !form.seller.trim() || !form.buyer.trim()) {
      return;
    }

    if (form.seller.trim().toLowerCase() === form.buyer.trim().toLowerCase()) {
      alert("Seller and buyer cannot be the same person.");
      return;
    }

    const newTransfer = {
      id: Date.now(),
      animalId: form.animalId.trim().toUpperCase(),
      seller: form.seller.trim(),
      buyer: form.buyer.trim(),
      date: form.date,
      status: "Pending",
    };

    setTransfers((previous) => [newTransfer, ...previous]);
    setForm({
      animalId: "",
      seller: "",
      buyer: "",
      date: new Date().toISOString().slice(0, 10),
    });
    setShowForm(false);
  };

  const updateStatus = (id, status) => {
    setTransfers((previous) =>
      previous.map((transfer) =>
        transfer.id === id ? { ...transfer, status } : transfer
      )
    );
  };

  const pendingCount = transfers.filter(
    (transfer) => transfer.status === "Pending"
  ).length;

  const acceptedCount = transfers.filter(
    (transfer) => transfer.status === "Accepted"
  ).length;

  const rejectedCount = transfers.filter(
    (transfer) => transfer.status === "Rejected"
  ).length;

  const statusIcon = (status) => {
    if (status === "Accepted") return <CheckCircle2 size={16} />;
    if (status === "Rejected") return <XCircle size={16} />;
    return <Clock3 size={16} />;
  };

  return (
    <div className="transfers-page">
      <div className="page-heading">
        <div>
          <h1>Ownership Transfers</h1>
          <p>Manage cattle ownership changes and transfer requests.</p>
        </div>

        <button
          className="primary-button"
          onClick={() => setShowForm(true)}
        >
          <Plus size={18} />
          New Transfer
        </button>
      </div>

      <div className="transfer-summary">
        <div className="transfer-stat">
          <span className="transfer-stat-icon pending">
            <Clock3 size={20} />
          </span>
          <div>
            <p>Pending</p>
            <h2>{pendingCount}</h2>
          </div>
        </div>

        <div className="transfer-stat">
          <span className="transfer-stat-icon accepted">
            <CheckCircle2 size={20} />
          </span>
          <div>
            <p>Accepted</p>
            <h2>{acceptedCount}</h2>
          </div>
        </div>

        <div className="transfer-stat">
          <span className="transfer-stat-icon rejected">
            <XCircle size={20} />
          </span>
          <div>
            <p>Rejected</p>
            <h2>{rejectedCount}</h2>
          </div>
        </div>
      </div>

      {showForm && (
        <div className="transfer-form-panel">
          <div className="transfer-form-heading">
            <div>
              <h2>Create Transfer Request</h2>
              <p>Enter the details of the proposed ownership transfer.</p>
            </div>
            <button
              className="icon-button"
              onClick={() => setShowForm(false)}
              aria-label="Close form"
            >
              <X size={20} />
            </button>
          </div>

          <form onSubmit={submitTransfer}>
            <div className="transfer-form-grid">
              <label>
                Animal ID
                <input
                  type="text"
                  placeholder="e.g. M118"
                  value={form.animalId}
                  onChange={(event) =>
                    updateForm("animalId", event.target.value)
                  }
                  required
                />
              </label>

              <label>
                Current Owner / Seller
                <input
                  type="text"
                  placeholder="Enter seller's name"
                  value={form.seller}
                  onChange={(event) =>
                    updateForm("seller", event.target.value)
                  }
                  required
                />
              </label>

              <label>
                New Owner / Buyer
                <input
                  type="text"
                  placeholder="Enter buyer's name"
                  value={form.buyer}
                  onChange={(event) =>
                    updateForm("buyer", event.target.value)
                  }
                  required
                />
              </label>

              <label>
                Proposed Transfer Date
                <input
                  type="date"
                  value={form.date}
                  onChange={(event) =>
                    updateForm("date", event.target.value)
                  }
                  required
                />
              </label>
            </div>

            <div className="transfer-form-actions">
              <button
                type="button"
                className="secondary-button"
                onClick={() => setShowForm(false)}
              >
                Cancel
              </button>
              <button type="submit" className="primary-button">
                Submit Request
              </button>
            </div>
          </form>
        </div>
      )}

      <div className="transfer-history-panel">
        <div className="transfer-history-heading">
          <div>
            <h2>Transfer History</h2>
            <p>Review and manage ownership transfer requests.</p>
          </div>
        </div>

        <div className="transfer-toolbar">
          <div className="transfer-search">
            <Search size={18} />
            <input
              type="text"
              placeholder="Search animal ID or owner..."
              value={search}
              onChange={(event) => setSearch(event.target.value)}
            />
          </div>

          <select
            value={filter}
            onChange={(event) => setFilter(event.target.value)}
          >
            <option value="All">All Statuses</option>
            <option value="Pending">Pending</option>
            <option value="Accepted">Accepted</option>
            <option value="Rejected">Rejected</option>
          </select>
        </div>

        <div className="transfer-table-wrapper">
          <table className="transfer-table">
            <thead>
              <tr>
                <th>Animal ID</th>
                <th>Current Owner</th>
                <th>New Owner</th>
                <th>Transfer Date</th>
                <th>Status</th>
                <th>Action</th>
              </tr>
            </thead>

            <tbody>
              {filteredTransfers.map((transfer) => (
                <tr key={transfer.id}>
                  <td>
                    <strong>{transfer.animalId}</strong>
                  </td>
                  <td>{transfer.seller}</td>
                  <td>{transfer.buyer}</td>
                  <td>{transfer.date}</td>
                  <td>
                    <span
                      className={`transfer-status ${transfer.status.toLowerCase()}`}
                    >
                      {statusIcon(transfer.status)}
                      {transfer.status}
                    </span>
                  </td>
                  <td>
                    {transfer.status === "Pending" ? (
                      <div className="transfer-actions">
                        <button
                          className="accept-transfer"
                          onClick={() =>
                            updateStatus(transfer.id, "Accepted")
                          }
                        >
                          Accept
                        </button>
                        <button
                          className="reject-transfer"
                          onClick={() =>
                            updateStatus(transfer.id, "Rejected")
                          }
                        >
                          Reject
                        </button>
                      </div>
                    ) : (
                      <span className="transfer-completed">Completed</span>
                    )}
                  </td>
                </tr>
              ))}

              {filteredTransfers.length === 0 && (
                <tr>
                  <td colSpan="6" className="transfer-empty">
                    No transfer records found.
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>

        <div className="transfer-demo-note">
          <ShieldCheck size={18} />
          <p>
            Demo records are illustrative. Accepting a request here only
            changes its prototype status; actual ownership verification,
            buyer authorization and ownership-history updates require
            backend integration.
          </p>
        </div>
      </div>
    </div>
  );
}
