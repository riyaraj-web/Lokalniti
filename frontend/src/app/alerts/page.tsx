"use client";

import { useState, useEffect } from "react";
import { alertsAPI } from "@/lib/api";

interface Alert {
  id: string;
  keyword: string;
  radius_km: number;
  is_active: boolean;
  created_at: string;
}

export default function AlertsPage() {
  const [alerts, setAlerts] = useState<Alert[]>([]);
  const [loading, setLoading] = useState(false);
  const [showNewAlert, setShowNewAlert] = useState(false);
  const [newKeyword, setNewKeyword] = useState("");
  const [newRadius, setNewRadius] = useState(2.0);

  const fetchAlerts = async () => {
    setLoading(true);
    try {
      const response = await alertsAPI.getAlerts();
      setAlerts(response.data);
    } catch (error) {
      console.error("Error fetching alerts:", error);
    } finally {
      setLoading(false);
    }
  };

  const handleCreateAlert = async () => {
    if (!newKeyword.trim()) return;

    try {
      await alertsAPI.createAlert(newKeyword, newRadius);
      setNewKeyword("");
      setNewRadius(2.0);
      setShowNewAlert(false);
      fetchAlerts();
    } catch (error) {
      console.error("Error creating alert:", error);
    }
  };

  const handleToggleAlert = async (alertId: string, isActive: boolean) => {
    try {
      await alertsAPI.updateAlert(alertId, { is_active: !isActive });
      fetchAlerts();
    } catch (error) {
      console.error("Error updating alert:", error);
    }
  };

  const handleDeleteAlert = async (alertId: string) => {
    if (!confirm("Are you sure you want to delete this alert?")) return;

    try {
      await alertsAPI.deleteAlert(alertId);
      fetchAlerts();
    } catch (error) {
      console.error("Error deleting alert:", error);
    }
  };

  useEffect(() => {
    fetchAlerts();
  }, []);

  return (
    <main className="min-h-screen bg-gradient-to-br from-purple-50 to-white">
      <div className="container mx-auto px-4 py-8">
        <header className="text-center mb-8">
          <h1 className="text-4xl font-bold text-purple-700 mb-2">
            Alert Subscriptions
          </h1>
          <p className="text-gray-600">
            Get notified when keywords appear in your area
          </p>
        </header>

        <div className="max-w-3xl mx-auto">
          {/* New Alert Button */}
          <div className="mb-6">
            <button
              onClick={() => setShowNewAlert(!showNewAlert)}
              className="w-full bg-purple-600 text-white px-6 py-3 rounded-lg hover:bg-purple-700 font-medium"
            >
              {showNewAlert ? "Cancel" : "+ Create New Alert"}
            </button>
          </div>

          {/* New Alert Form */}
          {showNewAlert && (
            <div className="bg-white rounded-lg shadow-md p-6 mb-6">
              <h3 className="text-lg font-semibold mb-4">Create Alert</h3>
              
              <div className="mb-4">
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Keyword
                </label>
                <input
                  type="text"
                  value={newKeyword}
                  onChange={(e) => setNewKeyword(e.target.value)}
                  placeholder="e.g., Dolo 650, vegetables, plumber"
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-purple-500"
                />
              </div>

              <div className="mb-4">
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Radius (km): {newRadius}
                </label>
                <input
                  type="range"
                  min="0.5"
                  max="10"
                  step="0.5"
                  value={newRadius}
                  onChange={(e) => setNewRadius(parseFloat(e.target.value))}
                  className="w-full"
                />
              </div>

              <button
                onClick={handleCreateAlert}
                disabled={!newKeyword.trim()}
                className="bg-purple-600 text-white px-6 py-2 rounded-lg hover:bg-purple-700 disabled:bg-gray-300 disabled:cursor-not-allowed"
              >
                Create Alert
              </button>
            </div>
          )}

          {/* Alerts List */}
          <div className="space-y-4">
            {loading ? (
              <div className="bg-white rounded-lg shadow-md p-6 text-center">
                <p className="text-gray-500">Loading alerts...</p>
              </div>
            ) : alerts.length > 0 ? (
              alerts.map((alert) => (
                <div
                  key={alert.id}
                  className="bg-white rounded-lg shadow-md p-6"
                >
                  <div className="flex justify-between items-start mb-3">
                    <div>
                      <h3 className="text-lg font-semibold text-gray-800">
                        {alert.keyword}
                      </h3>
                      <p className="text-sm text-gray-600">
                        Radius: {alert.radius_km} km
                      </p>
                    </div>
                    <span
                      className={`text-xs px-3 py-1 rounded-full ${
                        alert.is_active
                          ? "bg-green-100 text-green-800"
                          : "bg-gray-100 text-gray-800"
                      }`}
                    >
                      {alert.is_active ? "Active" : "Paused"}
                    </span>
                  </div>

                  <div className="flex gap-2">
                    <button
                      onClick={() => handleToggleAlert(alert.id, alert.is_active)}
                      className="flex-1 bg-purple-100 text-purple-700 px-4 py-2 rounded-lg hover:bg-purple-200"
                    >
                      {alert.is_active ? "Pause" : "Activate"}
                    </button>
                    <button
                      onClick={() => handleDeleteAlert(alert.id)}
                      className="bg-red-100 text-red-700 px-4 py-2 rounded-lg hover:bg-red-200"
                    >
                      Delete
                    </button>
                  </div>
                </div>
              ))
            ) : (
              <div className="bg-white rounded-lg shadow-md p-6 text-center">
                <p className="text-gray-500">
                  No alerts yet. Create one to get started!
                </p>
              </div>
            )}
          </div>
        </div>
      </div>
    </main>
  );
}
