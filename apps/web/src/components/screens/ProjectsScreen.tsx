import React, { useEffect, useState } from 'react';
import { Plus, ArrowRight, Clock, FolderGit2 } from 'lucide-react';
import { motion, useReducedMotion } from 'framer-motion';
import { useProjectStore } from '../../stores/useProjectStore';
import { useAuthStore } from '../../stores/useAuthStore';
import { Project } from '../../types';
import { API_BASE } from '../../api/config';

export const ProjectsScreen: React.FC = () => {
  const { setCurrentProject, setActiveStep } = useProjectStore();
  const { token } = useAuthStore();
  const [projects, setProjects] = useState<Project[]>([]);
  const [loading, setLoading] = useState(true);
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
    setActiveStep('describe');
  };

  const containerVariants = {
    hidden: { opacity: 0 },
    visible: {
      opacity: 1,
      transition: {
        staggerChildren: shouldReduceMotion ? 0 : 0.05,
      },
    },
  };

  const itemVariants = {
    hidden: shouldReduceMotion ? { opacity: 0 } : { opacity: 0, y: 8 },
    visible: { opacity: 1, y: 0, transition: { duration: 0.18, ease: 'easeOut' } },
  };

  return (
    <div className="p-8 max-w-6xl mx-auto space-y-8 font-sans text-charcoal">
      <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between pb-6 border-b border-border gap-4">
        <div>
          <div className="flex items-center gap-2">
            <span className="text-xs font-semibold px-2.5 py-0.5 rounded-full bg-sage-soft text-forest">
              Workspaces
            </span>
            <span className="text-xs text-charcoal-muted">
              {projects.length} {projects.length === 1 ? 'project' : 'projects'}
            </span>
          </div>
          <h2 className="text-2xl font-bold text-charcoal mt-1.5 tracking-tight">
            Workspace Projects
          </h2>
          <p className="text-sm text-charcoal-muted mt-0.5">
            Manage your plain-language workflows and inspect built applications.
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
                  prompt: '',
                }),
              });
              if (res.ok) {
                const created: Project = await res.json();
                setCurrentProject(created);
                setActiveStep('describe');
                return;
              }
            } catch {
              // fallback to client-side project creation below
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
          className="flex items-center gap-2 bg-forest hover:bg-forest-hover text-ivory px-4 py-2.5 rounded-xl text-sm font-medium transition-all shadow-sm focus-visible:ring-2 focus-visible:ring-forest/30"
        >
          <Plus className="w-4 h-4" />
          <span>New Workflow Project</span>
        </motion.button>
      </div>

      {loading ? (
        <div className="text-sm text-charcoal-muted py-20 text-center flex flex-col items-center justify-center gap-3">
          <div className="w-6 h-6 border-2 border-forest border-t-transparent rounded-full animate-spin" />
          <span>Loading workspace catalog...</span>
        </div>
      ) : projects.length === 0 ? (
        <motion.div
          initial={{ opacity: 0, scale: 0.98 }}
          animate={{ opacity: 1, scale: 1 }}
          transition={{ duration: 0.2 }}
          className="p-12 border border-border bg-card rounded-2xl text-center space-y-4 shadow-sm"
        >
          <FolderGit2 className="w-10 h-10 text-sage mx-auto" />
          <h3 className="text-base font-semibold text-charcoal">No projects yet</h3>
          <p className="text-sm text-charcoal-muted max-w-md mx-auto">
            Get started by initializing your first workflow pipeline powered exclusively by Google Gemini.
          </p>
          <button
            onClick={() => {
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
            className="inline-flex items-center gap-2 bg-forest hover:bg-forest-hover text-ivory px-4 py-2 rounded-xl text-xs font-medium transition-all shadow-sm"
          >
            <Plus className="w-3.5 h-3.5" />
            <span>Create Your First Project</span>
          </button>
        </motion.div>
      ) : (
        <motion.div
          variants={containerVariants}
          initial="hidden"
          animate="visible"
          className="grid grid-cols-1 md:grid-cols-2 gap-5"
        >
          {projects.map((proj, idx) => (
            <motion.div
              key={proj.id}
              variants={itemVariants}
              whileHover={{ y: -2, boxShadow: '0 8px 24px rgba(23, 76, 60, 0.08)' }}
              whileTap={{ scale: 0.99 }}
              onClick={() => handleSelect(proj)}
              className="p-5 border border-border bg-card hover:border-forest/40 cursor-pointer transition-colors duration-150 rounded-2xl flex flex-col justify-between group"
            >
              <div>
                <div className="flex items-center justify-between mb-2">
                  <div className="flex items-center gap-2 min-w-0">
                    <span className="text-xs font-mono text-sage font-medium">#{String(idx + 1).padStart(2, '0')}</span>
                    <h3 className="text-sm font-semibold text-charcoal truncate">
                      {proj.name}
                    </h3>
                  </div>
                  <span className="text-[11px] font-medium capitalize bg-sage-soft text-forest px-2.5 py-0.5 rounded-full border border-sage-muted/40">
                    {proj.status}
                  </span>
                </div>
                <p className="text-xs text-charcoal-muted line-clamp-2 leading-relaxed mb-4">
                  {proj.prompt || 'No instruction prompt provided yet'}
                </p>
              </div>

              <div className="flex items-center justify-between pt-3.5 border-t border-border/60 text-xs text-charcoal-muted">
                <div className="flex items-center gap-1.5">
                  <Clock className="w-3.5 h-3.5 text-sage" />
                  <span>{new Date(proj.created_at).toLocaleDateString()}</span>
                </div>
                <div className="flex items-center gap-1 text-forest font-semibold group-hover:translate-x-1 transition-transform duration-150">
                  <span>Open Pipeline</span>
                  <ArrowRight className="w-3.5 h-3.5" />
                </div>
              </div>
            </motion.div>
          ))}
        </motion.div>
      )}
    </div>
  );
};
