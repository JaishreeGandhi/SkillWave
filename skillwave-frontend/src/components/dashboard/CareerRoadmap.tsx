import React, { useState } from "react";
import {
  Target,
  Zap,
  BookOpen,
  Award,
  ArrowRight,
  ArrowLeft,
  ExternalLink,
} from "lucide-react";
import Button from "../common/Button";
import { motion } from "framer-motion";

interface CareerStep {
  title: string;
  description: string;
  skills: string[];
  timeframe: string;
  difficulty: "Beginner" | "Intermediate" | "Advanced";
  links: { name: string; url: string }[];
}

export default function CareerRoadmap() {
  const [mode, setMode] = useState<"idle" | "new_skill" | "transition">("idle");
  const [topic, setTopic] = useState("");
  const [currentStep, setCurrentStep] = useState(0);
  const [steps, setSteps] = useState<CareerStep[]>([]);

  const handleGenerate = () => {
    if (!topic) return;

    // Generate dummy roadmap based on topic and mode
    let generatedSteps: CareerStep[] = [];

    if (mode === "new_skill") {
      generatedSteps = [
        {
          title: `Foundation: ${topic} Basics`,
          description: `Learn the theoretical and practical basics of ${topic}.`,
          skills: [topic, "Core Principles", "Environment Setup"],
          timeframe: "1-2 months",
          difficulty: "Beginner",
          links: [
            {
              name: `Coursera: Intro to ${topic}`,
              url: "https://coursera.org",
            },
            {
              name: `YouTube: ${topic} Crash Course`,
              url: "https://youtube.com",
            },
          ],
        },
        {
          title: `Intermediate: Building with ${topic}`,
          description: `Apply your knowledge to build real-world applications.`,
          skills: ["Project Architecture", "Best Practices", "Debugging"],
          timeframe: "2-3 months",
          difficulty: "Intermediate",
          links: [
            { name: `Udemy: Advanced ${topic}`, url: "https://udemy.com" },
          ],
        },
        {
          title: `Advanced: Mastering ${topic}`,
          description: `Deep dive into advanced topics and performance profiling.`,
          skills: ["Optimization", "System Design", "Deployment"],
          timeframe: "3+ months",
          difficulty: "Advanced",
          links: [{ name: `Official Documentation`, url: "#" }],
        },
      ];
    } else {
      generatedSteps = [
        {
          title: `Bridge the Gap: Transferable Skills`,
          description: `Identify how your previous experience applies to ${topic}.`,
          skills: ["Domain Knowledge", "Adaptability", "Soft Skills"],
          timeframe: "2-4 weeks",
          difficulty: "Beginner",
          links: [
            {
              name: `LinkedIn Learning: Transitioning to ${topic}`,
              url: "https://linkedin.com/learning",
            },
          ],
        },
        {
          title: `Upskilling: Core ${topic} Technologies`,
          description: `Fill the technical gaps required for your new domain.`,
          skills: [topic, "Required Tooling", "Industry Standards"],
          timeframe: "2-4 months",
          difficulty: "Intermediate",
          links: [
            {
              name: `Pluralsight: Learning path for ${topic}`,
              url: "https://pluralsight.com",
            },
          ],
        },
        {
          title: `Job Ready: Portfolio & Interviewing`,
          description: `Build a portfolio tailored to ${topic} roles.`,
          skills: ["Interview Prep", "Portfolio Building", "Networking"],
          timeframe: "1-2 months",
          difficulty: "Advanced",
          links: [
            { name: `Pramp: Skill assessment`, url: "https://pramp.com" },
          ],
        },
      ];
    }

    setSteps(generatedSteps);
    setCurrentStep(0);
  };

  const container = {
    hidden: { opacity: 0 },
    show: { opacity: 1, transition: { staggerChildren: 0.1 } },
  };

  const item = {
    hidden: { opacity: 0, y: 20 },
    show: { opacity: 1, y: 0 },
  };

  if (mode === "idle" || steps.length === 0) {
    return (
      <div className="bg-gradient-to-br from-white via-white to-primary-50/50 dark:from-gray-800 dark:via-gray-800 dark:to-gray-900 rounded-2xl border border-gray-200 dark:border-gray-700 p-8 text-center w-full shadow-sm">
        <Target className="w-12 h-12 text-primary-500 mx-auto mb-4 drop-shadow" />
        <h2 className="text-2xl font-bold text-dark-900 dark:text-white mb-6">
          Interactive Career Roadmap
        </h2>
        <div className="flex flex-col md:flex-row gap-4 justify-center">
          <Button
            variant={mode === "new_skill" ? "primary" : "secondary"}
            onClick={() => setMode("new_skill")}
          >
            Learning a New Skill
          </Button>
          <Button
            variant={mode === "transition" ? "primary" : "secondary"}
            onClick={() => setMode("transition")}
          >
            Transitioning Domains
          </Button>
        </div>

        {mode !== "idle" && (
          <motion.div
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            className="mt-8 max-w-md mx-auto"
          >
            <input
              type="text"
              placeholder={
                mode === "new_skill"
                  ? "e.g. React, Machine Learning, AWS"
                  : "e.g. Data Scientist, Product Manager"
              }
              className="w-full px-4 py-3 rounded-xl border border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-800 dark:text-white dark:placeholder-gray-400 focus:ring-2 focus:ring-primary-500 focus:border-transparent shadow-sm mb-4"
              value={topic}
              onChange={(e) => setTopic(e.target.value)}
            />
            <Button
              className="w-full"
              onClick={handleGenerate}
              disabled={!topic}
            >
              Generate My Custom Roadmap
            </Button>
          </motion.div>
        )}
      </div>
    );
  }

  const completionPercentage = ((currentStep + 1) / steps.length) * 100;

  return (
    <motion.div
      className="w-full"
      variants={container}
      initial="hidden"
      animate="show"
    >
      <div className="flex justify-between items-center mb-6">
        <motion.div variants={item} className="flex items-center gap-3">
          <Target className="w-6 h-6 text-primary-500" />
          <h2 className="text-2xl font-bold text-dark-900 dark:text-white">
            {topic} Roadmap
          </h2>
        </motion.div>
        <Button variant="outline" size="sm" onClick={() => setSteps([])}>
          Start Over
        </Button>
      </div>

      <motion.div
        variants={item}
        className="bg-gradient-to-r from-white via-white to-accent-50/35 dark:from-gray-800 dark:via-gray-800 dark:to-gray-900 rounded-2xl border border-gray-200 dark:border-gray-700 p-6 mb-6 shadow-sm"
      >
        <div className="flex justify-between items-center mb-3">
          <p className="text-sm font-medium text-gray-700 dark:text-gray-300">
            Step {currentStep + 1} of {steps.length}
          </p>
          <p className="text-sm font-semibold text-primary-600">
            {Math.round(completionPercentage)}% Complete
          </p>
        </div>
        <div className="w-full h-3 bg-gray-200 dark:bg-gray-700 rounded-full overflow-hidden shadow-inner">
          <motion.div
            className="h-full bg-gradient-to-r from-primary-500 via-fuchsia-500 to-accent-500"
            initial={{ width: "0%" }}
            animate={{ width: `${completionPercentage}%` }}
            transition={{ duration: 0.6, ease: "easeOut" }}
          ></motion.div>
        </div>
      </motion.div>

      <motion.div variants={item} className="space-y-4">
        {steps.map((step, index) => (
          <motion.div
            key={index}
            className={`bg-white dark:bg-gray-800/80 border-2 rounded-2xl p-6 transition ${index === currentStep ? "border-primary-500 shadow-[0_18px_40px_-22px_rgba(59,130,246,0.65)] scale-[1.01]" : "border-gray-200 dark:border-gray-700 opacity-75"}`}
          >
            <div className="flex items-start gap-4">
              <div
                className={`flex-shrink-0 w-12 h-12 rounded-full flex items-center justify-center ${index === currentStep ? "bg-gradient-to-br from-primary-500 to-accent-500 text-white font-bold shadow-md shadow-primary-500/25" : "bg-gray-100 dark:bg-gray-800 text-gray-500 dark:text-gray-400 font-semibold"}`}
              >
                {index + 1}
              </div>
              <div className="flex-1">
                <div className="flex items-center gap-2 mb-1">
                  <h3 className="text-lg font-semibold text-dark-900 dark:text-white">
                    {step.title}
                  </h3>
                  <span className="text-xs font-medium px-2 py-1 rounded-full bg-gradient-to-r from-gray-100 to-slate-100 dark:from-gray-800 dark:to-gray-700 text-gray-700 dark:text-gray-300">
                    {step.difficulty}
                  </span>
                </div>
                <p className="text-gray-600 dark:text-gray-400">
                  {step.description}
                </p>
              </div>
              <div className="text-right">
                <p className="text-sm font-medium text-gray-700 dark:text-gray-300">
                  {step.timeframe}
                </p>
              </div>
            </div>

            {index === currentStep && (
              <motion.div
                initial={{ opacity: 0, height: 0 }}
                animate={{ opacity: 1, height: "auto" }}
                className="mt-4 pt-4 border-t border-gray-200 dark:border-gray-700 overflow-hidden"
              >
                <div className="mb-4">
                  <h4 className="font-semibold text-dark-900 dark:text-white mb-3">
                    Key Skills:
                  </h4>
                  <div className="flex flex-wrap gap-2">
                    {step.skills.map((skill) => (
                      <span
                        key={skill}
                        className="px-3 py-1.5 bg-gradient-to-r from-primary-100 to-accent-100 dark:from-primary-900/40 dark:to-accent-900/40 text-primary-700 dark:text-primary-200 rounded-full text-sm font-medium"
                      >
                        {skill}
                      </span>
                    ))}
                  </div>
                </div>

                <div className="mb-6">
                  <h4 className="font-semibold text-dark-900 dark:text-white mb-3 flex items-center gap-2">
                    <BookOpen className="w-4 h-4" /> Recommended Resources:
                  </h4>
                  <ul className="space-y-2">
                    {step.links.map((link, i) => (
                      <li key={i}>
                        <a
                          href={link.url}
                          target="_blank"
                          rel="noreferrer"
                          className="text-primary-600 hover:text-primary-800 dark:text-primary-300 dark:hover:text-primary-200 flex items-center gap-1 font-medium transition"
                        >
                          {link.name} <ExternalLink className="w-3 h-3" />
                        </a>
                      </li>
                    ))}
                  </ul>
                </div>

                <div className="flex gap-2 justify-end">
                  {index > 0 && (
                    <Button
                      onClick={() => setCurrentStep(index - 1)}
                      variant="secondary"
                    >
                      <ArrowLeft className="w-4 h-4 mr-2" /> Previous
                    </Button>
                  )}
                  {index < steps.length - 1 ? (
                    <Button
                      onClick={() => setCurrentStep(index + 1)}
                      variant="primary"
                    >
                      Next Step <ArrowRight className="w-4 h-4 ml-2" />
                    </Button>
                  ) : (
                    <Button onClick={() => setSteps([])} variant="primary">
                      Complete Roadmap
                    </Button>
                  )}
                </div>
              </motion.div>
            )}
          </motion.div>
        ))}
      </motion.div>
    </motion.div>
  );
}
