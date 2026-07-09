import { motion } from "framer-motion";
import { Search, Globe, BarChart3, Brain } from "lucide-react";

const features = [
  {
    icon: Search,
    name: "Smart Skill-Based Job Search",
    description:
      "Search jobs using skills like Python, Data Science, SQL or Machine Learning across multiple platforms in one unified experience.",
  },
  {
    icon: Globe,
    name: "Multi-Platform Job Mining",
    description:
      "Automatically collect and organize job listings from platforms like LinkedIn, Indeed, and GitHub to save your search time.",
  },
  {
    icon: BarChart3,
    name: "Real-Time Market Insights",
    description:
      "Interactive charts and analytics show trending skills, job domains, and demand distribution to help you make better career decisions.",
  },
  {
    icon: Brain,
    name: "Skill Gap Intelligence",
    description:
      "Compare your current skills with job requirements and get a visual roadmap of what you need to learn next.",
  },
];

export default function FeaturesSection() {
  const containerVariants = {
    hidden: { opacity: 0 },
    visible: {
      opacity: 1,
      transition: {
        staggerChildren: 0.15,
        delayChildren: 0.1,
      },
    },
  };

  const itemVariants = {
    hidden: { opacity: 0, y: 30 },
    visible: {
      opacity: 1,
      y: 0,
      transition: { type: "spring", stiffness: 100, damping: 15 },
    },
  };

  return (
    <section id="features" className="section bg-dark-50 dark:bg-gray-800">
      <div className="container">
        <motion.div
          className="text-center mb-16"
          variants={containerVariants}
          initial="hidden"
          whileInView="visible"
          viewport={{ once: true, amount: 0.3 }}
        >
          <motion.h2
            variants={itemVariants}
            className="text-4xl md:text-5xl font-bold mb-4"
          >
            Powerful Features for{" "}
            <span className="gradient-text">Smart Job Hunting</span>
          </motion.h2>
          <motion.p
            variants={itemVariants}
            className="text-xl text-dark-600 dark:text-gray-300 max-w-2xl mx-auto"
          >
            Everything you need to find the right job and develop the skills
            that matter
          </motion.p>
        </motion.div>

        <motion.div
          className="grid grid-cols-1 md:grid-cols-2 gap-8"
          variants={containerVariants}
          initial="hidden"
          whileInView="visible"
          viewport={{ once: true, amount: 0.2 }}
        >
          {features.map((feature, index) => {
            const Icon = feature.icon;
            return (
              <motion.div
                key={index}
                variants={itemVariants}
                whileHover={{ y: -10 }}
                className="card group"
              >
                <motion.div
                  className="mb-4 p-3 bg-primary-100 dark:bg-primary-900/40 rounded-lg w-fit group-hover:bg-primary-200 transition-colors"
                  whileHover={{ rotate: 10, scale: 1.1 }}
                >
                  <Icon size={28} className="text-primary-600" />
                </motion.div>
                <h3 className="text-xl font-semibold mb-2 text-dark-900 dark:text-white">
                  {feature.name}
                </h3>
                <p className="text-dark-600 dark:text-gray-300">
                  {feature.description}
                </p>
              </motion.div>
            );
          })}
        </motion.div>
      </div>
    </section>
  );
}
