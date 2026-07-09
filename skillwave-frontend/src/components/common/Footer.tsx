import { Link } from 'react-router-dom'
import { motion } from 'framer-motion'
import { Linkedin, Github, Twitter } from 'lucide-react'

export default function Footer() {
  const footerLinks = {
    Product: ['Features', 'How It Works', 'Insights', 'Skill Intelligence'],
    Company: ['About', 'Contact', 'Blog', 'Careers'],
    Legal: ['Privacy Policy', 'Terms & Conditions', 'Cookie Policy'],
  }

  const socialLinks = [
    { icon: Linkedin, href: '#', label: 'LinkedIn' },
    { icon: Github, href: '#', label: 'GitHub' },
    { icon: Twitter, href: '#', label: 'Twitter' },
  ]

  return (
    <footer className="bg-dark-950 text-white">
      <div className="container mx-auto px-4 py-12">
        {/* Main Footer Content */}
        <div className="grid grid-cols-1 md:grid-cols-4 gap-8 mb-8">
          {/* Brand */}
          <motion.div className="flex flex-col gap-4">
            <div className="text-2xl font-bold text-white">SkillWave</div>
            <p className="text-dark-400 text-sm">
              Master your career with AI-powered job intelligence.
            </p>
            <div className="flex gap-3">
              {socialLinks.map((social) => {
                const Icon = social.icon
                return (
                  <motion.a
                    key={social.label}
                    href={social.href}
                    whileHover={{ scale: 1.2, y: -2 }}
                    className="text-dark-400 hover:text-primary-400 transition-colors"
                    aria-label={social.label}
                  >
                    <Icon size={20} />
                  </motion.a>
                )
              })}
            </div>
          </motion.div>

          {/* Footer Links */}
          {Object.entries(footerLinks).map(([category, links]) => (
            <div key={category}>
              <h3 className="font-semibold mb-4">{category}</h3>
              <ul className="space-y-2">
                {links.map((link) => (
                  <li key={link}>
                    <motion.a
                      href="#"
                      whileHover={{ x: 4 }}
                      className="text-dark-400 hover:text-primary-400 text-sm transition-colors"
                    >
                      {link}
                    </motion.a>
                  </li>
                ))}
              </ul>
            </div>
          ))}
        </div>

        {/* Divider */}
        <div className="border-t border-dark-800 my-8"></div>

        {/* Bottom Footer */}
        <div className="flex flex-col md:flex-row items-center justify-between text-sm text-dark-400">
          <p>© 2026 SkillWave — Built for smarter careers.</p>
          <p>Made with ❤️ for job seekers and career changers</p>
        </div>
      </div>
    </footer>
  )
}
