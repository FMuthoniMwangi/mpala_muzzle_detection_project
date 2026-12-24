
import { useState } from "react";
import {
  Settings as SettingsIcon,
  User,
  Building2,
  Bell,
  Shield,
  Save,
  CheckCircle2,
} from "lucide-react";
import "./index.css";

export default function Settings() {
  const [activeTab, setActiveTab] = useState("Farm Details");
  const [saved, setSaved] = useState(false);

  const [farm, setFarm] = useState({
    name: "My Farm",
    location: "",
    phone: "",
    email: "",
  });

  const [profile, setProfile] = useState({
    name: "",
    email: "",
    phone: "",
    role: "Farm Owner",
  });

  const [preferences, setPreferences] = useState({
    vaccination: true,
    treatment: true,
    reproduction: true,
    transfers: true,
  });

  const [security, setSecurity] = useState({
    twoFactor: false,
    loginAlerts: true,
  });

  const tabs = [
    { name: "Farm Details", icon: Building2 },
    { name: "User Profile", icon: User },
    { name: "Notifications", icon: Bell },
    { name: "Security", icon: Shield },
  ];

  const updateField = (setter, field, value) => {
    setter((previous) => ({ ...previous, [field]: value }));
    setSaved(false);
  };

  const handleSave = (event) => {
    event.preventDefault();
    setSaved(true);
  };

  return (
    <div className="settings-page">
      <div className="page-heading">
        <div>
          <h1>Settings</h1>
          <p>Manage your farm, account and application preferences.</p>
        </div>
      </div>

      <div className="settings-layout">
        <aside className="settings-sidebar">
          <div className="settings-sidebar-heading">
            <SettingsIcon size={17} />
            <span>Preferences</span>
          </div>

          {tabs.map((tab) => {
            const Icon = tab.icon;

            return (
              <button
                key={tab.name}
                type="button"
                className={`settings-tab ${
                  activeTab === tab.name ? "active" : ""
                }`}
                onClick={() => {
                  setActiveTab(tab.name);
                  setSaved(false);
                }}
              >
                <Icon size={18} />
                {tab.name}
              </button>
            );
          })}
        </aside>

        <section className="settings-content">
          <form onSubmit={handleSave}>
            {activeTab === "Farm Details" && (
              <>
                <div className="settings-section-heading">
                  <h2>Farm Details</h2>
                  <p>Update the information associated with your farm.</p>
                </div>

                <div className="settings-fields">
                  <label>
                    Farm Name
                    <input
                      value={farm.name}
                      onChange={(e) =>
                        updateField(setFarm, "name", e.target.value)
                      }
                      placeholder="Enter farm name"
                    />
                  </label>

                  <label>
                    Farm Location
                    <input
                      value={farm.location}
                      onChange={(e) =>
                        updateField(setFarm, "location", e.target.value)
                      }
                      placeholder="County, town or area"
                    />
                  </label>

                  <label>
                    Farm Contact Number
                    <input
                      value={farm.phone}
                      onChange={(e) =>
                        updateField(setFarm, "phone", e.target.value)
                      }
                      placeholder="Enter contact number"
                    />
                  </label>

                  <label>
                    Farm Email
                    <input
                      type="email"
                      value={farm.email}
                      onChange={(e) =>
                        updateField(setFarm, "email", e.target.value)
                      }
                      placeholder="Enter farm email"
                    />
                  </label>
                </div>
              </>
            )}

            {activeTab === "User Profile" && (
              <>
                <div className="settings-section-heading">
                  <h2>User Profile</h2>
                  <p>Manage your personal account information.</p>
                </div>

                <div className="settings-fields">
                  <label>
                    Full Name
                    <input
                      value={profile.name}
                      onChange={(e) =>
                        updateField(setProfile, "name", e.target.value)
                      }
                      placeholder="Enter your full name"
                    />
                  </label>

                  <label>
                    Email Address
                    <input
                      type="email"
                      value={profile.email}
                      onChange={(e) =>
                        updateField(setProfile, "email", e.target.value)
                      }
                      placeholder="Enter your email"
                    />
                  </label>

                  <label>
                    Phone Number
                    <input
                      value={profile.phone}
                      onChange={(e) =>
                        updateField(setProfile, "phone", e.target.value)
                      }
                      placeholder="Enter your phone number"
                    />
                  </label>

                  <label>
                    Account Role
                    <select
                      value={profile.role}
                      onChange={(e) =>
                        updateField(setProfile, "role", e.target.value)
                      }
                    >
                      <option>Farm Owner</option>
                      <option>Farm Manager</option>
                      <option>Farm Worker</option>
                      <option>Veterinarian</option>
                    </select>
                  </label>
                </div>
              </>
            )}

            {activeTab === "Notifications" && (
              <>
                <div className="settings-section-heading">
                  <h2>Notification Preferences</h2>
                  <p>Choose which farm reminders you want to receive.</p>
                </div>

                <div className="settings-options">
                  {[
                    ["vaccination", "Vaccination Reminders", "Upcoming vaccination dates."],
                    ["treatment", "Treatment Follow-ups", "Scheduled treatment reviews."],
                    ["reproduction", "Reproductive Events", "Reproductive record reminders."],
                    ["transfers", "Ownership Transfers", "Pending transfer requests."],
                  ].map(([key, title, description]) => (
                    <div className="settings-option" key={key}>
                      <div>
                        <h3>{title}</h3>
                        <p>{description}</p>
                      </div>
                      <input
                        type="checkbox"
                        checked={preferences[key]}
                        onChange={(e) =>
                          updateField(setPreferences, key, e.target.checked)
                        }
                      />
                    </div>
                  ))}
                </div>
              </>
            )}

            {activeTab === "Security" && (
              <>
                <div className="settings-section-heading">
                  <h2>Security</h2>
                  <p>Manage account security preferences.</p>
                </div>

                <div className="settings-options">
                  <div className="settings-option">
                    <div>
                      <h3>Two-Factor Authentication</h3>
                      <p>Require an additional verification step when signing in.</p>
                    </div>
                    <input
                      type="checkbox"
                      checked={security.twoFactor}
                      onChange={(e) =>
                        updateField(setSecurity, "twoFactor", e.target.checked)
                      }
                    />
                  </div>

                  <div className="settings-option">
                    <div>
                      <h3>Login Alerts</h3>
                      <p>Receive alerts when a new login is detected.</p>
                    </div>
                    <input
                      type="checkbox"
                      checked={security.loginAlerts}
                      onChange={(e) =>
                        updateField(setSecurity, "loginAlerts", e.target.checked)
                      }
                    />
                  </div>
                </div>

                <div className="settings-security-note">
                  These security controls are placeholders until authentication
                  is connected to the backend.
                </div>
              </>
            )}

            <div className="settings-save-area">
              {saved && (
                <span className="settings-saved-message">
                  <CheckCircle2 size={16} />
                  Changes saved locally
                </span>
              )}

              <button type="submit" className="primary-button">
                <Save size={17} />
                Save Changes
              </button>
            </div>
          </form>
        </section>
      </div>
    </div>
  );
}
