import React, { useEffect, useState, useMemo } from 'react';
import {
  Plus,
  ArrowRight,
  Clock,
  FolderGit2,
  Search,
  Trash2,
  AlertTriangle,
  CheckCircle,
  X,
  Loader2,
} from 'lucide-react';
import { motion, useReducedMotion } from 'framer-motion';
import { useProjectStore } from '../../stores/useProjectStore';
import { useAuthStore } from '../../stores/useAuthStore';
import { Project } from '../../types';
import { API_BASE } from '../../api/config';

type FilterTab = 'all' | 'ready' | 'draft';

export const ProjectsScreen: React.FC = () => {
  const { setCurrentProject, setActiveStep } = useProjectStore();
  const { token, user } = useAuthStore();
  const [projects, setProjects] = useState<Project[]>([]);
  const [loading, setLoading] = useState(true);
  const [searchQuery, setSearchQuery] = useState('');
  const [activeTab, setActiveTab] = useState<FilterTab>('all');
  const [projectToDelete, setProjectToDelete] = useState<Project | null>(null);
  const [isDeleting, setIsDeleting] = useState(false);
  const [deleteError, setDeleteError] = useState<string | null>(null);
  const [toastMessage, setToastMessage] = useState<string | null>(null);
  const shouldReduceMotion = useReducedMotion();

  useEffect(() => {
    fetch(`${API_BASE}/api/projects`, {
      headers: token ? { Authorization: `Bearer ${token}` } : {},
    })
      .then((res) => (res.ok ? res.json() : []))
      .then((data) => {
        setProjects(data);
        setLoading(false);
      })
      .catch(() => {
        setLoading(false);
      });
  }, [token]);

  const handleSelect = (project: Project) => {
    setCurrentProject(project);
    if (project.status === 'ready' || project.current_step >= 7) {
      setActiveStep('build');
    } else {
      setActiveStep('describe');
    }
  };

  const handleDelete = async (project: Project) => {
    setIsDeleting(true);
    setDeleteError(null);
    try {
      const res = await fetch(`${API_BASE}/api/projects/${project.id}`, {
        method: 'DELETE',
        headers: token ? { Authorization: `Bearer ${token}` } : {},
      });
      if (!res.ok) {
        const errData = await res.json().catch(() => ({}));
        throw new Error(errData.detail || 'Failed to delete project');
      }
      setProjects((prev) => prev.filter((p) => p.id !== project.id));
      if (useProjectStore.getState().currentProject?.id === project.id) {
        setCurrentProject(null);
      }
      setProjectToDelete(null);
      setToastMessage(`Project "${project.name}" was deleted successfully.`);
      setTimeout(() => setToastMessage(null), 4000);
    } catch (err: unknown) {
      setDeleteError(err instanceof Error ? err.message : 'Failed to delete project');
    } finally {
      setIsDeleting(false);
    }
  };

  const filteredProjects = useMemo(() => {
    return projects.filter((proj) => {
      const matchesSearch =
        proj.name.toLowerCase().includes(searchQuery.toLowerCase()) ||
        (proj.prompt && proj.prompt.toLowerCase().includes(searchQuery.toLowerCase()));

      if (!matchesSearch) return false;

      if (activeTab === 'ready') return proj.status === 'ready';
      if (activeTab === 'draft') return proj.status === 'draft';
      return true;
    });
  }, [projects, searchQuery, activeTab]);

  const counts = useMemo(() => {
    const ready = projects.filter((p) => p.status === 'ready').length;
    const draft = projects.filter((p) => p.status === 'draft').length;
    return { all: projects.length, ready, draft };
  }, [projects]);

  const containerVariants = {
    hidden: { opacity: 0 },
    visible: {
      opacity: 1,
      transition: {
        staggerChildren: shouldReduceMotion ? 0 : 0.04,
      },
    },
  };

  const itemVariants = {
    hidden: shouldReduceMotion ? { opacity: 0 } : { opacity: 0, y: 6 },
    visible: { opacity: 1, y: 0, transition: { duration: 0.2, ease: [0.16, 1, 0.3, 1] } },
  };

  return (
    <div className="p-6 md:p-10 max-w-7xl mx-auto space-y-8 font-sans text-text">
      {/* Workspace Header Strip */}
      <div className="flex flex-col md:flex-row md:items-end justify-between pb-6 border-b border-border gap-6">
        <div>
          <div className="flex items-center gap-2.5 mb-2.5">
            <span className="text-[11px] font-mono font-medium tracking-wide uppercase px-2.5 py-0.5 rounded bg-surface border border-border text-forest">
              WORKSPACE CATALOG
            </span>
            <span className="text-xs text-text-muted">
              {projects.length} {projects.length === 1 ? 'project' : 'projects'} registered
            </span>
            {user && (
              <>
                <span className="text-border-bright">•</span>
                <span className="text-xs text-forest font-medium">Active Session</span>
              </>
            )}
          </div>
          <h1 className="text-2xl md:text-3xl font-bold text-text tracking-tight">
            Workspace Projects
          </h1>
          <p className="text-xs md:text-sm text-text-muted mt-1 max-w-2xl leading-relaxed">
            Manage your plain-language workflows and inspect verified full-stack applications.
          </p>
        </div>

        <motion.button
          whileHover={{ y: -1 }}
          whileTap={{ scale: 0.98 }}
          onClick={async () => {
            const token = useAuthStore.getState().token;
            try {
              const res = await fetch(`${API_BASE}/api/projects`, {
                method: 'POST',
                headers: {
                  'Content-Type': 'application/json',
                  ...(token ? { Authorization: `Bearer ${token}` } : {}),
                },
                body: JSON.stringify({
                  name: 'New Workflow Project',
                  prompt: 'Custom software workflow application',
                }),
              });
              if (res.ok) {
                const created: Project = await res.json();
                setCurrentProject(created);
                setActiveStep('describe');
                return;
              }
            } catch {
              // fallback below
            }
            const newProj: Project = {
              id: 'new-' + Date.now(),
              name: 'New Workflow Project',
              prompt: '',
              created_at: new Date().toISOString(),
              status: 'draft',
              current_step: 1,
            };
            setCurrentProject(newProj);
            setActiveStep('describe');
          }}
          className="inline-flex items-center gap-2 bg-forest hover:bg-forest-hover text-white px-4 py-2.5 rounded-lg text-xs md:text-sm font-semibold transition-all shadow-subtle active:scale-[0.98] focus-visible:ring-2 focus-visible:ring-forest/40"
        >
          <Plus className="w-4 h-4" />
          <span>New Workflow Project</span>
        </motion.button>
      </div>

      {/* Control Bar: Filters & Search */}
      <div className="flex flex-col sm:flex-row items-stretch sm:items-center justify-between gap-4">
        {/* Filter Tabs */}
        <div className="flex items-center gap-1.5 p-1 bg-surface-2 border border-border rounded-lg text-xs">
          <button
            type="button"
            onClick={() => setActiveTab('all')}
            className={`px-3 py-1.5 rounded-md font-medium transition-colors ${
              activeTab === 'all'
                ? 'bg-surface text-forest font-semibold shadow-subtle'
                : 'text-text-muted hover:text-text'
            }`}
          >
            All <span className="text-[10px] opacity-70 ml-1 font-mono">({counts.all})</span>
          </button>
          <button
            type="button"
            onClick={() => setActiveTab('ready')}
            className={`px-3 py-1.5 rounded-md font-medium transition-colors ${
              activeTab === 'ready'
                ? 'bg-surface text-forest font-semibold shadow-subtle'
                : 'text-text-muted hover:text-text'
            }`}
          >
            Ready <span className="text-[10px] opacity-70 ml-1 font-mono">({counts.ready})</span>
          </button>
          <button
            type="button"
            onClick={() => setActiveTab('draft')}
            className={`px-3 py-1.5 rounded-md font-medium transition-colors ${
              activeTab === 'draft'
                ? 'bg-surface text-forest font-semibold shadow-subtle'
                : 'text-text-muted hover:text-text'
            }`}
          >
            Drafts <span className="text-[10px] opacity-70 ml-1 font-mono">({counts.draft})</span>
          </button>
        </div>

        {/* Real-time Search Box */}
        <div className="relative w-full sm:w-72">
          <Search className="w-4 h-4 absolute left-3 top-1/2 -translate-y-1/2 text-text-dim" />
          <input
            type="text"
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            placeholder="Search projects or prompt..."
            className="w-full bg-surface border border-border text-xs rounded-lg pl-9 pr-3 py-2 text-text placeholder:text-text-dim focus:outline-none focus:border-forest focus:ring-1 focus:ring-forest transition-colors shadow-2xs"
          />
          {searchQuery && (
            <button
              onClick={() => setSearchQuery('')}
              className="absolute right-2.5 top-1/2 -translate-y-1/2 text-[10px] text-text-dim hover:text-text"
            >
              Clear
            </button>
          )}
        </div>
      </div>

      {/* Projects Grid / States */}
      {loading ? (
        <div className="py-24 text-center flex flex-col items-center justify-center gap-3">
          <div className="w-7 h-7 border-2 border-forest border-t-transparent rounded-full animate-spin" />
          <span className="text-xs font-medium text-text-muted">Loading workspace catalog...</span>
        </div>
      ) : filteredProjects.length === 0 ? (
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          className="p-12 border border-border bg-surface rounded-xl text-center space-y-3"
        >
          <FolderGit2 className="w-9 h-9 text-text-dim mx-auto" />
          <h3 className="text-sm font-semibold text-text">
            {searchQuery ? 'No matching projects found' : 'No projects in this category'}
          </h3>
          <p className="text-xs text-text-muted max-w-sm mx-auto">
            {searchQuery
              ? `No projects matched "${searchQuery}". Try a different keyword or clear your filter.`
              : 'Create a new workflow project to get started.'}
          </p>
          {searchQuery ? (
            <button
              type="button"
              onClick={() => setSearchQuery('')}
              className="inline-flex items-center gap-1.5 text-xs text-forest font-medium hover:underline pt-2"
            >
              Clear search filter
            </button>
          ) : (
            <button
              type="button"
              onClick={() => setActiveTab('all')}
              className="inline-flex items-center gap-1.5 text-xs text-forest font-medium hover:underline pt-2"
            >
              View all projects
            </button>
          )}
        </motion.div>
      ) : (
        <motion.div
          variants={containerVariants}
          initial="hidden"
          animate="visible"
          className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5"
        >
          {filteredProjects.map((proj, idx) => {
            const isReady = proj.status === 'ready' || proj.current_step >= 7;

            return (
              <motion.div
                key={proj.id}
                variants={itemVariants}
                whileHover={{ y: -2 }}
                whileTap={{ scale: 0.99 }}
                onClick={() => handleSelect(proj)}
                className="p-5 border border-border bg-surface hover:border-forest/60 hover:shadow-subtle cursor-pointer transition-all duration-150 rounded-xl flex flex-col justify-between group relative overflow-hidden"
              >
                {/* Top Header Row */}
                <div>
                  <div className="flex items-center justify-between gap-2 mb-3">
                    <span className="text-[11px] font-mono font-medium text-text-dim bg-surface-2 px-2 py-0.5 rounded border border-border-subtle">
                      #{String(idx + 1).padStart(2, '0')}
                    </span>

                    <div className="flex items-center gap-1.5">
                      <span
                        className={`text-[10px] font-semibold uppercase tracking-wider px-2.5 py-0.5 rounded-full border inline-flex items-center gap-1.5 ${
                          isReady
                            ? 'bg-emerald-500/10 border-emerald-500/25 text-emerald-800 dark:text-emerald-400'
                            : 'bg-amber-500/10 border-amber-500/25 text-amber-800 dark:text-amber-400'
                        }`}
                      >
                        <span
                          className={`w-1.5 h-1.5 rounded-full ${
                            isReady ? 'bg-emerald-600' : 'bg-amber-600'
                          }`}
                        />
                        <span>{proj.status}</span>
                      </span>

                      <button
                        type="button"
                        aria-label={`Delete ${proj.name}`}
                        title="Delete project"
                        onClick={(e) => {
                          e.stopPropagation();
                          setDeleteError(null);
                          setProjectToDelete(proj);
                        }}
                        className="p-1.5 rounded-md text-text-dim hover:text-rose-600 hover:bg-rose-500/10 opacity-60 group-hover:opacity-100 transition-all focus:opacity-100"
                      >
                        <Trash2 className="w-3.5 h-3.5" />
                      </button>
                    </div>
                  </div>

                  <h3 className="text-base font-bold text-text group-hover:text-forest transition-colors line-clamp-1">
                    {proj.name}
                  </h3>

                  <p className="text-xs text-text-muted mt-2 line-clamp-3 leading-relaxed">
                    {proj.prompt || 'No instruction prompt provided yet. Click to enter specifications.'}
                  </p>
                </div>

                {/* Bottom Metadata & Trigger Row */}
                <div className="mt-6 pt-3.5 border-t border-border/70 flex items-center justify-between text-xs text-text-muted">
                  <div className="flex items-center gap-2">
                    <span className="text-[11px] font-mono text-text-dim inline-flex items-center gap-1">
                      <Clock className="w-3 h-3" />
                      {new Date(proj.created_at).toLocaleDateString()}
                    </span>
                  </div>

                  <div className="flex items-center gap-1 text-forest font-semibold text-xs group-hover:translate-x-0.5 transition-transform">
                    <span>{isReady ? 'Inspect App' : 'Open Studio'}</span>
                    <ArrowRight className="w-3.5 h-3.5" />
                  </div>
                </div>
              </motion.div>
            );
          })}
        </motion.div>
      )}

      {/* Toast Notification */}
      {toastMessage && (
        <motion.div
          initial={{ opacity: 0, y: -10 }}
          animate={{ opacity: 1, y: 0 }}
          exit={{ opacity: 0 }}
          className="fixed bottom-6 right-6 z-50 bg-surface border border-emerald-500/40 text-emerald-800 dark:text-emerald-300 px-4 py-3 rounded-xl shadow-lg flex items-center gap-3 text-xs font-medium"
        >
          <CheckCircle className="w-4 h-4 text-emerald-600 shrink-0" />
          <span>{toastMessage}</span>
          <button
            type="button"
            onClick={() => setToastMessage(null)}
            className="ml-2 text-text-dim hover:text-text"
          >
            <X className="w-3.5 h-3.5" />
          </button>
        </motion.div>
      )}

      {/* Delete Confirmation Modal */}
      {projectToDelete && (
        <div
          role="dialog"
          aria-modal="true"
          aria-labelledby="delete-dialog-title"
          className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/60 backdrop-blur-xs"
          onClick={() => !isDeleting && setProjectToDelete(null)}
        >
          <motion.div
            initial={{ opacity: 0, scale: 0.95 }}
            animate={{ opacity: 1, scale: 1 }}
            exit={{ opacity: 0, scale: 0.95 }}
            transition={{ duration: 0.15 }}
            onClick={(e) => e.stopPropagation()}
            className="w-full max-w-md bg-surface border border-border rounded-2xl p-6 shadow-2xl space-y-5 text-text"
          >
            <div className="flex items-start gap-4">
              <div className="w-10 h-10 rounded-xl bg-rose-500/10 border border-rose-500/20 flex items-center justify-center text-rose-600 shrink-0">
                <Trash2 className="w-5 h-5" />
              </div>
              <div className="space-y-1">
                <h2 id="delete-dialog-title" className="text-base font-bold text-text">
                  Delete Project
                </h2>
                <p className="text-xs text-text-muted leading-relaxed">
                  Are you sure you want to permanently delete{' '}
                  <span className="font-semibold text-text">"{projectToDelete.name}"</span>?
                </p>
              </div>
            </div>

            <div className="bg-surface-2 border border-border-subtle rounded-xl p-3 text-[11px] text-text-muted leading-relaxed">
              This will remove the project along with its specification, domain understanding, compiled workflow nodes, test cases, and generated application artifacts. This action cannot be undone.
            </div>

            {deleteError && (
              <div className="bg-rose-500/10 border border-rose-500/30 text-rose-700 dark:text-rose-400 p-3 rounded-lg text-xs flex items-center gap-2">
                <AlertTriangle className="w-4 h-4 shrink-0" />
                <span>{deleteError}</span>
              </div>
            )}

            <div className="flex items-center justify-end gap-3 pt-2">
              <button
                type="button"
                disabled={isDeleting}
                onClick={() => setProjectToDelete(null)}
                className="px-4 py-2 rounded-xl text-xs font-semibold text-text-muted hover:text-text hover:bg-surface-2 transition-colors disabled:opacity-50"
              >
                Cancel
              </button>
              <button
                type="button"
                disabled={isDeleting}
                onClick={() => handleDelete(projectToDelete)}
                className="inline-flex items-center gap-2 px-4 py-2 rounded-xl text-xs font-semibold bg-rose-600 hover:bg-rose-700 active:scale-[0.98] text-white shadow-subtle transition-all disabled:opacity-50"
              >
                {isDeleting ? (
                  <>
                    <Loader2 className="w-3.5 h-3.5 animate-spin" />
                    <span>Deleting...</span>
                  </>
                ) : (
                  <>
                    <Trash2 className="w-3.5 h-3.5" />
                    <span>Delete Project</span>
                  </>
                )}
              </button>
            </div>
          </motion.div>
        </div>
      )}
    </div>
  );
};
