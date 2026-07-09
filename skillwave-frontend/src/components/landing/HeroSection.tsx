import { motion } from "framer-motion";
import { ArrowRight } from "lucide-react";
import Button from "../common/Button";
import { useNavigate } from "react-router-dom";
import { useAuth } from "@/context/AuthContext";

export default function HeroSection() {
  const navigate = useNavigate();
  const { user } = useAuth();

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
    hidden: { opacity: 0, y: 20 },
    visible: {
      opacity: 1,
      y: 0,
      transition: { type: "spring", stiffness: 100, damping: 15 },
    },
  };

  return (
    <section className="relative min-h-screen flex items-center justify-center overflow-hidden">
      {/* Animated Background */}
      <motion.div
        className="absolute inset-0 opacity-30"
        animate={{
          background: [
            "radial-gradient(circle at 0% 0%, #2563eb 0%, transparent 50%)",
            "radial-gradient(circle at 100% 100%, #ff5a5f 0%, transparent 50%)",
            "radial-gradient(circle at 0% 100%, #2563eb 0%, transparent 50%)",
            "radial-gradient(circle at 0% 0%, #2563eb 0%, transparent 50%)",
          ],
        }}
        transition={{ duration: 20, repeat: Infinity }}
      />

      {/* Content */}
      <motion.div
        className="relative container mx-auto px-4 py-20 md:py-32"
        variants={containerVariants}
        initial="hidden"
        animate="visible"
      >
        <div className="max-w-4xl mx-auto text-center">
          {/* Tagline */}
          <motion.div
            variants={itemVariants}
            className="inline-flex items-center gap-2 px-4 py-2 rounded-full bg-primary-100 dark:bg-primary-900/40 border border-primary-200 dark:border-primary-900 mb-6"
          >
            <span className="text-primary-600 font-medium text-sm">
              ✨ Smarter Job Search
            </span>
          </motion.div>

          {/* Main Title */}
          <motion.h1
            variants={itemVariants}
            className="text-5xl md:text-7xl font-bold mb-6 leading-tight"
          >
            Discover Jobs That Match Your{" "}
            <span className="gradient-text">Skills</span> — And The{" "}
            <span className="gradient-text">Skills</span> You Need Next
          </motion.h1>

          {/* Subtitle */}
          <motion.p
            variants={itemVariants}
            className="text-xl text-dark-600 dark:text-gray-300 mb-8 max-w-2xl mx-auto leading-relaxed"
          >
            AI-powered job intelligence platform that mines opportunities from
            multiple platforms and shows exactly what skills you need to grow.
          </motion.p>

          {/* Tagline */}
          <motion.p
            variants={itemVariants}
            className="text-lg text-primary-600 font-semibold mb-12 italic"
          >
            "Mine Jobs. Measure Skills. Master Your Career."
          </motion.p>

          {/* CTA Buttons */}
          <motion.div
            variants={itemVariants}
            className="flex flex-col sm:flex-row gap-4 justify-center items-center"
          >
            <Button
              variant="primary"
              size="lg"
              onClick={() => navigate(user ? "/dashboard" : "/login")}
              icon={<ArrowRight size={20} />}
            >
              {user ? "Go to Dashboard" : "Get Started"}
            </Button>
            <motion.button
              whileHover={{ scale: 1.05 }}
              whileTap={{ scale: 0.95 }}
              onClick={() =>
                document
                  .getElementById("features")
                  ?.scrollIntoView({ behavior: "smooth" })
              }
              className="flex items-center gap-2 text-primary-600 hover:text-primary-700 font-semibold transition-colors"
            >
              Explore Platform <ArrowRight size={20} />
            </motion.button>
          </motion.div>

          {/* Stats */}
          <motion.div
            variants={itemVariants}
            className="grid grid-cols-3 gap-4 md:gap-8 mt-16 pt-12 border-t border-dark-200 dark:border-gray-700"
          >
            {[
              { value: "50K+", label: "Jobs Analyzed" },
              { value: "1.5K+", label: "Skills Identified" },
              { value: "95%", label: "Faster Discovery" },
            ].map((stat, i) => (
              <motion.div
                key={i}
                whileInView={{ y: 0, opacity: 1 }}
                initial={{ y: 20, opacity: 0 }}
                transition={{ delay: i * 0.1 }}
                className="text-center"
              >
                <div className="text-3xl md:text-4xl font-bold gradient-text">
                  {stat.value}
                </div>
                <div className="text-dark-600 dark:text-gray-300 text-sm mt-1">
                  {stat.label}
                </div>
              </motion.div>
            ))}
          </motion.div>
        </div>
      </motion.div>

      {/* Floating Elements */}
      <motion.div
        className="absolute top-20 right-10 w-20 h-20 bg-primary-400/20 rounded-full blur-2xl"
        animate={{ y: [0, 30, 0], x: [0, 20, 0] }}
        transition={{ duration: 6, repeat: Infinity }}
      />
      <motion.div
        className="absolute bottom-20 left-10 w-32 h-32 bg-accent-400/20 rounded-full blur-3xl"
        animate={{ y: [0, -30, 0], x: [0, -20, 0] }}
        transition={{ duration: 8, repeat: Infinity }}
      />
    </section>
  );
}
