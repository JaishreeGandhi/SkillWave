import { motion } from "framer-motion";

const stats = [
  { value: "50,000+", label: "Jobs Analyzed" },
  { value: "1,500+", label: "Skills Identified" },
  { value: "10+", label: "Platforms Supported" },
  { value: "95%", label: "Faster Job Discovery" },
];

export default function StatsSection() {
  const containerVariants = {
    hidden: { opacity: 0 },
    visible: {
      opacity: 1,
      transition: {
        staggerChildren: 0.1,
        delayChildren: 0.1,
      },
    },
  };

  const itemVariants = {
    hidden: { opacity: 0, scale: 0.8 },
    visible: {
      opacity: 1,
      scale: 1,
      transition: { type: "spring", stiffness: 100, damping: 15 },
    },
  };

  return (
    <section
      id="insights"
      className="section bg-gradient-to-r from-dark-950 to-dark-900 text-white"
    >
      <div className="container">
        <motion.div
          className="grid grid-cols-2 md:grid-cols-4 gap-8"
          variants={containerVariants}
          initial="hidden"
          whileInView="visible"
          viewport={{ once: true, amount: 0.5 }}
        >
          {stats.map((stat, index) => (
            <motion.div
              key={index}
              variants={itemVariants}
              className="text-center"
              whileHover={{ y: -5 }}
            >
              <motion.div
                className="text-4xl md:text-5xl font-bold gradient-text mb-2"
                whileInView={{ scale: 1.1 }}
                initial={{ scale: 1 }}
                transition={{ type: "spring" }}
              >
                {stat.value.split("+")[0]}
                {stat.value.includes("+") ? "+" : ""}
              </motion.div>
              <div className="text-dark-300 text-lg">{stat.label}</div>
            </motion.div>
          ))}
        </motion.div>

        {/* Testimonial */}
        <motion.div
          className="mt-16 pt-16 border-t border-dark-800"
          initial={{ opacity: 0, y: 30 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true }}
          transition={{ type: "spring", stiffness: 100, damping: 15 }}
        >
          <div className="max-w-2xl mx-auto text-center">
            <motion.p
              className="text-2xl font-semibold italic mb-4"
              whileHover={{ scale: 1.05 }}
            >
              "SkillWave helped me understand what skills companies actually
              demand before applying."
            </motion.p>
            <p className="text-dark-400">— Final Year Engineering Student</p>
          </div>
        </motion.div>
      </div>
    </section>
  );
}
