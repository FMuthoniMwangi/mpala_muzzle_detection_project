
import { useState } from "react";
import {
  Plus, Search, HeartPulse, Syringe, Pill,
  CalendarDays, X, CheckCircle2, ClipboardList
} from "lucide-react";
import "./index.css";

const initialRecords = [
  {
    id: 1,
    animalId: "066",
    type: "Vaccination",
    description: "Routine vaccination",
    date: "2026-12-10",
    notes: "Illustrative record",
  },
  {
    id: 2,
    animalId: "M118",
    type: "Treatment",
    description: "General veterinary treatment",
    date: "2026-12-15",
    notes: "Illustrative record",
  },
];

function HealthRecords() {
  const [records, setRecords] = useState(initialRecords);
  const [showForm, setShowForm] = useState(false);
  const [search, setSearch] = useState("");
  const [filter, setFilter] = useState("All");
  const [form, setForm] = useState({
    animalId: "",
    type: "Vaccination",
    description: "",
    date: "",
    notes: "",
  });
  const [error, setError] = useState("");

  const filteredRecords = records.filter((record) => {
    const matchesSearch =
      record.animalId.toLowerCase().includes(search.toLowerCase()) ||
      record.description.toLowerCase().includes(search.toLowerCase());

    const matchesFilter = filter === "All" || record.type === filter;

    return matchesSearch && matchesFilter;
  });

  const updateField = (field, value) => {
    setForm((previous) => ({ ...previous, [field]: value }));
  };

  const saveRecord = (event) => {
    event.preventDefault();
    setError("");

    if (!form.animalId.trim() || !form.description.trim() || !form.date) {
      setError("Please complete all required fields.");
      return;
    }

    const newRecord = {
      ...form,
      id: Date.now(),
      animalId: form.animalId.trim().toUpperCase(),
    };

    setRecords((previous) => [newRecord, ...previous]);

    setForm({
      animalId: "",
      type: "Vaccination",
      description: "",
      date: "",
      notes: "",
    });

    setShowForm(false);
  };

  const getIcon = (type) => {
    if (type === "Vaccination") return Syringe;
    if (type === "Treatment") return Pill;
    return HeartPulse;
  };

  return (
    <div className="health-page">
      <div className="health-heading">
        <div>
          <h2>Health Records</h2>
          <p>Track vaccinations, treatments and veterinary visits.</p>
        </div>

        <button
          className="primary-button"
          onClick={() => setShowForm(true)}
        >
          <Plus size={17} />
          Add health record
        </button>
      </div>

      <div className="health-summary">
        <div className="health-summary-card">
          <div className="health-summary-icon"><ClipboardList /></div>
          <div>
            <span>Total records</span>
            <strong>{records.length}</strong>
          </div>
        </div>

        <div className="health-summary-card">
          <div className="health-summary-icon"><Syringe /></div>
          <div>
            <span>Vaccinations</span>
            <strong>{records.filter((r) => r.type === "Vaccination").length}</strong>
          </div>
        </div>

        <div className="health-summary-card">
          <div className="health-summary-icon"><Pill /></div>
          <div>
            <span>Treatments</span>
            <strong>{records.filter((r) => r.type === "Treatment").length}</strong>
          </div>
        </div>
      </div>

      {showForm && (
        <form className="panel health-form" onSubmit={saveRecord}>
          <div className="panel-heading">
            <div>
              <h2>New health record</h2>
              <p>Enter the details of the animal's health event.</p>
            </div>
            <button
              type="button"
              className="icon-button"
              onClick={() => setShowForm(false)}
            >
              <X size={19} />
            </button>
          </div>

          <div className="health-form-grid">
            <label>
              Animal ID <span>*</span>
              <input
                value={form.animalId}
                onChange={(e) => updateField("animalId", e.target.value)}
                placeholder="Enter animal ID"
              />
            </label>

            <label>
              Record type <span>*</span>
              <select
                value={form.type}
                onChange={(e) => updateField("type", e.target.value)}
              >
                <option>Vaccination</option>
                <option>Treatment</option>
                <option>Veterinary Visit</option>
                <option>Other</option>
              </select>
            </label>

            <label>
              Description <span>*</span>
              <input
                value={form.description}
                onChange={(e) => updateField("description", e.target.value)}
                placeholder="e.g. Foot-and-mouth vaccination"
              />
            </label>

            <label>
              Date <span>*</span>
              <input
                type="date"
                value={form.date}
                onChange={(e) => updateField("date", e.target.value)}
              />
            </label>
          </div>

          <label className="health-notes-label">
            Additional notes
            <textarea
              value={form.notes}
              onChange={(e) => updateField("notes", e.target.value)}
              placeholder="Add details, observations or veterinary instructions..."
              rows={3}
            />
          </label>

          {error && <p className="upload-error">{error}</p>}

          <div className="health-form-actions">
            <button
              type="button"
              className="secondary-button"
              onClick={() => setShowForm(false)}
            >
              Cancel
            </button>
            <button type="submit" className="primary-button">
              <CheckCircle2 size={17} />
              Save record
            </button>
          </div>
        </form>
      )}

      <div className="panel health-records-panel">
        <div className="panel-heading">
          <div>
            <h2>Health history</h2>
            <p>Recorded animal health events</p>
          </div>
        </div>

        <div className="health-toolbar">
          <div className="table-search">
            <Search size={17} />
            <input
              placeholder="Search animal or record..."
              value={search}
              onChange={(e) => setSearch(e.target.value)}
            />
          </div>

          <select
            className="health-filter"
            value={filter}
            onChange={(e) => setFilter(e.target.value)}
          >
            <option>All</option>
            <option>Vaccination</option>
            <option>Treatment</option>
            <option>Veterinary Visit</option>
            <option>Other</option>
          </select>
        </div>

        {filteredRecords.length === 0 ? (
          <div className="health-empty">
            <HeartPulse size={30} />
            <h3>No health records found</h3>
            <p>Try another search or add a new record.</p>
          </div>
        ) : (
          <div className="health-record-list">
            {filteredRecords.map((record) => {
              const Icon = getIcon(record.type);

              return (
                <div className="health-record-item" key={record.id}>
                  <div className="health-record-icon">
                    <Icon size={20} />
                  </div>

                  <div className="health-record-main">
                    <div className="health-record-title">
                      <h3>{record.description}</h3>
                      <span className="health-type">{record.type}</span>
                    </div>

                    <p>Animal ID: <strong>{record.animalId}</strong></p>

                    {record.notes && (
                      <p className="health-record-notes">{record.notes}</p>
                    )}
                  </div>

                  <div className="health-record-date">
                    <CalendarDays size={15} />
                    {record.date}
                  </div>
                </div>
              );
            })}
          </div>
        )}
      </div>

      <div className="identification-note">
        <HeartPulse size={19} />
        <p>
          <strong>Record keeping:</strong> These records are currently stored
          in browser memory for demonstration. Permanent records, animal
          verification and database storage will be connected to the backend.
        </p>
      </div>
    </div>
  );
}

export default HealthRecords;
