"use client";

interface Shop {
  id: string;
  name: string;
  category: string;
  address?: string;
  phone?: string;
  is_open: boolean;
  verified: boolean;
  distance_km?: number;
}

interface ShopCardProps {
  shop: Shop;
}

export default function ShopCard({ shop }: ShopCardProps) {
  const categoryColors: Record<string, string> = {
    medical: "bg-red-100 text-red-800",
    grocery: "bg-green-100 text-green-800",
    food: "bg-orange-100 text-orange-800",
    service: "bg-blue-100 text-blue-800",
  };

  const categoryColor = categoryColors[shop.category] || "bg-gray-100 text-gray-800";

  return (
    <div className="bg-white rounded-lg shadow-md p-4 hover:shadow-lg transition-shadow">
      <div className="flex justify-between items-start mb-2">
        <h3 className="text-lg font-semibold text-gray-800">{shop.name}</h3>
        {shop.verified && (
          <span className="text-xs bg-blue-500 text-white px-2 py-1 rounded-full">
            ✓ Verified
          </span>
        )}
      </div>

      <div className="flex items-center gap-2 mb-2">
        <span className={`text-xs px-2 py-1 rounded-full ${categoryColor}`}>
          {shop.category}
        </span>
        {shop.distance_km !== undefined && (
          <span className="text-xs text-gray-600">
            📍 {shop.distance_km} km away
          </span>
        )}
      </div>

      {shop.address && (
        <p className="text-sm text-gray-600 mb-2">📍 {shop.address}</p>
      )}

      {shop.phone && (
        <p className="text-sm text-gray-600 mb-2">📞 {shop.phone}</p>
      )}

      <div className="flex items-center justify-between mt-3">
        <span
          className={`text-xs font-medium ${
            shop.is_open ? "text-green-600" : "text-red-600"
          }`}
        >
          {shop.is_open ? "🟢 Open" : "🔴 Closed"}
        </span>
        {shop.phone && (
          <a
            href={`tel:${shop.phone}`}
            className="text-xs bg-purple-600 text-white px-3 py-1 rounded-full hover:bg-purple-700"
          >
            Call
          </a>
        )}
      </div>
    </div>
  );
}
