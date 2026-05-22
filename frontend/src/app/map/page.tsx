"use client";

import { useState, useEffect } from "react";
import { shopsAPI } from "@/lib/api";

export default function MapPage() {
  const [pincode, setPincode] = useState("201001");
  const [shops, setShops] = useState([]);
  const [loading, setLoading] = useState(false);

  const fetchShops = async () => {
    setLoading(true);
    try {
      const response = await shopsAPI.getByPincode(pincode);
      setShops(response.data);
    } catch (error) {
      console.error("Error fetching shops:", error);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchShops();
  }, [pincode]);

  return (
    <main className="min-h-screen bg-gradient-to-br from-purple-50 to-white">
      <div className="container mx-auto px-4 py-8">
        <header className="text-center mb-8">
          <h1 className="text-4xl font-bold text-purple-700 mb-2">
            Locality Map
          </h1>
          <p className="text-gray-600">Explore shops in your neighborhood</p>
        </header>

        <div className="max-w-6xl mx-auto">
          {/* Pincode Input */}
          <div className="bg-white rounded-lg shadow-md p-4 mb-6">
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Pincode
            </label>
            <div className="flex gap-2">
              <input
                type="text"
                value={pincode}
                onChange={(e) => setPincode(e.target.value)}
                className="flex-1 px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-purple-500"
                placeholder="Enter pincode"
              />
              <button
                onClick={fetchShops}
                className="bg-purple-600 text-white px-6 py-2 rounded-lg hover:bg-purple-700"
              >
                Search
              </button>
            </div>
          </div>

          {/* Map Placeholder */}
          <div className="bg-white rounded-lg shadow-lg p-6 mb-6">
            <div className="bg-gray-200 rounded-lg h-96 flex items-center justify-center">
              <p className="text-gray-500">
                Google Maps integration coming soon...
              </p>
            </div>
          </div>

          {/* Shops List */}
          <div className="bg-white rounded-lg shadow-lg p-6">
            <h2 className="text-2xl font-bold text-gray-800 mb-4">
              Shops in {pincode}
            </h2>
            {loading ? (
              <p className="text-gray-500">Loading shops...</p>
            ) : shops.length > 0 ? (
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                {shops.map((shop: any) => (
                  <div
                    key={shop.id}
                    className="border border-gray-200 rounded-lg p-4 hover:shadow-md transition-shadow"
                  >
                    <h3 className="font-semibold text-gray-800 mb-2">
                      {shop.name}
                    </h3>
                    <p className="text-sm text-gray-600 mb-1">
                      Category: {shop.category}
                    </p>
                    {shop.address && (
                      <p className="text-sm text-gray-600 mb-1">
                        {shop.address}
                      </p>
                    )}
                    {shop.phone && (
                      <p className="text-sm text-gray-600">{shop.phone}</p>
                    )}
                  </div>
                ))}
              </div>
            ) : (
              <p className="text-gray-500">No shops found in this pincode.</p>
            )}
          </div>
        </div>
      </div>
    </main>
  );
}
