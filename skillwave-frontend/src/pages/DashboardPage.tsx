import React, { useState } from "react";
import { motion } from "framer-motion";
import Header from "@/components/common/Header";
import Footer from "@/components/common/Footer";
import Button from "@/components/common/Button";
import { useAuth } from "@/context/AuthContext";
import JobSearchModule from "@/components/dashboard/JobSearchModule";
import SkillAnalyticsDashboard from "@/components/dashboard/SkillAnalyticsDashboard";
import CareerRoadmap from "@/components/dashboard/CareerRoadmap";
import LearningProfilePanel from "@/components/dashboard/LearningProfilePanel";
import SyllabusBridgePanel from "@/components/dashboard/SyllabusBridgePanel";
import ForecastingPanel from "@/components/dashboard/ForecastingPanel";

export default function DashboardPage() {
  const { user, logout } = useAuth();
  const [activeTab, setActiveTab] = useState("jobs");

  const tabs = [
    { id: "jobs", label: "🔍 Job Search", icon: "🔍" },
    { id: "analytics", label: "📊 Analytics", icon: "📊" },
    { id: "forecasting", label: "📈 Forecasting", icon: "📈" },
    { id: "roadmap", label: "🗺️ Roadmap", icon: "🗺️" },
    { id: "syllabus", label: "🎓 Syllabus Bridge", icon: "🎓" },
  ];

  return (
    <div className="min-h-screen flex flex-col bg-gray-50 dark:bg-gray-900 transition-colors duration-300">
      <Header />
      <main className="flex-1">
        {/* Dashboard Header */}
        <div className="bg-white dark:bg-gray-800 border-b border-gray-200 dark:border-gray-700 transition-colors duration-300">
          <div className="section">
            <div className="container">
              <motion.div
                initial={{ opacity: 0, y: -10 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ type: "spring", stiffness: 100, damping: 15 }}
              >
                <h1 className="text-3xl font-bold text-dark-900 dark:text-white mb-2">
                  Welcome,{" "}
                  {user?.name
                    ? user.name.charAt(0).toUpperCase() + user.name.slice(1)
                    : ""}
                  ! 👋
                </h1>
                <p className="text-gray-600 dark:text-gray-300">
                  Explore jobs, analyze skills, and plan your career growth with
                  SkillWave
                </p>
              </motion.div>
            </div>
          </div>
        </div>

        <LearningProfilePanel />

        {/* Tab Navigation */}
        <div className="section">
          <div className="container">
            <motion.div
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              transition={{ delay: 0.1 }}
              className="flex gap-2 mb-8 flex-wrap"
            >
              {tabs.map((tab) => (
                <button
                  key={tab.id}
                  onClick={() => setActiveTab(tab.id)}
                  className={`px-4 py-2.5 rounded-lg font-medium transition ${
                    activeTab === tab.id
                      ? "bg-primary-500 text-white shadow-lg"
                      : "bg-white dark:bg-gray-800 text-gray-700 dark:text-gray-300 border border-gray-200 dark:border-gray-700 hover:border-primary-300 dark:hover:border-primary-500"
                  }`}
                >
                  {tab.label}
                </button>
              ))}
              <div className="ml-auto">
                <Button variant="secondary" size="sm" onClick={logout}>
                  Logout
                </Button>
              </div>
            </motion.div>

            {/* Tab Content */}
            <motion.div
              key={activeTab}
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -10 }}
              transition={{ duration: 0.3 }}
              className="bg-white dark:bg-gray-800 rounded-lg border border-gray-200 dark:border-gray-700 p-8 shadow-sm transition-colors duration-300"
            >
              {activeTab === "jobs" && <JobSearchModule />}
              {activeTab === "analytics" && (
                <div className="space-y-6">
                  <SkillAnalyticsDashboard
                    userSkills={user?.skills ?? []}
                    certificates={user?.certificates ?? []}
                    courses={user?.courses ?? []}
                  />
                  <ForecastingPanel compact />
                </div>
              )}
              {activeTab === "forecasting" && <ForecastingPanel />}
              {activeTab === "roadmap" && <CareerRoadmap />}
              {activeTab === "syllabus" && <SyllabusBridgePanel />}
            </motion.div>
          </div>
        </div>
      </main>
      <Footer />
    </div>
  );
}
