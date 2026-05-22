"use client";

import { useState } from "react";
import Link from "next/link";
import ChatInterface from "@/components/ChatInterface";

export default function Home() {
  const [pincode, setPincode] = useState("201001");
  const [location] = useState({ lat: 28.66, lng: 77.43 });

  return (
    <main className="min-h-screen bg-gradient-to-br from-purple-50 via-pink-50 to-blue-50">
      {/* Navigation Bar */}
      <nav className="bg-white/80 backdrop-blur-md shadow-sm sticky top-0 z-50">
        <div className="container mx-auto px-4 py-4">
          <div className="flex items-center justify-between">
            <Link href="/dashboard" className="flex items-center space-x-3">
              <div className="w-10 h-10 bg-gradient-to-br from-purple-600 to-pink-600 rounded-xl flex items-center justify-center text-white text-xl font-bold">
                L
              </div>
              <div>
                <h1 className="text-2xl font-bold bg-gradient-to-r from-purple-600 to-pink-600 bg-clip-text text-transparent">
                  LokālNiti
                </h1>
                <p className="text-xs text-gray-500">AI Chat Assistant</p>
              </div>
            </Link>
            <div className="hidden md:flex space-x-6">
              <Link href="/dashboard" className="text-gray-600 hover:text-purple-600 transition-colors font-medium">
                Dashboard
              </Link>
              <Link href="/map" className="text-gray-600 hover:text-purple-600 transition-colors font-medium">
                Map
              </Link>
              <Link href="/feed" className="text-gray-600 hover:text-purple-600 transition-colors font-medium">
                Feed
              </Link>
              <Link href="/alerts" className="text-gray-600 hover:text-purple-600 transition-colors font-medium">
                Alerts
              </Link>
            </div>
          </div>
        </div>
      </nav>

      <div className="container mx-auto px-4 py-8">
        {/* Header Section */}
        <div className="text-center mb-8 animate-fade-in">
          <div className="inline-block mb-4">
            <div className="flex items-center space-x-2 bg-white px-4 py-2 rounded-full shadow-md">
              <span className="w-2 h-2 bg-green-500 rounded-full animate-pulse"></span>
              <span className="text-sm text-gray-600 font-medium">AI Assistant Active</span>
            </div>
          </div>
          <h2 className="text-3xl md:text-4xl font-bold text-gray-800 mb-3">
            Ask me anything about your neighborhood 🏘️
          </h2>
          <p className="text-gray-600 max-w-2xl mx-auto">
            Find nearby shops, check product availability, or discover local services.
            <br />
            <span className="text-purple-600 font-medium">हिंदी और English दोनों में पूछें!</span>
          </p>
        </div>

        {/* Location Input Card */}
        <div className="max-w-2xl mx-auto mb-6">
          <div className="bg-white rounded-2xl shadow-lg p-6 border border-purple-100">
            <div className="flex items-center space-x-3 mb-3">
              <div className="w-10 h-10 bg-gradient-to-br from-purple-100 to-pink-100 rounded-xl flex items-center justify-center text-xl">
                📍
              </div>
              <div>
                <label className="block text-sm font-semibold text-gray-700">
                  Your Location
                </label>
                <p className="text-xs text-gray-500">Enter your pincode to get started</p>
              </div>
            </div>
            <input
              type="text"
              value={pincode}
              onChange={(e) => setPincode(e.target.value)}
              className="w-full px-4 py-3 border-2 border-gray-200 rounded-xl focus:ring-2 focus:ring-purple-500 focus:border-transparent transition-all text-lg font-medium"
              placeholder="e.g., 201001"
            />
            <div className="mt-3 flex items-center space-x-2 text-sm text-gray-500">
              <svg className="w-4 h-4" fill="currentColor" viewBox="0 0 20 20">
                <path fillRule="evenodd" d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7-4a1 1 0 11-2 0 1 1 0 012 0zM9 9a1 1 0 000 2v3a1 1 0 001 1h1a1 1 0 100-2v-3a1 1 0 00-1-1H9z" clipRule="evenodd" />
              </svg>
              <span>Sample data available for pincode 201001 (Ghaziabad)</span>
            </div>
          </div>
        </div>

        {/* Quick Suggestions */}
        <div className="max-w-4xl mx-auto mb-6">
          <p className="text-sm text-gray-600 mb-3 text-center font-medium">Try asking:</p>
          <div className="flex flex-wrap justify-center gap-2">
            {[
              "Find medical stores near me 💊",
              "Where can I buy groceries? 🛒",
              "Show me nearby restaurants 🍽️",
              "मेडिकल स्टोर कहाँ है? 🏥",
            ].map((suggestion, index) => (
              <button
                key={index}
                className="bg-white hover:bg-purple-50 text-gray-700 px-4 py-2 rounded-full text-sm font-medium shadow-sm hover:shadow-md transition-all border border-purple-100"
              >
                {suggestion}
              </button>
            ))}
          </div>
        </div>

        {/* Chat Interface */}
        <ChatInterface pincode={pincode} location={location} />
      </div>
    </main>
  );
}
