"use client";

import { useEffect, useRef } from "react";

interface Shop {
  id: string;
  name: string;
  category: string;
  lat: number;
  lng: number;
}

interface LocalityMapProps {
  center: { lat: number; lng: number };
  shops: Shop[];
}

export default function LocalityMap({ center, shops }: LocalityMapProps) {
  const mapRef = useRef<HTMLDivElement>(null);
  const googleMapRef = useRef<google.maps.Map | null>(null);

  useEffect(() => {
    if (!mapRef.current) return;

    // Initialize Google Map
    const map = new google.maps.Map(mapRef.current, {
      center: center,
      zoom: 14,
      styles: [
        {
          featureType: "poi",
          elementType: "labels",
          stylers: [{ visibility: "off" }],
        },
      ],
    });

    googleMapRef.current = map;

    // Add markers for shops
    const categoryColors: Record<string, string> = {
      medical: "#EF4444",
      grocery: "#10B981",
      food: "#F59E0B",
      service: "#3B82F6",
    };

    shops.forEach((shop) => {
      const marker = new google.maps.Marker({
        position: { lat: shop.lat, lng: shop.lng },
        map: map,
        title: shop.name,
        icon: {
          path: google.maps.SymbolPath.CIRCLE,
          scale: 8,
          fillColor: categoryColors[shop.category] || "#6B7280",
          fillOpacity: 1,
          strokeColor: "#FFFFFF",
          strokeWeight: 2,
        },
      });

      const infoWindow = new google.maps.InfoWindow({
        content: `
          <div style="padding: 8px;">
            <h3 style="font-weight: bold; margin-bottom: 4px;">${shop.name}</h3>
            <p style="color: #6B7280; font-size: 14px;">${shop.category}</p>
          </div>
        `,
      });

      marker.addListener("click", () => {
        infoWindow.open(map, marker);
      });
    });
  }, [center, shops]);

  return (
    <div
      ref={mapRef}
      className="w-full h-full rounded-lg"
      style={{ minHeight: "400px" }}
    />
  );
}
