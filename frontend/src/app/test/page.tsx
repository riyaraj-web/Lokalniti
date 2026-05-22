"use client";

import { useState } from "react";

export default function TestPage() {
  const [text, setText] = useState("");

  return (
    <div className="min-h-screen bg-gray-100 flex items-center justify-center p-4">
      <div className="bg-white rounded-lg shadow-lg p-8 max-w-md w-full">
        <h1 className="text-2xl font-bold mb-4">Input Test Page</h1>
        <p className="text-gray-600 mb-4">Test if you can type in this input:</p>
        
        <input
          type="text"
          value={text}
          onChange={(e) => setText(e.target.value)}
          placeholder="Type something here..."
          className="w-full px-4 py-3 border-2 border-gray-300 rounded-lg focus:border-purple-500 focus:outline-none mb-4"
        />
        
        <p className="text-sm text-gray-500">You typed: <strong>{text || "(nothing yet)"}</strong></p>
        
        <div className="mt-6 space-y-2">
          <a href="/" className="block text-center bg-purple-600 text-white px-4 py-2 rounded-lg hover:bg-purple-700">
            Go to Chat Page
          </a>
          <a href="/dashboard" className="block text-center bg-blue-600 text-white px-4 py-2 rounded-lg hover:bg-blue-700">
            Go to Dashboard
          </a>
        </div>
      </div>
    </div>
  );
}
