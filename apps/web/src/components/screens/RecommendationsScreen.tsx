import React, { useState, useEffect, useMemo } from 'react';
import {
  Search,
  Lock,
  Info,
  ArrowRight,
  ChevronDown,
  ChevronRight,
  Check,
} from 'lucide-react';
import { useProjectStore } from '../../stores/useProjectStore';
import { FeatureItemModel, FeaturePatchResponseModel } from '../../types';
import { API_BASE } from '../../api/config';
import { authHeaders } from '../../stores/useAuthStore';
import { motion, AnimatePresence } from 'framer-motion';

const FALLBACK_CATALOG_FEATURES: FeatureItemModel[] = [
  {
    id: 'accounts.users',
    name: 'User accounts',
    summary: 'Sign in with email and password',
    category: 'Accounts & access',
    default_state: 'on',
    status: 'available',
    requires: [],
    conflicts: [],
    applies_to: [],
    capability: 'capability.accounts.users',
    source: 'catalog',
    enabled: true,
    locked: false,
  },
  {
    id: 'accounts.roles',
    name: 'Roles & permissions',
    summary: 'Control who can view, edit, or delete records',
    category: 'Accounts & access',
    default_state: 'on',
    status: 'available',
    requires: ['accounts.users'],
    conflicts: [],
    applies_to: [],
    capability: 'capability.accounts.roles',
    source: 'catalog',
    enabled: true,
    locked: false,
  },
  {
    id: 'data.csv_import',
    name: 'CSV & Excel import',
    summary: 'Bulk upload domain records from spreadsheet files',
    category: 'Data & storage',
    default_state: 'locked',
    status: 'available',
    requires: [],
    conflicts: [],
    applies_to: [],
    capability: 'capability.data.csv_import',
    source: 'core',
    enabled: true,
    locked: true,
  },
  {
    id: 'data.export',
    name: 'Data export',
    summary: 'Download records as CSV, JSON, or formatted reports',
    category: 'Data & storage',
    default_state: 'on',
    status: 'available',
    requires: [],
    conflicts: [],
    applies_to: [],
    capability: 'capability.data.export',
    source: 'catalog',
    enabled: true,
    locked: false,
  },
  {
    id: 'notifications.email',
    name: 'Email alerts',
    summary: 'Send instant notifications on critical workflow events',
    category: 'Notifications',
    default_state: 'on',
    status: 'available',
    requires: [],
    conflicts: [],
    applies_to: [],
    capability: 'capability.notifications.email',
    source: 'catalog',
    enabled: true,
    locked: false,
  },
  {
    id: 'analytics.dashboard',
    name: 'Metrics & charts',
    summary: 'Interactive visualization widgets and summary metrics',
    category: 'Analytics & reports',
    default_state: 'locked',
    status: 'available',
    requires: [],
    conflicts: [],
    applies_to: [],
    capability: 'capability.analytics.dashboard',
    source: 'core',
    enabled: true,
    locked: true,
  },
  {
    id: 'audit.logs',
    name: 'Audit logs',
    summary: 'Immutable record of every update and execution run',
    category: 'Compliance & audit',
    default_state: 'on',
    status: 'available',
    requires: [],
    conflicts: [],
    applies_to: [],
    capability: 'capability.audit.logs',
    source: 'catalog',
    enabled: true,
    locked: false,
  },
];

