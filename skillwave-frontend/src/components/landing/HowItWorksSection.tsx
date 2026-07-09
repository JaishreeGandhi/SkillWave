import { motion } from "framer-motion";
import { ArrowRight } from "lucide-react";

const steps = [
  {
    number: "01",
    title: "Enter Your Skills",
    description:
      "Type skills or keywords like Python, SQL, Data Science or AI.",
  },
  {
    number: "02",
    title: "Choose Platforms",
    description:
      "Select where you want to search jobs such as LinkedIn, Indeed or GitHub.",
  },
  {
    number: "03",
    title: "We Mine & Analyze Jobs",
    description:
      "Backend system scrapes jobs, preprocesses data using NLP, and sorts relevant opportunities.",
  },
  {
    number: "04",
    title: "Get Insights & Skill Roadmap",
    description:
      "View job listings, analytics graphs, and skill improvement recommendations.",
  },
];

export default function HowItWorksSection() {
  const containerVariants = {
    hidden: { opacity: 0 },
    visible: {
      opacity: 1,
      transition: {
        staggerChildren: 0.2,
        delayChildren: 0.1,
      },
    },
  };

  const itemVariants = {
    hidden: { opacity: 0, x: -30 },
    visible: {
      opacity: 1,
      x: 0,
      transition: { type: "spring", stiffness: 100, damping: 15 },
    },
  };

  return (
    <section id="how-it-works" className="section">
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
            How <span className="gradient-text">SkillWave</span> Works
          </motion.h2>
          <motion.p
            variants={itemVariants}
            className="text-xl text-dark-600 dark:text-gray-300 max-w-2xl mx-auto"
          >
            Four simple steps to discover opportunities and master your career
          </motion.p>
        </motion.div>

        <motion.div
          className="relative"
          variants={containerVariants}
          initial="hidden"
          whileInView="visible"
          viewport={{ once: true, amount: 0.2 }}
        >
          {/* Connecting Line */}
          <div className="absolute left-1/2 top-0 bottom-0 w-1 bg-gradient-to-b from-primary-600 via-accent-600 to-transparent transform -translate-x-1/2 hidden lg:block" />

          <div className="grid grid-cols-1 lg:grid-cols-2 gap-12">
            {steps.map((step, index) => (
              <motion.div
                key={index}
                variants={itemVariants}
                className={`relative ${index % 2 === 1 ? "lg:col-start-2" : ""}`}
              >
                <motion.div
                  className="flex items-start gap-6"
                  whileHover={{ x: 10 }}
                >
                  {/* Step Number */}
                  <motion.div
                    className="relative flex-shrink-0"
                    whileHover={{ scale: 1.2 }}
                  >
                    <div className="absolute inset-0 bg-gradient-to-br from-primary-600 to-accent-600 rounded-full blur-lg opacity-75" />
                    <div className="relative w-16 h-16 bg-gradient-to-br from-primary-600 to-accent-600 rounded-full flex items-center justify-center text-white font-bold text-xl">
                      {step.number}
                    </div>
                  </motion.div>

                  {/* Content */}
                  <div className="flex-1 pt-2">
                    <h3 className="text-2xl font-semibold mb-2 text-dark-900 dark:text-white">
                      {step.title}
                    </h3>
                    <p className="text-dark-600 dark:text-gray-300 text-lg">
                      {step.description}
                    </p>
                  </div>
                </motion.div>

                {/* Arrow */}
                {index < steps.length - 1 && (
                  <motion.div
                    className="hidden lg:flex justify-center mt-8"
                    animate={{ y: [0, 10, 0] }}
                    transition={{ duration: 2, repeat: Infinity }}
                  >
                    <ArrowRight
                      size={24}
                      className="text-primary-600 rotate-90"
                    />
                  </motion.div>
                )}
              </motion.div>
            ))}
          </div>
        </motion.div>
      </div>
    </section>
  );
}
