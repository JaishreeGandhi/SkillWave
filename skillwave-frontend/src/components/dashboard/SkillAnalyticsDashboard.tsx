import React, { useState } from "react";
import {
  AreaChart,
  Area,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  RadarChart,
  PolarGrid,
  PolarAngleAxis,
  PolarRadiusAxis,
  Radar,
  Legend,
  BarChart,
  Bar,
} from "recharts";
import {
  Activity,
  Code,
  Target,
  BookOpen,
  Layers,
  Zap,
  HeartPulse,
  Building2,
} from "lucide-react";
import { motion } from "framer-motion";

const MONTHLY_BASE_GROWTH = [
  { month: "Jan", technical: 30, soft: 45, domain: 20 },
  { month: "Feb", technical: 45, soft: 50, domain: 25 },
  { month: "Mar", technical: 55, soft: 55, domain: 35 },
  { month: "Apr", technical: 65, soft: 60, domain: 40 },
  { month: "May", technical: 75, soft: 65, domain: 55 },
  { month: "Jun", technical: 85, soft: 70, domain: 70 },
];

const SKILL_RADAR_DATA = [
  { subject: "React", A: 90, fullMark: 100 },
  { subject: "Python", A: 75, fullMark: 100 },
  { subject: "System Design", A: 60, fullMark: 100 },
  { subject: "AWS", A: 45, fullMark: 100 },
  { subject: "Communication", A: 85, fullMark: 100 },
  { subject: "Data Analysis", A: 65, fullMark: 100 },
];

const MARKET_DEMAND_DATA = [
  { skill: "AI/ML Engineers", demand: 95 },
  { skill: "Cloud Architects", demand: 88 },
  { skill: "Cybersecurity", demand: 82 },
  { skill: "Data Scientists", demand: 75 },
  { skill: "Full Stack Devs", demand: 70 },
];

interface AnalyticCardProps {
  title: string;
  value: string;
  trend: string;
  icon: React.ReactNode;
  isPositive: boolean;
}

interface SkillAnalyticsDashboardProps {
  userSkills?: string[];
  certificates?: string[];
  courses?: string[];
}

const AnalyticCard = ({
  title,
  value,
  trend,
  icon,
  isPositive,
}: AnalyticCardProps) => (
  <motion.div
    initial={{ opacity: 0, y: 20 }}
    animate={{ opacity: 1, y: 0 }}
    className="bg-gradient-to-br from-white via-white to-primary-50/50 dark:from-gray-800 dark:via-gray-800 dark:to-gray-900 p-6 rounded-2xl border border-gray-100 dark:border-gray-700 shadow-sm hover:shadow-xl hover:shadow-primary-500/10 transition-shadow"
  >
    <div className="flex items-center justify-between mb-4">
      <div className="p-3 bg-gradient-to-br from-primary-500 to-accent-500 text-white rounded-xl shadow-md shadow-primary-500/25">
        {icon}
      </div>
      <div
        className={`px-2.5 py-1 rounded-full text-xs font-medium ${isPositive ? "bg-emerald-100 text-emerald-700 dark:bg-emerald-900/40 dark:text-emerald-300" : "bg-rose-100 text-rose-700 dark:bg-rose-900/40 dark:text-rose-300"}`}
      >
        {trend}
      </div>
    </div>
    <h3 className="text-gray-500 dark:text-gray-400 text-sm font-medium mb-1">
      {title}
    </h3>
    <p className="text-2xl font-bold text-dark-900 dark:text-white">{value}</p>
  </motion.div>
);