export const RecommendationsScreen: React.FC = () => {
  const { currentProject, setCurrentProject, setActiveStep, unlockStep, completeStep } = useProjectStore();

  const projectId = currentProject?.id || 'default-project';
  const [features, setFeatures] = useState<FeatureItemModel[]>(FALLBACK_CATALOG_FEATURES);
  const [isLoading, setIsLoading] = useState<boolean>(true);
  const [searchQuery, setSearchQuery] = useState<string>('');
  const [selectedCategory, setSelectedCategory] = useState<string>('All');
  const [activePopoverId, setActivePopoverId] = useState<string | null>(null);
  const [toastMessage, setToastMessage] = useState<string | null>(null);
  const [expandedCategories, setExpandedCategories] = useState<Record<string, boolean>>({
    'Accounts & access': true,
    'Data & storage': true,
  });

  // 1. Fetch features on mount
  useEffect(() => {
    let isMounted = true;
    async function loadFeatures() {
      setIsLoading(true);
      try {
        const res = await fetch(`${API_BASE}/api/projects/${projectId}/features`, {
          headers: authHeaders(),
        });
        if (res.ok) {
          const data: FeatureItemModel[] = await res.json();
          if (isMounted && data && data.length > 0) {
            setFeatures(data);
            const categories = Array.from(new Set(data.map((f) => f.category)));
            const initialExpanded: Record<string, boolean> = {};
            categories.forEach((cat, idx) => {
              initialExpanded[cat] = idx < 2;
            });
            setExpandedCategories(initialExpanded);
          }
        }
      } catch (err) {
        // Fall back gracefully to curated baseline features when offline or in test environments
        console.warn('Network offline or backend unreachable, using baseline features catalog.');
      } finally {
        if (isMounted) setIsLoading(false);
      }
    }

    loadFeatures();
    return () => {
      isMounted = false;
    };
  }, [projectId]);

  // Toast timer
  useEffect(() => {
    if (toastMessage) {
      const timer = setTimeout(() => setToastMessage(null), 3500);
      return () => clearTimeout(timer);
    }
  }, [toastMessage]);

  const categories = useMemo(() => {
    const set = new Set<string>();
    features.forEach((f) => set.add(f.category));
    return ['All', ...Array.from(set)];
  }, [features]);

  // Filter features based on search and category
  const filteredFeatures = useMemo(() => {
    return features.filter((f) => {
      const matchesSearch =
        searchQuery.trim() === '' ||
        f.name.toLowerCase().includes(searchQuery.toLowerCase()) ||
        f.summary.toLowerCase().includes(searchQuery.toLowerCase());
      const matchesCategory =
        selectedCategory === 'All' || f.category === selectedCategory;
      return matchesSearch && matchesCategory;
    });
  }, [features, searchQuery, selectedCategory]);

  // Toggle single feature via PATCH API with optimistic update
  const handleToggle = async (feature: FeatureItemModel) => {
    if (feature.locked || feature.status === 'planned') return;

    const targetEnabled = !feature.enabled;
    // Optimistic UI update: knob slides immediately to new position
    setFeatures((prev) =>
      prev.map((f) => (f.id === feature.id ? { ...f, enabled: targetEnabled } : f))
    );

    try {
      const res = await fetch(`${API_BASE}/api/projects/${projectId}/features`, {
        method: 'PATCH',
        headers: { 'Content-Type': 'application/json', ...authHeaders() },
        body: JSON.stringify({
          changes: [{ id: feature.id, enabled: targetEnabled }],
        }),
      });

      if (res.ok) {
        const patchRes: FeaturePatchResponseModel = await res.json();
        setFeatures((prev) =>
          prev.map((f) => {
            if (f.id === feature.id) return { ...f, enabled: targetEnabled };
            if (patchRes.auto_enabled?.includes(f.id)) return { ...f, enabled: true };
            if (patchRes.auto_disabled?.includes(f.id)) return { ...f, enabled: false };
            return f;
          })
        );

        if (patchRes.auto_enabled && patchRes.auto_enabled.length > 0) {
          const names = patchRes.auto_enabled
            .map((id) => features.find((x) => x.id === id)?.name || id)
            .join(', ');
          setToastMessage(`Also enabled required dependency: ${names}`);
        }
      }
    } catch (err) {
      console.error('Failed to patch feature toggle', err);
    }
  };

  // Group turn all on / all off with optimistic update
  const handleGroupToggle = async (category: string, enableAll: boolean) => {
    const targetItems = features.filter(
      (f) => f.category === category && !f.locked && f.status !== 'planned'
    );
    const changes = targetItems.map((f) => ({ id: f.id, enabled: enableAll }));

    // Optimistic UI update
    setFeatures((prev) =>
      prev.map((f) => {
        if (f.category === category && !f.locked && f.status !== 'planned') {
          return { ...f, enabled: enableAll };
        }
        return f;
      })
    );

    try {
      const res = await fetch(`${API_BASE}/api/projects/${projectId}/features`, {
        method: 'PATCH',
        headers: { 'Content-Type': 'application/json', ...authHeaders() },
        body: JSON.stringify({ changes }),
      });

      if (res.ok) {
        const patchRes: FeaturePatchResponseModel = await res.json();
        setFeatures((prev) =>
          prev.map((f) => {
            const ch = changes.find((c) => c.id === f.id);
            if (ch) return { ...f, enabled: ch.enabled };
            if (patchRes.auto_enabled?.includes(f.id)) return { ...f, enabled: true };
            if (patchRes.auto_disabled?.includes(f.id)) return { ...f, enabled: false };
            return f;
          })
        );
      }
    } catch (err) {
      console.error('Failed to group toggle', err);
    }
  };

  // Apply Presets (Minimal, Standard, Everything) with optimistic update
  const applyPreset = async (preset: 'minimal' | 'standard' | 'everything') => {
    const changes = features
      .filter((f) => !f.locked && f.status !== 'planned')
      .map((f) => {
        let enabled = false;
        if (preset === 'minimal') {
          enabled = f.default_state === 'locked';
        } else if (preset === 'standard') {
          enabled = f.default_state === 'locked' || f.default_state === 'on';
        } else if (preset === 'everything') {
          enabled = f.status === 'available';
        }
        return { id: f.id, enabled };
      });

    // Optimistic UI update
    setFeatures((prev) =>
      prev.map((f) => {
        const ch = changes.find((c) => c.id === f.id);
        return ch ? { ...f, enabled: ch.enabled } : f;
      })
    );

    try {
      const res = await fetch(`${API_BASE}/api/projects/${projectId}/features`, {
        method: 'PATCH',
        headers: { 'Content-Type': 'application/json', ...authHeaders() },
        body: JSON.stringify({ changes }),
      });

      if (res.ok) {
        const patchRes: FeaturePatchResponseModel = await res.json();
        setFeatures((prev) =>
          prev.map((f) => {
            const ch = changes.find((c) => c.id === f.id);
            if (ch) return { ...f, enabled: ch.enabled };
            if (patchRes.auto_enabled?.includes(f.id)) return { ...f, enabled: true };
            if (patchRes.auto_disabled?.includes(f.id)) return { ...f, enabled: false };
            return f;
          })
        );
        setToastMessage(`Applied ${preset.charAt(0).toUpperCase() + preset.slice(1)} preset`);
      }
    } catch (err) {
      console.error('Failed to apply preset', err);
    }
  };

  const toggleCategoryExpand = (cat: string) => {
    setExpandedCategories((prev) => ({ ...prev, [cat]: !prev[cat] }));
  };

  const groupedFeatures = useMemo(() => {
    const map: Record<string, FeatureItemModel[]> = {};
    filteredFeatures.forEach((f) => {
      if (!map[f.category]) map[f.category] = [];
      map[f.category].push(f);
    });
    return map;
  }, [filteredFeatures]);

  const enabledCount = useMemo(() => features.filter((f) => f.enabled).length, [features]);
  const totalCount = features.length;

  const handleContinue = () => {
    const enabledIds = features.filter((f) => f.enabled).map((f) => f.id);
    if (currentProject) {
      setCurrentProject({
        ...currentProject,
        features: enabledIds,
      });
    }
    completeStep('recommendations');
    unlockStep('specification');
    setActiveStep('specification');
  };

  return (
    <div className="flex-1 flex flex-col min-h-0 bg-[#F7F5EF] font-sans text-[#202A24]">
      {/* Toast Notification */}
      <AnimatePresence>
        {toastMessage && (
          <motion.div
            initial={{ opacity: 0, y: -20 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -20 }}
            className="fixed top-16 right-8 z-50 bg-[#FFFEFA] border border-[#CBD7CE] text-[#174C3C] px-4 py-2.5 rounded-lg text-xs font-semibold shadow-card flex items-center gap-2"
          >
            <Check className="w-4 h-4 text-[#287A50]" />
            <span>{toastMessage}</span>
          </motion.div>
        )}
      </AnimatePresence>

      {/* Header Banner */}
      <div className="p-6 border-b border-[#E3E5DD] bg-[#FFFEFA] flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4 shadow-subtle">
        <div>
          <div className="flex items-center gap-3">
            <h1 className="text-xl font-semibold text-[#202A24]">Choose your features</h1>
            <span className="text-xs bg-[#E4E8DF] text-[#174C3C] border border-[#CBD7CE] px-3 py-0.5 rounded-full font-medium">
              {enabledCount} of {totalCount} on
            </span>
          </div>
          <p className="text-xs text-[#68736B] mt-1">
            Turn switches on or off to tailor the exact capabilities built into your software.
          </p>
        </div>

        {/* Presets */}
        <div className="flex items-center gap-1.5 bg-[#F3F3EC] p-1 border border-[#E3E5DD] rounded-xl">
          <span className="text-xs text-[#68736B] px-2 font-medium">
            Presets:
          </span>
          <motion.button
            whileHover={{ y: -1 }}
            whileTap={{ scale: 0.97 }}
            onClick={() => applyPreset('minimal')}
            className="px-3 py-1 text-xs font-medium rounded-lg hover:bg-[#E4E8DF] text-[#202A24] transition-colors"
          >
            Minimal
          </motion.button>
          <motion.button
            whileHover={{ y: -1 }}
            whileTap={{ scale: 0.97 }}
            onClick={() => applyPreset('standard')}
            className="px-3 py-1 text-xs font-medium rounded-lg bg-[#174C3C] text-white shadow-sm transition-colors"
          >
            Standard
          </motion.button>
          <motion.button
            whileHover={{ y: -1 }}
            whileTap={{ scale: 0.97 }}
            onClick={() => applyPreset('everything')}
            className="px-3 py-1 text-xs font-medium rounded-lg hover:bg-[#E4E8DF] text-[#202A24] transition-colors"
          >
            Everything
          </motion.button>
        </div>
      </div>

      {/* Filter and Search Bar */}
      <div className="p-5 border-b border-[#E3E5DD] bg-[#F7F5EF] space-y-3">
        <div className="flex items-center gap-3">
          <div className="relative flex-1 max-w-md">
            <Search className="w-4 h-4 text-[#68736B] absolute left-3.5 top-1/2 -translate-y-1/2" />
            <input
              type="text"
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              placeholder="Search features (e.g. search, email, export)..."
              className="w-full bg-[#FFFEFA] border border-[#E3E5DD] focus:border-[#174C3C] rounded-lg pl-9 pr-3.5 py-2 text-xs text-[#202A24] placeholder-[#8E9991] outline-none transition-colors shadow-subtle"
            />
          </div>
        </div>

        {/* Category Filter Chips */}
        <div className="flex items-center gap-2 overflow-x-auto pb-1 custom-scroll text-xs">
          {categories.map((cat) => {
            const isSelected = selectedCategory === cat;
            return (
              <button
                key={cat}
                onClick={() => setSelectedCategory(cat)}
                className={`px-3.5 py-1 rounded-full whitespace-nowrap text-xs font-medium transition-all ${
                  isSelected
                    ? 'bg-[#174C3C] text-white font-medium shadow-subtle'
                    : 'bg-[#FFFEFA] border border-[#E3E5DD] text-[#68736B] hover:border-[#CBD0C4] hover:text-[#202A24]'
                }`}
              >
                {cat}
              </button>
            );
          })}
        </div>
      </div>

      {/* Main Feature List */}
      <div className="flex-1 overflow-y-auto p-6 space-y-4 custom-scroll max-w-6xl mx-auto w-full">
        {isLoading ? (
          <div className="p-12 text-center text-xs text-[#68736B]">
            Loading feature catalog...
          </div>
        ) : Object.keys(groupedFeatures).length === 0 ? (
          <div className="p-12 text-center bg-[#FFFEFA] border border-[#E3E5DD] rounded-xl text-xs text-[#68736B]">
            No features found matching "{searchQuery}".
          </div>
        ) : (
          Object.entries(groupedFeatures).map(([category, items]) => {
            const isExpanded = expandedCategories[category] ?? true;
            const categoryEnabledCount = items.filter((x) => x.enabled).length;

            return (
              <div
                key={category}
                className="bg-[#FFFEFA] border border-[#E3E5DD] rounded-xl overflow-hidden shadow-card transition-all"
              >
                {/* Category Header */}
                <div className="px-5 py-3.5 bg-[#F3F3EC] border-b border-[#E3E5DD] flex items-center justify-between">
                  <button
                    onClick={() => toggleCategoryExpand(category)}
                    className="flex items-center gap-2 text-left font-semibold text-xs text-[#202A24] hover:text-[#174C3C] transition-colors"
                  >
                    {isExpanded ? (
                      <ChevronDown className="w-4 h-4 text-[#68736B]" />
                    ) : (
                      <ChevronRight className="w-4 h-4 text-[#68736B]" />
                    )}
                    <span>{category}</span>
                    <span className="text-[11px] font-normal text-[#68736B]">
                      ({categoryEnabledCount}/{items.length} active)
                    </span>
                  </button>

                  <div className="flex items-center gap-2 text-xs">
                    <button
                      onClick={() => handleGroupToggle(category, true)}
                      className="text-xs text-[#174C3C] hover:underline px-1.5 py-0.5 font-medium transition-colors"
                    >
                      Turn all on
                    </button>
                    <span className="text-[#CBD0C4]">•</span>
                    <button
                      onClick={() => handleGroupToggle(category, false)}
                      className="text-xs text-[#68736B] hover:text-[#202A24] px-1.5 py-0.5 font-medium transition-colors"
                    >
                      Turn all off
                    </button>
                  </div>
                </div>

                {/* Collapsible Feature Rows */}
                {isExpanded && (
                  <div className="divide-y divide-[#E3E5DD]">
                    {items.map((feature) => {
                      const isPlanned = feature.status === 'planned';
                      const isNeedsSetup = feature.status === 'needs_setup';

                      return (
                        <div
                          key={feature.id}
                          className="px-5 py-3.5 flex items-center justify-between gap-4 hover:bg-[#F3F3EC] transition-colors"
                        >
                          <div className="flex items-center gap-4 min-w-0 flex-1">
                            {/* Accessible Toggle Switch (role='switch') */}
                            <button
                              type="button"
                              role="switch"
                              aria-checked={feature.enabled}
                              aria-label={feature.name}
                              disabled={feature.locked || isPlanned}
                              onClick={() => handleToggle(feature)}
                              className={`relative inline-flex h-6 w-11 shrink-0 cursor-pointer rounded-full border-2 border-transparent transition-colors duration-200 ease-in-out focus:outline-none focus:ring-2 focus:ring-[#76B69A] focus:ring-offset-2 focus:ring-offset-[#FFFEFA] ${
                                feature.enabled ? 'bg-[#174C3C]' : 'bg-[#CBD0C4]'
                              } ${
                                feature.locked || isPlanned
                                  ? 'cursor-not-allowed opacity-50'
                                  : ''
                              }`}
                            >
                              <span
                                className={`pointer-events-none inline-block h-5 w-5 transform rounded-full bg-white shadow-md transition-transform duration-200 ease-in-out ${
                                  feature.enabled ? 'translate-x-5' : 'translate-x-0'
                                }`}
                              />
                            </button>

                            {/* Name & Short Description */}
                            <div className="flex flex-col sm:flex-row sm:items-center gap-1 sm:gap-3 min-w-0">
                              <span
                                className={`text-xs font-semibold truncate ${
                                  feature.enabled ? 'text-[#202A24]' : 'text-[#68736B]'
                                }`}
                              >
                                {feature.name}
                              </span>
                              <span className="hidden sm:inline text-[#CBD0C4] text-xs">
                                —
                              </span>
                              <span className="text-xs text-[#68736B] truncate">
                                {feature.summary}
                              </span>
                            </div>
                          </div>

                          {/* Status and Info Popover Trigger */}
                          <div className="flex items-center gap-2.5 shrink-0">
                            {feature.locked ? (
                              <span
                                title="Required core capability"
                                className="inline-flex items-center gap-1 text-[11px] text-[#174C3C] bg-[#E4E8DF] border border-[#CBD7CE] px-2.5 py-0.5 rounded-full font-medium"
                              >
                                <Lock className="w-3 h-3 text-[#174C3C]" />
                                <span>Required</span>
                              </span>
                            ) : isPlanned ? (
                              <span className="text-[11px] bg-[#F3F3EC] text-[#8E9991] border border-[#E3E5DD] px-2.5 py-0.5 rounded-full">
                                Coming soon
                              </span>
                            ) : isNeedsSetup ? (
                              <span className="text-[11px] bg-[#FEF7EC] text-[#B7791F] border border-[#F3CA8A] px-2.5 py-0.5 rounded-full font-medium">
                                Needs setup
                              </span>
                            ) : null}

                            {/* Info Popover Button */}
                            <div className="relative">
                              <button
                                type="button"
                                aria-label="Feature details"
                                onClick={() =>
                                  setActivePopoverId(
                                    activePopoverId === feature.id ? null : feature.id
                                  )
                                }
                                className="p-1 text-[#8E9991] hover:text-[#174C3C] hover:bg-[#E4E8DF] rounded-full transition-colors"
                              >
                                <Info className="w-4 h-4" />
                              </button>

                              <AnimatePresence>
                                {activePopoverId === feature.id && (
                                  <motion.div
                                    initial={{ opacity: 0, scale: 0.96, y: -4 }}
                                    animate={{ opacity: 1, scale: 1, y: 0 }}
                                    exit={{ opacity: 0, scale: 0.96, y: -4 }}
                                    transition={{ duration: 0.14, ease: 'easeOut' }}
                                    className="absolute right-0 top-8 z-30 w-72 p-4 bg-[#FFFEFA] border border-[#E3E5DD] rounded-xl shadow-xl text-xs space-y-2 select-text"
                                  >
                                    <div className="font-semibold text-[#202A24] pb-1.5 border-b border-[#ECEEE7]">
                                      {feature.name}
                                    </div>
                                    <p className="text-[#68736B] leading-relaxed text-xs">
                                      {feature.summary}
                                    </p>
                                    {feature.requires.length > 0 && (
                                      <div className="pt-1 text-xs">
                                        <span className="text-[#68736B] font-medium">Needs: </span>
                                        <span className="text-[#174C3C] font-semibold">
                                          {feature.requires.join(', ')}
                                        </span>
                                      </div>
                                    )}
                                    {feature.setup_note && (
                                      <div className="pt-1 text-xs text-[#B7791F]">
                                        <span className="font-semibold">Setup: </span>
                                        <span>{feature.setup_note}</span>
                                      </div>
                                    )}
                                  </motion.div>
                                )}
                              </AnimatePresence>
                            </div>
                          </div>
                        </div>
                      );
                    })}
                  </div>
                )}
              </div>
            );
          })
        )}
      </div>

      {/* Sticky Bottom Bar */}
      <div className="p-4 border-t border-[#E3E5DD] bg-[#FFFEFA] flex items-center justify-between shadow-card">
        <div className="flex items-center gap-2">
          <span className="text-xs font-semibold text-[#202A24]">
            {enabledCount} of {totalCount} features selected
          </span>
          <span className="text-xs text-[#68736B]">• Auto-saved per project</span>
        </div>

        <motion.button
          onClick={handleContinue}
          whileHover={{ scale: 1.02 }}
          whileTap={{ scale: 0.98 }}
          className="flex items-center gap-2 bg-[#174C3C] hover:bg-[#103A2D] text-white px-7 py-2.5 rounded-lg text-xs font-semibold uppercase tracking-wider transition-all shadow-subtle hover:shadow-card cursor-pointer"
        >
          <span>Continue</span>
          <ArrowRight className="w-4 h-4 text-[#E4E8DF]" />
        </motion.button>
      </div>
    </div>
  );
};
