
import { useMemo, useState } from "react";
import {
  Bell,
  Syringe,
  HeartPulse,
  CalendarDays,
  ArrowLeftRight,
  CheckCheck,
  Check,
  Trash2,
  Filter,
} from "lucide-react";
import "./index.css";

const initialNotifications = [
  {
    id: 1,
    title: "Vaccination reminder",
    message: "Animal 066 is due for its scheduled vaccination.",
    type: "Vaccination",
    date: "2026-12-22",
    read: false,
  },
  {
    id: 2,
    title: "Treatment follow-up",
    message: "Follow-up treatment record required for animal M118.",
    type: "Treatment",
    date: "2026-12-21",
    read: false,
  },
  {
    id: 3,
    title: "Transfer awaiting acceptance",
    message: "The ownership transfer request for animal L32 is awaiting buyer confirmation.",
    type: "Transfer",
    date: "2026-12-20",
    read: false,
  },
  {
    id: 4,
    title: "Reproductive record reminder",
    message: "Review the next reproductive record update for animal 066.",
    type: "Reproduction",
    date: "2026-12-18",
    read: true,
  },
  {
    id: 5,
    title: "Health record updated",
    message: "A treatment record was added for animal M118.",
    type: "Health",
    date: "2026-12-16",
    read: true,
  },
];

export default function Notifications() {
  const [notifications, setNotifications] = useState(initialNotifications);
  const [filter, setFilter] = useState("All");
  const [view, setView] = useState("All");

  const unreadCount = notifications.filter((item) => !item.read).length;

  const filteredNotifications = useMemo(() => {
    return notifications.filter((item) => {
      const matchesType = filter === "All" || item.type === filter;
      const matchesView =
        view === "All" ||
        (view === "Unread" && !item.read) ||
        (view === "Read" && item.read);

      return matchesType && matchesView;
    });
  }, [notifications, filter, view]);

  const markAsRead = (id) => {
    setNotifications((previous) =>
      previous.map((item) =>
        item.id === id ? { ...item, read: true } : item
      )
    );
  };

  const markAllAsRead = () => {
    setNotifications((previous) =>
      previous.map((item) => ({ ...item, read: true }))
    );
  };

  const deleteNotification = (id) => {
    setNotifications((previous) =>
      previous.filter((item) => item.id !== id)
    );
  };

  const getIcon = (type) => {
    const icons = {
      Vaccination: <Syringe size={19} />,
      Treatment: <HeartPulse size={19} />,
      Transfer: <ArrowLeftRight size={19} />,
      Reproduction: <CalendarDays size={19} />,
      Health: <HeartPulse size={19} />,
    };

    return icons[type] || <Bell size={19} />;
  };

  return (
    <div className="notifications-page">
      <div className="page-heading">
        <div>
          <h1>Notifications</h1>
          <p>Keep track of reminders and important farm activities.</p>
        </div>

        <button
          className="notification-mark-all"
          onClick={markAllAsRead}
          disabled={unreadCount === 0}
        >
          <CheckCheck size={17} />
          Mark all as read
        </button>
      </div>

      <div className="notification-overview">
        <div className="notification-overview-icon">
          <Bell size={22} />
        </div>
        <div>
          <h2>{unreadCount} unread notifications</h2>
          <p>You have {notifications.length} notifications in total.</p>
        </div>
      </div>

      <div className="notification-controls">
        <div className="notification-view-tabs">
          {["All", "Unread", "Read"].map((item) => (
            <button
              key={item}
              className={view === item ? "active" : ""}
              onClick={() => setView(item)}
            >
              {item}
              {item === "Unread" && (
                <span className="notification-tab-count">
                  {unreadCount}
                </span>
              )}
            </button>
          ))}
        </div>

        <div className="notification-filter">
          <Filter size={16} />
          <select
            value={filter}
            onChange={(event) => setFilter(event.target.value)}
          >
            <option value="All">All categories</option>
            <option value="Vaccination">Vaccination</option>
            <option value="Treatment">Treatment</option>
            <option value="Transfer">Transfer</option>
            <option value="Reproduction">Reproduction</option>
            <option value="Health">Health</option>
          </select>
        </div>
      </div>

      <div className="notification-list">
        {filteredNotifications.length > 0 ? (
          filteredNotifications.map((item) => (
            <div
              key={item.id}
              className={`notification-item ${item.read ? "read" : "unread"}`}
            >
              <div className={`notification-type-icon ${item.type.toLowerCase()}`}>
                {getIcon(item.type)}
              </div>

              <div className="notification-content">
                <div className="notification-title-row">
                  <h3>{item.title}</h3>
                  {!item.read && <span className="unread-indicator" />}
                </div>

                <p>{item.message}</p>

                <div className="notification-metadata">
                  <span>{item.type}</span>
                  <span>{item.date}</span>
                </div>
              </div>

              <div className="notification-actions">
                {!item.read && (
                  <button
                    title="Mark as read"
                    aria-label="Mark as read"
                    onClick={() => markAsRead(item.id)}
                  >
                    <Check size={17} />
                  </button>
                )}

                <button
                  title="Delete notification"
                  aria-label="Delete notification"
                  onClick={() => deleteNotification(item.id)}
                >
                  <Trash2 size={17} />
                </button>
              </div>
            </div>
          ))
        ) : (
          <div className="notification-empty">
            <Bell size={30} />
            <h3>No notifications found</h3>
            <p>There are no notifications matching this filter.</p>
          </div>
        )}
      </div>

      <div className="notification-demo-note">
        These are illustrative demo notifications. Automatic reminders and
        real-time alerts will require backend integration with animal records,
        scheduled dates and transfer requests.
      </div>
    </div>
  );
}