export default function SkillAnalyticsDashboard({
  userSkills = [],
  certificates = [],
  courses = [],
}: SkillAnalyticsDashboardProps) {
  const [activeTab, setActiveTab] = useState<"overview" | "market">("overview");

  const liveSkillCount = userSkills.length;
  const liveCertificateCount = certificates.length;
  const liveCourseCount = courses.length;

  const liveSummary = {
    overallProficiency: Math.min(100, 55 + liveSkillCount * 5 + liveCertificateCount * 4 + liveCourseCount * 3),
    learningHours: Math.max(0, liveSkillCount * 2 + liveCertificateCount * 3 + liveCourseCount * 4),
    skillsAcquired: liveSkillCount,
    marketAlignment: Math.min(100, 70 + liveSkillCount * 2 + liveCourseCount * 2 - liveCertificateCount),
  };

  const currentMonthIndex = new Date().getMonth();
  const currentMonthGrowth = MONTHLY_BASE_GROWTH.slice(0, currentMonthIndex + 1).map((entry, index, list) => {
    const isLatestPoint = index === list.length - 1;

    return {
      ...entry,
      technical: isLatestPoint ? entry.technical + liveSkillCount * 2 : entry.technical,
      soft: isLatestPoint ? entry.soft + liveCertificateCount * 2 : entry.soft,
      domain: isLatestPoint ? entry.domain + liveCourseCount * 2 : entry.domain,
    };
  });

  const currentRadarData = SKILL_RADAR_DATA.map((item, index) => ({
    ...item,
    A:
      index === 0
        ? Math.min(100, item.A + liveSkillCount * 2)
        : index === 1
          ? Math.min(100, item.A + liveCourseCount)
          : index === 4
            ? Math.min(100, item.A + liveCertificateCount * 2)
            : item.A,
  }));

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-2xl font-bold text-dark-900 dark:text-white">
            Skill Analytics
          </h2>
          <p className="text-gray-500 dark:text-gray-400 mt-1">
            Track your progress and market alignment
          </p>
        </div>
        <div className="flex p-1 bg-gradient-to-r from-slate-100 to-indigo-100 dark:from-gray-800 dark:to-slate-900 rounded-xl border border-gray-200 dark:border-gray-700 shadow-sm">
          <button
            onClick={() => setActiveTab("overview")}
            className={`px-4 py-2 rounded-md text-sm font-medium transition-colors ${
              activeTab === "overview"
                ? "bg-white dark:bg-gray-800/90 text-dark-900 dark:text-white shadow-md shadow-primary-500/10"
                : "text-gray-500 dark:text-gray-400 hover:text-primary-600 dark:hover:text-primary-300"
            }`}
          >
            My Overview
          </button>
          <button
            onClick={() => setActiveTab("market")}
            className={`px-4 py-2 rounded-md text-sm font-medium transition-colors ${
              activeTab === "market"
                ? "bg-white dark:bg-gray-800/90 text-dark-900 dark:text-white shadow-md shadow-primary-500/10"
                : "text-gray-500 dark:text-gray-400 hover:text-primary-600 dark:hover:text-primary-300"
            }`}
          >
            Market Insights
          </button>
        </div>
      </div>

      {activeTab === "overview" ? (
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ duration: 0.3 }}
          className="space-y-6"
        >
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div className="rounded-2xl border border-primary-100 dark:border-gray-700 bg-gradient-to-br from-primary-50 via-white to-accent-50/60 dark:from-gray-800 dark:via-gray-800 dark:to-gray-900 p-5 shadow-sm">
              <p className="text-sm font-semibold text-primary-600 dark:text-primary-300 mb-1">Skills in profile</p>
              <p className="text-3xl font-bold text-dark-900 dark:text-white">{liveSkillCount}</p>
              <p className="text-xs text-gray-600 dark:text-gray-400 mt-2">Used to personalize matching and roadmap suggestions.</p>
            </div>
            <div className="rounded-2xl border border-amber-100 dark:border-gray-700 bg-gradient-to-br from-amber-50 via-white to-orange-50/60 dark:from-gray-800 dark:via-gray-800 dark:to-gray-900 p-5 shadow-sm">
              <p className="text-sm font-semibold text-amber-600 dark:text-amber-300 mb-1">Certificates recorded</p>
              <p className="text-3xl font-bold text-dark-900 dark:text-white">{liveCertificateCount}</p>
              <p className="text-xs text-gray-600 dark:text-gray-400 mt-2">Supports proof-of-learning in your overview.</p>
            </div>
            <div className="rounded-2xl border border-emerald-100 dark:border-gray-700 bg-gradient-to-br from-emerald-50 via-white to-teal-50/60 dark:from-gray-800 dark:via-gray-800 dark:to-gray-900 p-5 shadow-sm">
              <p className="text-sm font-semibold text-emerald-600 dark:text-emerald-300 mb-1">Courses completed</p>
              <p className="text-3xl font-bold text-dark-900 dark:text-white">{liveCourseCount}</p>
              <p className="text-xs text-gray-600 dark:text-gray-400 mt-2">Great for your personal learning history.</p>
            </div>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
            <AnalyticCard
              title="Overall Proficiency"
              value={`${liveSummary.overallProficiency}%`}
              trend={`${liveSkillCount > 0 ? '+' : ''}${liveSkillCount * 2}% this month`}
              icon={<Activity className="w-6 h-6" />}
              isPositive={true}
            />
            <AnalyticCard
              title="Learning Hours"
              value={`${liveSummary.learningHours}h`}
              trend={`${liveCourseCount > 0 ? '+' : ''}${liveCourseCount * 4}h vs last month`}
              icon={<BookOpen className="w-6 h-6" />}
              isPositive={true}
            />
            <AnalyticCard
              title="Skills Acquired"
              value={`${liveSummary.skillsAcquired}`}
              trend={`${liveSkillCount} live entries`}
              icon={<Layers className="w-6 h-6" />}
              isPositive={true}
            />
            <AnalyticCard
              title="Market Alignment"
              value={`${liveSummary.marketAlignment}%`}
              trend="Updated from your learning profile"
              icon={<Target className="w-6 h-6" />}
              isPositive={true}
            />
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
            <div className="lg:col-span-3 rounded-2xl border border-gray-100 dark:border-gray-700 bg-white/90 dark:bg-gray-800/80 p-5 shadow-sm">
              <h3 className="text-lg font-semibold text-dark-900 dark:text-white mb-3">Current Learning Profile Snapshot</h3>
              <div className="grid grid-cols-1 md:grid-cols-3 gap-4 text-sm">
                <div className="rounded-xl bg-primary-50/70 dark:bg-primary-900/20 p-4">
                  <p className="font-semibold text-primary-700 dark:text-primary-300 mb-2">Skills</p>
                  <p className="text-gray-600 dark:text-gray-300">{userSkills.length ? userSkills.join(', ') : 'No skills added yet'}</p>
                </div>
                <div className="rounded-xl bg-amber-50/70 dark:bg-amber-900/20 p-4">
                  <p className="font-semibold text-amber-700 dark:text-amber-300 mb-2">Certificates</p>
                  <p className="text-gray-600 dark:text-gray-300">{certificates.length ? certificates.join(', ') : 'No certificates added yet'}</p>
                </div>
                <div className="rounded-xl bg-emerald-50/70 dark:bg-emerald-900/20 p-4">
                  <p className="font-semibold text-emerald-700 dark:text-emerald-300 mb-2">Courses</p>
                  <p className="text-gray-600 dark:text-gray-300">{courses.length ? courses.join(', ') : 'No courses added yet'}</p>
                </div>
              </div>
            </div>
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
            <div className="lg:col-span-2 bg-gradient-to-br from-white via-white to-primary-50/40 dark:from-gray-800 dark:via-gray-800 dark:to-gray-900 p-6 rounded-2xl border border-gray-100 dark:border-gray-700 shadow-sm">
              <h3 className="text-lg font-semibold text-dark-900 dark:text-white mb-6">
                Skill Growth Trajectory
              </h3>
              <div className="h-80">
                <ResponsiveContainer width="100%" height="100%">
                  <AreaChart
                    data={currentMonthGrowth}
                    margin={{ top: 10, right: 30, left: 0, bottom: 0 }}
                  >
                    <defs>
                      <linearGradient
                        id="colorTech"
                        x1="0"
                        y1="0"
                        x2="0"
                        y2="1"
                      >
                        <stop
                          offset="5%"
                          stopColor="#4F46E5"
                          stopOpacity={0.8}
                        />
                        <stop
                          offset="95%"
                          stopColor="#4F46E5"
                          stopOpacity={0}
                        />
                      </linearGradient>
                      <linearGradient
                        id="colorSoft"
                        x1="0"
                        y1="0"
                        x2="0"
                        y2="1"
                      >
                        <stop
                          offset="5%"
                          stopColor="#10B981"
                          stopOpacity={0.8}
                        />
                        <stop
                          offset="95%"
                          stopColor="#10B981"
                          stopOpacity={0}
                        />
                      </linearGradient>
                    </defs>
                    <XAxis dataKey="month" stroke="#9CA3AF" />
                    <YAxis stroke="#9CA3AF" />
                    <CartesianGrid
                      strokeDasharray="3 3"
                      vertical={false}
                      stroke="#E5E7EB"
                    />
                    <Tooltip
                      contentStyle={{
                        backgroundColor: "var(--chart-bg, #fff)",
                        borderRadius: "10px",
                        border: "1px solid rgba(99,102,241,0.18)",
                        boxShadow: "0 12px 24px -16px rgb(0 0 0 / 0.3)",
                      }}
                      itemStyle={{ color: "var(--chart-text, #374151)" }}
                    />
                    <Area
                      type="monotone"
                      dataKey="technical"
                      stroke="#4F46E5"
                      fillOpacity={1}
                      fill="url(#colorTech)"
                      name="Technical Skills"
                    />
                    <Area
                      type="monotone"
                      dataKey="soft"
                      stroke="#10B981"
                      fillOpacity={1}
                      fill="url(#colorSoft)"
                      name="Soft Skills"
                    />
                  </AreaChart>
                </ResponsiveContainer>
              </div>
            </div>

            <div className="bg-gradient-to-br from-white via-white to-accent-50/35 dark:from-gray-800 dark:via-gray-800 dark:to-gray-900 p-6 rounded-2xl border border-gray-100 dark:border-gray-700 shadow-sm">
              <h3 className="text-lg font-semibold text-dark-900 dark:text-white mb-6">
                Current Proficiency Profile
              </h3>
              <div className="h-72">
                <ResponsiveContainer width="100%" height="100%">
                  <RadarChart
                    cx="50%"
                    cy="50%"
                    outerRadius="80%"
                    data={currentRadarData}
                  >
                    <PolarGrid stroke="#E5E7EB" />
                    <PolarAngleAxis
                      dataKey="subject"
                      tick={{ fill: "#6B7280", fontSize: 12 }}
                    />
                    <PolarRadiusAxis
                      angle={30}
                      domain={[0, 100]}
                      tick={false}
                    />
                    <defs>
                      <linearGradient id="radarGradient" x1="0" y1="0" x2="0" y2="1">
                        <stop offset="5%" stopColor="#4F46E5" stopOpacity={0.9} />
                        <stop offset="95%" stopColor="#EC4899" stopOpacity={0.45} />
                      </linearGradient>
                    </defs>
                    <Radar
                      name="My Skills"
                      dataKey="A"
                      stroke="#4F46E5"
                      fill="url(#radarGradient)"
                      fillOpacity={0.75}
                    />
                    <Tooltip />
                  </RadarChart>
                </ResponsiveContainer>
              </div>
              <div className="mt-4 pt-4 border-t border-gray-100 dark:border-gray-700 space-y-3">
                <div className="flex items-center justify-between">
                  <span className="text-sm text-gray-600 dark:text-gray-400 font-medium">
                    Top Strength: React (90%)
                  </span>
                  <Code className="w-4 h-4 text-green-500" />
                </div>
                <div className="flex items-center justify-between">
                  <span className="text-sm text-gray-600 dark:text-gray-400 font-medium">
                    Focus Area: AWS (45%)
                  </span>
                  <Zap className="w-4 h-4 text-amber-500" />
                </div>
              </div>
            </div>
          </div>
        </motion.div>
      ) : (
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ duration: 0.3 }}
          className="space-y-6"
        >
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <div className="bg-gradient-to-br from-white via-white to-indigo-50/40 dark:from-gray-800 dark:via-gray-800 dark:to-gray-900 p-6 rounded-2xl border border-gray-100 dark:border-gray-700 shadow-sm">
              <h3 className="text-lg font-semibold text-dark-900 dark:text-white mb-6 flex items-center gap-2">
                <Activity className="w-5 h-5 text-primary-500" />
                High-Demand Domains (2025)
              </h3>
              <div className="h-80">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart
                    data={MARKET_DEMAND_DATA}
                    layout="vertical"
                    margin={{ top: 5, right: 30, left: 20, bottom: 5 }}
                  >
                    <CartesianGrid
                      strokeDasharray="3 3"
                      horizontal={false}
                      stroke="#E5E7EB"
                    />
                    <XAxis type="number" hide />
                    <YAxis
                      dataKey="skill"
                      type="category"
                      width={120}
                      tick={{ fill: "#4B5563", fontSize: 13, fontWeight: 500 }}
                      axisLine={false}
                      tickLine={false}
                    />
                    <Tooltip
                      cursor={{ fill: "rgba(59,130,246,0.08)" }}
                      contentStyle={{
                        border: "1px solid rgba(59,130,246,0.18)",
                        borderRadius: "10px",
                        boxShadow: "0 12px 24px -16px rgb(0 0 0 / 0.3)",
                      }}
                    />
                    <Bar
                      dataKey="demand"
                      fill="url(#marketBarGradient)"
                      radius={[0, 4, 4, 0]}
                      barSize={24}
                      name="Demand Score"
                    />
                    <defs>
                      <linearGradient id="marketBarGradient" x1="0" y1="0" x2="1" y2="0">
                        <stop offset="0%" stopColor="#4F46E5" />
                        <stop offset="100%" stopColor="#EC4899" />
                      </linearGradient>
                    </defs>
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>

            <div className="bg-gradient-to-br from-white via-white to-emerald-50/40 dark:from-gray-800 dark:via-gray-800 dark:to-gray-900 p-6 rounded-2xl border border-gray-100 dark:border-gray-700 shadow-sm flex flex-col">
              <h3 className="text-lg font-semibold text-dark-900 dark:text-white mb-6 flex items-center gap-2">
                <Building2 className="w-5 h-5 text-accent-500" />
                Domain Overlap (Transition Ease)
              </h3>
              <div className="flex-1 flex flex-col justify-center space-y-6">
                <div className="p-4 bg-white/80 dark:bg-gray-900 rounded-xl border border-amber-100/70 dark:border-gray-700">
                  <div className="flex justify-between items-center mb-2">
                    <span className="font-semibold text-gray-700 dark:text-gray-300">
                      Software Eng. → Data Science
                    </span>
                    <span className="text-sm font-medium text-amber-600">
                      65% Overlap
                    </span>
                  </div>
                  <div className="w-full h-2 bg-gray-200 dark:bg-gray-700 rounded-full overflow-hidden">
                    <div className="h-full bg-amber-500 w-[65%]"></div>
                  </div>
                  <p className="text-xs text-gray-500 dark:text-gray-400 mt-2">
                    Requires: Statistics, ML Frameworks
                  </p>
                </div>

                <div className="p-4 bg-white/80 dark:bg-gray-900 rounded-xl border border-emerald-100/70 dark:border-gray-700">
                  <div className="flex justify-between items-center mb-2">
                    <span className="font-semibold text-gray-700 dark:text-gray-300">
                      Frontend Dev → Full Stack
                    </span>
                    <span className="text-sm font-medium text-green-600">
                      85% Overlap
                    </span>
                  </div>
                  <div className="w-full h-2 bg-gray-200 dark:bg-gray-700 rounded-full overflow-hidden">
                    <div className="h-full bg-green-500 w-[85%]"></div>
                  </div>
                  <p className="text-xs text-gray-500 dark:text-gray-400 mt-2">
                    Requires: Node.js, Databases (SQL/NoSQL)
                  </p>
                </div>

                <div className="p-4 bg-white/80 dark:bg-gray-900 rounded-xl border border-pink-100/70 dark:border-gray-700">
                  <div className="flex justify-between items-center mb-2">
                    <span className="font-semibold text-gray-700 dark:text-gray-300">
                      IT Support → Cybersecurity
                    </span>
                    <span className="text-sm font-medium text-accent-600">
                      70% Overlap
                    </span>
                  </div>
                  <div className="w-full h-2 bg-gray-200 dark:bg-gray-700 rounded-full overflow-hidden">
                    <div className="h-full bg-accent-500 w-[70%]"></div>
                  </div>
                  <p className="text-xs text-gray-500 dark:text-gray-400 mt-2">
                    Requires: Network Security, Penetration Testing
                  </p>
                </div>
              </div>
            </div>
          </div>
        </motion.div>
      )}
    </div>
  );
}
