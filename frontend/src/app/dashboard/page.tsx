"use client";

import { useState, useEffect } from "react";
import Link from "next/link";
import { motion } from "framer-motion";

interface Stats {
  totalShops: number;
  activeAlerts: number;
  communityPosts: number;
  nearbyShops: number;
}

export default function Dashboard() {
  const [stats, setStats] = useState<Stats>({
    totalShops: 0,
    activeAlerts: 0,
    communityPosts: 0,
    nearbyShops: 0,
  });

  useEffect(() => {
    // Animate numbers counting up
    const timer = setTimeout(() => {
      setStats({
        totalShops: 20,
        activeAlerts: 3,
        communityPosts: 15,
        nearbyShops: 8,
      });
    }, 100);

    return () => clearTimeout(timer);
  }, []);

  const containerVariants = {
    hidden: { opacity: 0 },
    visible: {
      opacity: 1,
      transition: {
        staggerChildren: 0.1,
      },
    },
  };

  const itemVariants = {
    hidden: { y: 20, opacity: 0 },
    visible: {
      y: 0,
      opacity: 1,
      transition: {
        type: "spring",
        stiffness: 100,
      },
    },
  };

  const features = [
    {
      title: "AI Chat Assistant",
      description: "Ask about nearby shops in Hindi or English",
      icon: "💬",
      link: "/",
      color: "from-purple-500 to-pink-500",
    },
    {
      title: "Locality Map",
      description: "View shops on an interactive map",
      icon: "🗺️",
      link: "/map",
      color: "from-blue-500 to-cyan-500",
    },
    {
      title: "Community Feed",
      description: "Share and discover local updates",
      icon: "📱",
      link: "/feed",
      color: "from-green-500 to-emerald-500",
    },
    {
      title: "Smart Alerts",
      description: "Get notified about products you need",
      icon: "🔔",
      link: "/alerts",
      color: "from-orange-500 to-red-500",
    },
  ];

  const quickActions = [
    { label: "Find Medical Stores", query: "medical stores near me", icon: "💊" },
    { label: "Grocery Shops", query: "grocery shops nearby", icon: "🛒" },
    { label: "Restaurants", query: "restaurants near me", icon: "🍽️" },
    { label: "Services", query: "services nearby", icon: "🔧" },
  ];

  return (
    <div className="min-h-screen bg-gradient-to-br from-purple-50 via-pink-50 to-blue-50">
      {/* Header */}
      <motion.header
        initial={{ y: -100 }}
        animate={{ y: 0 }}
        transition={{ type: "spring", stiffness: 100 }}
        className="bg-white/80 backdrop-blur-md shadow-sm sticky top-0 z-50"
      >
        <div className="container mx-auto px-4 py-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-3">
              <div className="w-10 h-10 bg-gradient-to-br from-purple-600 to-pink-600 rounded-xl flex items-center justify-center text-white text-xl font-bold">
                L
              </div>
              <div>
                <h1 className="text-2xl font-bold bg-gradient-to-r from-purple-600 to-pink-600 bg-clip-text text-transparent">
                  LokālNiti
                </h1>
                <p className="text-xs text-gray-500">Hyperlocal AI Assistant</p>
              </div>
            </div>
            <nav className="hidden md:flex space-x-6">
              <Link href="/" className="text-gray-600 hover:text-purple-600 transition-colors">
                Chat
              </Link>
              <Link href="/map" className="text-gray-600 hover:text-purple-600 transition-colors">
                Map
              </Link>
              <Link href="/feed" className="text-gray-600 hover:text-purple-600 transition-colors">
                Feed
              </Link>
              <Link href="/alerts" className="text-gray-600 hover:text-purple-600 transition-colors">
                Alerts
              </Link>
            </nav>
          </div>
        </div>
      </motion.header>

      <div className="container mx-auto px-4 py-8">
        {/* Welcome Section */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.5 }}
          className="mb-8"
        >
          <h2 className="text-4xl font-bold text-gray-800 mb-2">
            Welcome back! 👋
          </h2>
          <p className="text-gray-600">
            Discover what's happening in your neighborhood
          </p>
        </motion.div>

        {/* Stats Cards */}
        <motion.div
          variants={containerVariants}
          initial="hidden"
          animate="visible"
          className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8"
        >
          <motion.div
            variants={itemVariants}
            className="bg-white rounded-2xl p-6 shadow-lg hover:shadow-xl transition-shadow"
          >
            <div className="flex items-center justify-between mb-4">
              <div className="w-12 h-12 bg-purple-100 rounded-xl flex items-center justify-center text-2xl">
                🏪
              </div>
              <span className="text-3xl font-bold text-purple-600">
                {stats.totalShops}
              </span>
            </div>
            <h3 className="text-gray-600 font-medium">Total Shops</h3>
            <p className="text-sm text-gray-400 mt-1">In your area</p>
          </motion.div>

          <motion.div
            variants={itemVariants}
            className="bg-white rounded-2xl p-6 shadow-lg hover:shadow-xl transition-shadow"
          >
            <div className="flex items-center justify-between mb-4">
              <div className="w-12 h-12 bg-blue-100 rounded-xl flex items-center justify-center text-2xl">
                📍
              </div>
              <span className="text-3xl font-bold text-blue-600">
                {stats.nearbyShops}
              </span>
            </div>
            <h3 className="text-gray-600 font-medium">Nearby Shops</h3>
            <p className="text-sm text-gray-400 mt-1">Within 2km</p>
          </motion.div>

          <motion.div
            variants={itemVariants}
            className="bg-white rounded-2xl p-6 shadow-lg hover:shadow-xl transition-shadow"
          >
            <div className="flex items-center justify-between mb-4">
              <div className="w-12 h-12 bg-green-100 rounded-xl flex items-center justify-center text-2xl">
                📝
              </div>
              <span className="text-3xl font-bold text-green-600">
                {stats.communityPosts}
              </span>
            </div>
            <h3 className="text-gray-600 font-medium">Community Posts</h3>
            <p className="text-sm text-gray-400 mt-1">This week</p>
          </motion.div>

          <motion.div
            variants={itemVariants}
            className="bg-white rounded-2xl p-6 shadow-lg hover:shadow-xl transition-shadow"
          >
            <div className="flex items-center justify-between mb-4">
              <div className="w-12 h-12 bg-orange-100 rounded-xl flex items-center justify-center text-2xl">
                🔔
              </div>
              <span className="text-3xl font-bold text-orange-600">
                {stats.activeAlerts}
              </span>
            </div>
            <h3 className="text-gray-600 font-medium">Active Alerts</h3>
            <p className="text-sm text-gray-400 mt-1">Monitoring</p>
          </motion.div>
        </motion.div>

        {/* Features Grid */}
        <motion.div
          variants={containerVariants}
          initial="hidden"
          animate="visible"
          className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8"
        >
          {features.map((feature, index) => (
            <motion.div
              key={index}
              variants={itemVariants}
              whileHover={{ scale: 1.05, y: -5 }}
              whileTap={{ scale: 0.95 }}
            >
              <Link href={feature.link}>
                <div className={`bg-gradient-to-br ${feature.color} rounded-2xl p-6 text-white shadow-lg hover:shadow-2xl transition-all cursor-pointer h-full`}>
                  <div className="text-4xl mb-4">{feature.icon}</div>
                  <h3 className="text-xl font-bold mb-2">{feature.title}</h3>
                  <p className="text-white/80 text-sm">{feature.description}</p>
                </div>
              </Link>
            </motion.div>
          ))}
        </motion.div>

        {/* Quick Actions */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.5 }}
          className="bg-white rounded-2xl p-6 shadow-lg"
        >
          <h3 className="text-2xl font-bold text-gray-800 mb-4">Quick Actions</h3>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
            {quickActions.map((action, index) => (
              <motion.button
                key={index}
                whileHover={{ scale: 1.05 }}
                whileTap={{ scale: 0.95 }}
                className="bg-gradient-to-br from-purple-50 to-pink-50 rounded-xl p-4 text-center hover:shadow-md transition-all"
              >
                <div className="text-3xl mb-2">{action.icon}</div>
                <p className="text-sm font-medium text-gray-700">{action.label}</p>
              </motion.button>
            ))}
          </div>
        </motion.div>

        {/* Recent Activity */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.6 }}
          className="mt-8 bg-white rounded-2xl p-6 shadow-lg"
        >
          <h3 className="text-2xl font-bold text-gray-800 mb-4">Recent Activity</h3>
          <div className="space-y-4">
            {[
              { icon: "💊", text: "New medical store added in Raj Nagar", time: "2 hours ago" },
              { icon: "🛒", text: "Reliance Fresh now open till 10 PM", time: "5 hours ago" },
              { icon: "🍕", text: "Domino's Pizza offering 50% off", time: "1 day ago" },
            ].map((activity, index) => (
              <motion.div
                key={index}
                initial={{ opacity: 0, x: -20 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{ delay: 0.7 + index * 0.1 }}
                className="flex items-center space-x-4 p-4 rounded-xl hover:bg-gray-50 transition-colors"
              >
                <div className="w-12 h-12 bg-gradient-to-br from-purple-100 to-pink-100 rounded-xl flex items-center justify-center text-2xl">
                  {activity.icon}
                </div>
                <div className="flex-1">
                  <p className="text-gray-800 font-medium">{activity.text}</p>
                  <p className="text-sm text-gray-400">{activity.time}</p>
                </div>
              </motion.div>
            ))}
          </div>
        </motion.div>
      </div>
    </div>
  );
}
