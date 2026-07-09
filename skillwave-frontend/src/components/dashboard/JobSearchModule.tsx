import { useState } from "react";
import { Search, MapPin, DollarSign, ExternalLink } from "lucide-react";
import Button from "../common/Button";
import { useJobs } from "../../hooks/useJobs";
import { motion } from "framer-motion";

export interface JobFilters {
  skills: string[];
  location?: string;
  platforms?: string[];
  salaryMin?: number;
  salaryMax?: number;
}

export default function JobSearchModule() {
  const [filters, setFilters] = useState<JobFilters>({ skills: [] });
  const [searchText, setSearchText] = useState("");
  const { jobs, loading, error, searchJobs, pagination } = useJobs();
  const totalPages = Math.max(
    1,
    Math.ceil((pagination.total || 0) / (pagination.limit || 1)),
  );

  const handleSearch = async () => {
    await searchJobs(searchText, filters.skills, filters.platforms, 1);
  };

  const handleAddSkill = (skill: string) => {
    if (!filters.skills.includes(skill)) {
      setFilters({
        ...filters,
        skills: [...filters.skills, skill],
      });
    }
  };

  const handleRemoveSkill = (skill: string) => {
    setFilters({
      ...filters,
      skills: filters.skills.filter((s) => s !== skill),
    });
  };

  const container = {
    hidden: { opacity: 0 },
    show: {
      opacity: 1,
      transition: {
        staggerChildren: 0.1,
      },
    },
  };

  const item = {
    hidden: { opacity: 0, y: 20 },
    show: { opacity: 1, y: 0 },
  };

  return (
    <div className="w-full">
      {/* Search Header */}
      <div className="bg-gradient-to-r from-primary-50 via-white to-accent-50 dark:from-gray-900 dark:via-gray-800 dark:to-slate-900 p-6 rounded-2xl border border-primary-100/80 dark:border-gray-700 mb-6 shadow-[0_12px_40px_-24px_rgba(59,130,246,0.55)]">
        <div className="flex items-center gap-3 mb-4">
          <div className="p-3 rounded-xl bg-gradient-to-br from-primary-500 to-accent-500 text-white shadow-lg shadow-primary-500/30">
            <Search className="w-5 h-5" />
          </div>
          <h2 className="text-2xl font-bold text-dark-900 dark:text-white">
            Job Search
          </h2>
        </div>

        {/* Search Input */}
        <div className="flex gap-2 mb-4">
          <div className="flex-1 relative">
            <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 text-primary-400 w-5 h-5" />
            <input
              type="text"
              placeholder="Search jobs by title..."
              value={searchText}
              onChange={(e) => setSearchText(e.target.value)}
              className="w-full pl-10 pr-4 py-3 rounded-xl border border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-800/90 text-dark-900 dark:text-white shadow-sm focus:ring-2 focus:ring-primary-500 focus:border-transparent placeholder:text-gray-400"
            />
          </div>
          <Button onClick={handleSearch} loading={loading} className="shadow-md shadow-primary-500/20">
            Search
          </Button>
        </div>

        {/* Skill Filters */}
        <div className="mb-4">
          <label className="block text-sm font-semibold text-dark-700 dark:text-gray-200 mb-2">
            Filter by Skills
          </label>
          <div className="flex flex-wrap gap-2 mb-2">
            {["Python", "JavaScript", "React", "AWS", "Docker", "SQL"].map(
              (skill) => (
                <button
                  key={skill}
                  onClick={() => handleAddSkill(skill)}
                  className={`px-3 py-1.5 rounded-full text-sm font-medium transition ${
                    filters.skills.includes(skill)
                      ? "bg-gradient-to-r from-primary-500 to-accent-500 text-white shadow-md shadow-primary-500/25"
                      : "bg-white dark:bg-gray-800/80 text-gray-700 dark:text-gray-300 border border-gray-300 dark:border-gray-600 hover:border-primary-400 hover:text-primary-600 dark:hover:text-primary-300"
                  }`}
                >
                  + {skill}
                </button>
              ),
            )}
          </div>

          {/* Selected Skills */}
          {filters.skills.length > 0 && (
            <div className="flex flex-wrap gap-2 p-3 bg-white/90 dark:bg-gray-800/80 rounded-xl border border-gray-200 dark:border-gray-700 shadow-inner">
              {filters.skills.map((skill) => (
                <div
                  key={skill}
                  className="flex items-center gap-2 bg-gradient-to-r from-primary-100 to-accent-100 dark:from-primary-900/40 dark:to-accent-900/40 text-primary-700 dark:text-primary-200 px-3 py-1 rounded-full text-sm"
                >
                  {skill}
                  <button
                    onClick={() => handleRemoveSkill(skill)}
                    className="text-primary-700 dark:text-primary-200 hover:text-primary-900 dark:hover:text-white font-bold"
                  >
                    ×
                  </button>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>

      {/* Error Display */}
      {error && (
        <div className="bg-red-50 dark:bg-red-950/40 border border-red-200 dark:border-red-900/50 text-red-700 dark:text-red-300 px-4 py-3 rounded-lg mb-4">
          {error}
        </div>
      )}

      {/* Results Loading */}
      {loading && (
        <div className="flex justify-center py-12">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-500"></div>
        </div>
      )}

      {/* Results Grid */}
      <motion.div
        className="grid grid-cols-1 gap-4"
        variants={container}
        initial="hidden"
        animate="show"
      >
        {jobs.map((job) => (
          <motion.div
            key={job.job_id}
            variants={item}
            whileHover={{ y: -4 }}
            className="bg-white dark:bg-gray-800/80 border border-gray-200 dark:border-gray-700 rounded-xl p-5 hover:shadow-xl hover:shadow-primary-500/10 transition"
          >
            <div className="flex justify-between items-start mb-3">
              <div className="flex-1">
                <h3 className="text-lg font-semibold text-dark-900 dark:text-white mb-1">
                  {job.title}
                </h3>
                <p className="text-gray-600 dark:text-gray-400 font-medium">
                  {job.company}
                </p>
              </div>
              {job.job_url ? (
                <a
                  href={job.job_url}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="bg-primary-500 text-white p-2 rounded-lg hover:bg-primary-600 transition"
                >
                  <ExternalLink className="w-5 h-5" />
                </a>
              ) : (
                <span className="bg-gray-300 dark:bg-gray-700 text-white p-2 rounded-lg cursor-not-allowed">
                  <ExternalLink className="w-5 h-5" />
                </span>
              )}
            </div>

            {/* Job Details */}
            <div className="flex flex-wrap gap-4 text-sm text-gray-600 dark:text-gray-400 mb-3">
              {job.location && (
                <div className="flex items-center gap-1">
                  <MapPin className="w-4 h-4" />
                  {job.location}
                </div>
              )}
              {job.salary && (
                <div className="flex items-center gap-1 bg-emerald-50 dark:bg-emerald-900/30 text-emerald-700 dark:text-emerald-300 px-2 py-1 rounded font-bold">
                  <DollarSign className="w-4 h-4" />
                  {job.salary}
                </div>
              )}
              <span className="px-2 py-1 bg-slate-100 dark:bg-slate-800 rounded text-xs font-medium text-slate-700 dark:text-slate-200">
                {job.source}
              </span>
            </div>

            {/* Description */}
            {job.description && (
              <p className="text-gray-600 dark:text-gray-400 text-sm mb-3 line-clamp-2">
                {job.description}
              </p>
            )}

            {/* Skills */}
            {job.extracted_skills && job.extracted_skills.length > 0 && (
              <div className="flex flex-wrap gap-2">
                {job.extracted_skills.slice(0, 5).map((skill, idx) => (
                  <span
                    key={idx}
                    className="text-xs bg-gradient-to-r from-primary-50 to-accent-50 dark:from-primary-900/30 dark:to-accent-900/30 text-primary-700 dark:text-primary-200 px-2 py-1 rounded"
                  >
                    {skill}
                  </span>
                ))}
                {job.extracted_skills.length > 5 && (
                  <span className="text-xs bg-gray-100 dark:bg-gray-800 text-gray-600 dark:text-gray-400 px-2 py-1 rounded">
                    +{job.extracted_skills.length - 5} more
                  </span>
                )}
              </div>
            )}
          </motion.div>
        ))}
      </motion.div>

      {/* No Results */}
      {!loading && jobs.length === 0 && (
        <div className="text-center py-12">
          <p className="text-gray-600 dark:text-gray-400 mb-2">No jobs found</p>
          <p className="text-sm text-gray-500 dark:text-gray-400">
            Try adjusting your filters
          </p>
        </div>
      )}

      {/* Pagination */}
      {totalPages > 1 && (
        <div className="flex justify-center gap-2 mt-8">
          <Button variant="secondary" disabled={pagination.page === 1}>
            Previous
          </Button>
          <span className="flex items-center px-4">
            Page {pagination.page} of {totalPages}
          </span>
          <Button variant="secondary" disabled={pagination.page === totalPages}>
            Next
          </Button>
        </div>
      )}
    </div>
  );
}
