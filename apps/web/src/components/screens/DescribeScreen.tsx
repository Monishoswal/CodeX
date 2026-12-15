import React, { useEffect, useRef, useState } from 'react';
import {
  UploadCloud,
  ArrowRight,
  FileText,
  Cpu,
  AlertCircle,
  Loader2,
  X,
  Keyboard,
  ShieldCheck,
  Terminal,
  Image as ImageIcon,
  Check,
  Key,
  Sparkles,
} from 'lucide-react';
import { useProjectStore } from '../../stores/useProjectStore';
import { useAuthStore } from '../../stores/useAuthStore';
import { API_BASE } from '../../api/config';
import { motion } from 'framer-motion';

export const DescribeScreen: React.FC = () => {
  const authToken = useAuthStore((state) => state.token);
  const {
    promptInput,
    setPromptInput,
    setSampleFileName,
    isCompiling,
    compilationError,
    interpretPrompt,
    setActiveStep,
    currentProject,
    attachedFiles,
    addAttachedFile,
    removeAttachedFile,
    selectedProvider,
    setSelectedProvider,
    verifyServerSession,
  } = useProjectStore();

  const providerDisplayName =
    selectedProvider === 'groq'
      ? 'Groq'
      : selectedProvider === 'openai'
      ? 'OpenAI'
      : 'Google Gemini';
  const providerShortName =
    selectedProvider === 'groq'
      ? 'Groq'
      : selectedProvider === 'openai'
      ? 'OpenAI'
      : 'Gemini';

  const fileInputRef = useRef<HTMLInputElement>(null);
  const [isUploading, setIsUploading] = useState(false);
  const [uploadError, setUploadError] = useState<string | null>(null);
  const [attachmentType, setAttachmentType] = useState<'sample_data' | 'migration' | 'screenshot'>('sample_data');

  // AI Provider & Key states
  const [providerStatus, setProviderStatus] = useState<{
    has_api_key: boolean;
    masked_key?: string | null;
    model?: string;
    has_openai_key: boolean;
    masked_openai_key?: string | null;
    openai_model?: string;
    has_groq_key?: boolean;
    masked_groq_key?: string | null;
    groq_model?: string;
    server_instance_id?: string;
  }>({
    has_api_key: false,
    model: 'gemini-3.1-flash-lite',
    has_openai_key: false,
    openai_model: 'gpt-4o-mini',
    has_groq_key: false,
    groq_model: 'llama-3.3-70b-versatile',
  });
  const [showKeyInput, setShowKeyInput] = useState(false);
  const [activeKeyTab, setActiveKeyTab] = useState<'gemini' | 'openai' | 'groq'>('gemini');
  const [customKey, setCustomKey] = useState('');
  const [savingKey, setSavingKey] = useState(false);
  const [keySaveMessage, setKeySaveMessage] = useState<string | null>(null);

  useEffect(() => {
    fetch(`${API_BASE}/api/compiler/status`)
      .then((res) => (res.ok ? res.json() : null))
      .then((data) => {
        if (data) {
          setProviderStatus(data);
          if (data.server_instance_id) {
            verifyServerSession(data.server_instance_id);
          }
        }
      })
      .catch(() => {
        // ignore network error
      });
  }, [verifyServerSession]);


  const handleSaveKey = async () => {
    if (!customKey.trim() || savingKey) return;
    setSavingKey(true);
    setKeySaveMessage(null);
    try {
      const res = await fetch(`${API_BASE}/api/compiler/key`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          ...(authToken ? { Authorization: `Bearer ${authToken}` } : {}),
        },
        body: JSON.stringify({
          api_key: customKey.trim(),
          provider: activeKeyTab,
        }),
      });
      if (res.ok) {
        const data = await res.json();
        if (activeKeyTab === 'openai') {
          setProviderStatus((prev) => ({
            ...prev,
            has_openai_key: true,
            masked_openai_key: data.masked_key,
            openai_model: data.model,
          }));
          setKeySaveMessage('OpenAI API Key configured successfully!');
        } else if (activeKeyTab === 'groq') {
          setProviderStatus((prev) => ({
            ...prev,
            has_groq_key: true,
            masked_groq_key: data.masked_key,
            groq_model: data.model,
          }));
          setKeySaveMessage('Groq API Key configured successfully!');
        } else {
          setProviderStatus((prev) => ({
            ...prev,
            has_api_key: true,
            masked_key: data.masked_key,
            model: data.model,
          }));
          setKeySaveMessage('Google Gemini API Key configured successfully!');
        }
        setCustomKey('');
        setTimeout(() => setShowKeyInput(false), 1600);
      } else {
        const err = await res.json().catch(() => ({ detail: 'Failed to update key' }));
        setKeySaveMessage(`Error: ${err.detail || 'Key must be at least 10 characters'}`);
      }
    } catch {
      setKeySaveMessage('Error updating key. Please verify server connection.');
    } finally {
      setSavingKey(false);
    }
  };

  const handleFileUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const files = e.target.files;
    if (!files || files.length === 0) return;
    const file = files[0];
    const projId = currentProject?.id || 'default-project';

    setIsUploading(true);
    setUploadError(null);

    try {
      const formData = new FormData();
      formData.append('file', file);
      formData.append('attachment_type', attachmentType);

      const res = await fetch(`${API_BASE}/api/projects/${projId}/attachments`, {
        method: 'POST',
        headers: authToken ? { Authorization: `Bearer ${authToken}` } : {},
        body: formData,
      });

      if (!res.ok) {
        const err = await res.json().catch(() => ({ detail: 'Upload failed' }));
        throw new Error(err.detail || 'Upload failed');
      }

      const data = await res.json();
      setSampleFileName(file.name);
      addAttachedFile({ id: data.id || `file-${Date.now()}`, name: data.filename || file.name, type: data.attachment_type || attachmentType });
    } catch (err: unknown) {
      const msg = err instanceof Error ? err.message : 'Upload failed';
      setUploadError(msg);
      setSampleFileName(file.name);
      addAttachedFile({ id: `file-${Date.now()}`, name: file.name, type: attachmentType });
    } finally {
      setIsUploading(false);
      if (fileInputRef.current) fileInputRef.current.value = '';
    }
  };

  const handleAnalyze = async () => {
    if (!promptInput.trim() || isCompiling) return;
    await interpretPrompt();
    if (useProjectStore.getState().productUnderstanding) {
      setActiveStep('understanding');
    }
  };

  const handleKeyDown = (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
    if ((e.ctrlKey || e.metaKey) && e.key === 'Enter') {
      e.preventDefault();
      handleAnalyze();
    }
  };

  return (
    <div className="p-8 max-w-7xl mx-auto space-y-6 font-sans text-[#202A24]">
      {/* Stage Banner */}
      <div className="bg-[#FFFEFA] border border-[#E3E5DD] rounded-xl p-6 shadow-card flex flex-col md:flex-row items-start md:items-center justify-between gap-4">
        <div>
          <div className="flex items-center gap-2">
            <span className="text-[11px] font-semibold uppercase tracking-wider bg-[#E4E8DF] text-[#174C3C] px-2.5 py-0.5 rounded-full">
              Stage 01 • Intent
            </span>
            <span className="text-xs text-[#68736B]">• Plain-English Input</span>
          </div>
          <h2 className="text-xl font-semibold text-[#202A24] mt-2">
            Describe what you want to build
          </h2>
          <p className="text-sm text-[#68736B] mt-1 max-w-2xl leading-relaxed">
            Tell Codex what your software should do in simple language. {providerDisplayName} decomposes your instruction into a strictly typed logic workflow and scaffolds a full-stack app.
          </p>
        </div>

        <div className="flex items-center gap-2 shrink-0">
          <div className="flex items-center gap-2 text-xs bg-[#E4E8DF] border border-[#CBD7CE] px-3.5 py-1.5 rounded-lg text-[#174C3C] font-medium">
            <ShieldCheck className="w-4 h-4 text-[#287A50]" />
            <span>Verified AI Runtime</span>
          </div>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Left 2 columns: Text area & sample upload */}
        <div className="lg:col-span-2 space-y-5">
          {/* AI Model Provider & Engine Selection Panel */}
          <div className="bg-[#FFFEFA] border border-[#E3E5DD] rounded-xl p-5 shadow-card space-y-4">
            <div className="flex items-center justify-between pb-2.5 border-b border-[#ECEEE7]">
              <div className="flex items-center gap-2">
                <Cpu className="w-4 h-4 text-[#174C3C]" />
                <span className="text-xs font-semibold text-[#202A24]">AI Compiler Engine</span>
              </div>
              <span className="text-[11px] text-[#68736B] flex items-center gap-1 font-mono">
                <Sparkles className="w-3.5 h-3.5 text-[#174C3C]" />
                <span>
                  Active:{' '}
                  {selectedProvider === 'openai'
                    ? 'OpenAI GPT-4o-mini'
                    : selectedProvider === 'groq'
                    ? 'Groq Llama-3.3-70B'
                    : 'Google Gemini 3.1 Flash Lite'}
                </span>
              </span>
            </div>

            {/* Provider Selector Cards (3 Columns) */}
            <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
              {/* Google Gemini Card */}
              <div
                onClick={() => setSelectedProvider('gemini')}
                className={`p-3.5 rounded-xl border cursor-pointer transition-all ${
                  selectedProvider === 'gemini'
                    ? 'border-2 border-[#174C3C] bg-[#F4F7F4] shadow-sm'
                    : 'border-[#E3E5DD] bg-[#FAF8F5] hover:border-[#174C3C]/50'
                }`}
              >
                <div className="flex items-center justify-between">
                  <div className="flex items-center gap-2">
                    <div className="w-7 h-7 rounded-lg bg-[#E4E8DF] flex items-center justify-center text-[#174C3C] font-bold text-xs">
                      G
                    </div>
                    <div>
                      <div className="flex items-center gap-1.5">
                        <span className="text-xs font-semibold text-[#202A24]">Gemini</span>
                        {selectedProvider === 'gemini' && (
                          <span className="text-[9px] bg-[#174C3C] text-white px-1.5 py-0.2 rounded font-medium">
                            ACTIVE
                          </span>
                        )}
                      </div>
                      <span className="text-[10px] text-[#68736B] font-mono">3.1-flash-lite</span>
                    </div>
                  </div>
                  {providerStatus.has_api_key ? (
                    <span className="inline-flex items-center gap-1 px-1.5 py-0.5 rounded-full text-[9px] font-medium bg-[#E4E8DF] text-[#174C3C] border border-[#CBD7CE]">
                      <Check className="w-2.5 h-2.5 text-[#287A50]" />
                      <span>Ready</span>
                    </span>
                  ) : (
                    <span className="inline-flex items-center gap-1 px-1.5 py-0.5 rounded-full text-[9px] font-medium bg-[#FDF2F2] text-[#B84242] border border-[#E8A4A4]">
                      <AlertCircle className="w-2.5 h-2.5 text-[#B84242]" />
                      <span>Key</span>
                    </span>
                  )}
                </div>
                <p className="text-[10px] text-[#68736B] mt-2 leading-relaxed">
                  Google DeepMind reasoning engine. High speed, structured AST synthesis.
                </p>
              </div>

              {/* Groq Card */}
              <div
                onClick={() => setSelectedProvider('groq')}
                className={`p-3.5 rounded-xl border cursor-pointer transition-all ${
                  selectedProvider === 'groq'
                    ? 'border-2 border-[#174C3C] bg-[#F4F7F4] shadow-sm'
                    : 'border-[#E3E5DD] bg-[#FAF8F5] hover:border-[#174C3C]/50'
                }`}
              >
                <div className="flex items-center justify-between">
                  <div className="flex items-center gap-2">
                    <div className="w-7 h-7 rounded-lg bg-[#F4EDE4] flex items-center justify-center text-[#B24C16] font-bold text-xs">
                      ⚡
                    </div>
                    <div>
                      <div className="flex items-center gap-1.5">
                        <span className="text-xs font-semibold text-[#202A24]">Groq</span>
                        {selectedProvider === 'groq' && (
                          <span className="text-[9px] bg-[#174C3C] text-white px-1.5 py-0.2 rounded font-medium">
                            ACTIVE
                          </span>
                        )}
                      </div>
                      <span className="text-[10px] text-[#68736B] font-mono">llama-3.3-70b</span>
                    </div>
                  </div>
                  {providerStatus.has_groq_key ? (
                    <span className="inline-flex items-center gap-1 px-1.5 py-0.5 rounded-full text-[9px] font-medium bg-[#E4E8DF] text-[#174C3C] border border-[#CBD7CE]">
                      <Check className="w-2.5 h-2.5 text-[#287A50]" />
                      <span>Ready</span>
                    </span>
                  ) : (
                    <span className="inline-flex items-center gap-1 px-1.5 py-0.5 rounded-full text-[9px] font-medium bg-[#FDF2F2] text-[#B84242] border border-[#E8A4A4]">
                      <AlertCircle className="w-2.5 h-2.5 text-[#B84242]" />
                      <span>Key</span>
                    </span>
                  )}
                </div>
                <p className="text-[10px] text-[#68736B] mt-2 leading-relaxed">
                  Ultra-fast LPU engine. Extremely low latency code & schema compilation.
                </p>
              </div>

              {/* OpenAI Card */}
              <div
                onClick={() => setSelectedProvider('openai')}
                className={`p-3.5 rounded-xl border cursor-pointer transition-all ${
                  selectedProvider === 'openai'
                    ? 'border-2 border-[#174C3C] bg-[#F4F7F4] shadow-sm'
                    : 'border-[#E3E5DD] bg-[#FAF8F5] hover:border-[#174C3C]/50'
                }`}
              >
                <div className="flex items-center justify-between">
                  <div className="flex items-center gap-2">
                    <div className="w-7 h-7 rounded-lg bg-[#E4E8DF] flex items-center justify-center text-[#174C3C] font-bold text-xs">
                      AI
                    </div>
                    <div>
                      <div className="flex items-center gap-1.5">
                        <span className="text-xs font-semibold text-[#202A24]">OpenAI</span>
                        {selectedProvider === 'openai' && (
                          <span className="text-[9px] bg-[#174C3C] text-white px-1.5 py-0.2 rounded font-medium">
                            ACTIVE
                          </span>
                        )}
                      </div>
                      <span className="text-[10px] text-[#68736B] font-mono">gpt-4o-mini</span>
                    </div>
                  </div>
                  {providerStatus.has_openai_key ? (
                    <span className="inline-flex items-center gap-1 px-1.5 py-0.5 rounded-full text-[9px] font-medium bg-[#E4E8DF] text-[#174C3C] border border-[#CBD7CE]">
                      <Check className="w-2.5 h-2.5 text-[#287A50]" />
                      <span>Ready</span>
                    </span>
                  ) : (
                    <span className="inline-flex items-center gap-1 px-1.5 py-0.5 rounded-full text-[9px] font-medium bg-[#FDF2F2] text-[#B84242] border border-[#E8A4A4]">
                      <AlertCircle className="w-2.5 h-2.5 text-[#B84242]" />
                      <span>Key</span>
                    </span>
                  )}
                </div>
                <p className="text-[10px] text-[#68736B] mt-2 leading-relaxed">
                  OpenAI reasoning models for structured workflows & components.
                </p>
              </div>
            </div>

            {/* Key Config Button Bar */}
            <div className="flex items-center justify-between pt-2 border-t border-[#ECEEE7] text-xs">
              <div className="text-[11px] text-[#68736B]">
                <span>Pipeline compiling via </span>
                <strong className="text-[#202A24]">
                  {selectedProvider === 'openai'
                    ? 'OpenAI GPT-4o-mini'
                    : selectedProvider === 'groq'
                    ? 'Groq Llama-3.3-70B'
                    : 'Google Gemini 3.1 Flash Lite'}
                </strong>
              </div>
              <button
                type="button"
                onClick={() => {
                  setActiveKeyTab(selectedProvider);
                  setShowKeyInput(!showKeyInput);
                }}
                className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg border border-[#E3E5DD] bg-white hover:border-[#174C3C] text-xs font-medium text-[#174C3C] transition-all shadow-xs shrink-0"
              >
                <Key className="w-3.5 h-3.5" />
                <span>{showKeyInput ? 'Close Settings' : 'Configure API Keys'}</span>
              </button>
            </div>

            {/* Key Input Form Drawer */}
            {showKeyInput && (
              <motion.div
                initial={{ opacity: 0, y: -6 }}
                animate={{ opacity: 1, y: 0 }}
                className="p-4 bg-white border border-[#CBD7CE] rounded-xl space-y-3.5"
              >
                {/* Tabs to select which key to manage */}
                <div className="flex items-center gap-2 border-b border-[#ECEEE7] pb-2 text-xs">
                  <button
                    type="button"
                    onClick={() => {
                      setActiveKeyTab('gemini');
                      setKeySaveMessage(null);
                    }}
                    className={`px-3 py-1 rounded-lg font-medium transition-colors ${
                      activeKeyTab === 'gemini'
                        ? 'bg-[#174C3C] text-white'
                        : 'text-[#68736B] hover:text-[#202A24] bg-[#F7F5EF]'
                    }`}
                  >
                    Google Gemini
                  </button>
                  <button
                    type="button"
                    onClick={() => {
                      setActiveKeyTab('groq');
                      setKeySaveMessage(null);
                    }}
                    className={`px-3 py-1 rounded-lg font-medium transition-colors ${
                      activeKeyTab === 'groq'
                        ? 'bg-[#174C3C] text-white'
                        : 'text-[#68736B] hover:text-[#202A24] bg-[#F7F5EF]'
                    }`}
                  >
                    Groq Key
                  </button>
                  <button
                    type="button"
                    onClick={() => {
                      setActiveKeyTab('openai');
                      setKeySaveMessage(null);
                    }}
                    className={`px-3 py-1 rounded-lg font-medium transition-colors ${
                      activeKeyTab === 'openai'
                        ? 'bg-[#174C3C] text-white'
                        : 'text-[#68736B] hover:text-[#202A24] bg-[#F7F5EF]'
                    }`}
                  >
                    OpenAI Key
                  </button>
                </div>

                <div className="flex items-center justify-between text-xs">
                  <span className="font-semibold text-[#202A24]">
                    {activeKeyTab === 'openai'
                      ? 'Enter OpenAI API Key'
                      : activeKeyTab === 'groq'
                      ? 'Enter Groq API Key'
                      : 'Enter Google Gemini API Key'}
                  </span>
                  {activeKeyTab === 'openai' ? (
                    <a
                      href="https://platform.openai.com/api-keys"
                      target="_blank"
                      rel="noopener noreferrer"
                      className="text-[#174C3C] underline hover:text-[#103A2D]"
                    >
                      Get an OpenAI Key &rarr;
                    </a>
                  ) : activeKeyTab === 'groq' ? (
                    <a
                      href="https://console.groq.com/keys"
                      target="_blank"
                      rel="noopener noreferrer"
                      className="text-[#174C3C] underline hover:text-[#103A2D]"
                    >
                      Get a Groq Key &rarr;
                    </a>
                  ) : (
                    <a
                      href="https://aistudio.google.com/app/apikey"
                      target="_blank"
                      rel="noopener noreferrer"
                      className="text-[#174C3C] underline hover:text-[#103A2D]"
                    >
                      Get a Gemini Key &rarr;
                    </a>
                  )}
                </div>

                <div className="flex items-center gap-2">
                  <input
                    type="password"
                    value={customKey}
                    onChange={(e) => setCustomKey(e.target.value)}
                    placeholder={
                      activeKeyTab === 'openai'
                        ? 'sk-proj-...'
                        : activeKeyTab === 'groq'
                        ? 'gsk_...'
                        : 'AIzaSy...'
                    }
                    className="flex-1 px-3 py-2 border border-[#E3E5DD] rounded-lg text-xs font-mono bg-[#F7F5EF] focus:bg-white focus:border-[#174C3C] outline-none"
                  />
                  <button
                    type="button"
                    onClick={handleSaveKey}
                    disabled={!customKey.trim() || savingKey}
                    className="px-4 py-2 bg-[#174C3C] hover:bg-[#103A2D] disabled:opacity-40 text-white rounded-lg text-xs font-medium transition-all"
                  >
                    {savingKey ? 'Saving...' : 'Save & Set'}
                  </button>
                </div>
                {keySaveMessage && (
                  <p className="text-[11px] text-[#174C3C] font-medium">{keySaveMessage}</p>
                )}
              </motion.div>
            )}
          </div>

          {/* Prompt Terminal Textarea */}
          <div className="bg-[#FFFEFA] border border-[#E3E5DD] rounded-xl p-5 shadow-card space-y-3">
            <div className="flex items-center justify-between pb-2 border-b border-[#ECEEE7]">
              <label className="text-xs font-semibold text-[#202A24] flex items-center gap-2">
                <Terminal className="w-4 h-4 text-[#174C3C]" />
                <span>Instruction Prompt</span>
              </label>
              {promptInput.length > 0 && (
                <button
                  onClick={() => setPromptInput('')}
                  className="text-xs text-[#68736B] hover:text-[#202A24] flex items-center gap-1 transition-colors"
                >
                  <X className="w-3.5 h-3.5" />
                  <span>Clear</span>
                </button>
              )}
            </div>

            <textarea
              rows={6}
              value={promptInput}
              onChange={(e) => setPromptInput(e.target.value)}
              onKeyDown={handleKeyDown}
              placeholder="Describe the software, workflow, data pipeline, or logic you want to build in plain English..."
              className="w-full p-4 border border-[#E3E5DD] bg-[#F3F3EC] rounded-lg text-sm text-[#202A24] placeholder-[#8E9991] focus:border-[#174C3C] focus:bg-[#FFFEFA] transition-all font-sans resize-none leading-relaxed outline-none"
            />

            <div className="flex items-center justify-between text-xs text-[#68736B] pt-1">
              <span className="font-mono text-xs text-[#8E9991]">
                {promptInput.length} characters
              </span>
              <span className="flex items-center gap-1.5 text-xs text-[#68736B]">
                <Keyboard className="w-3.5 h-3.5 text-[#68736B]" />
                <span>Press <kbd className="bg-[#E4E8DF] border border-[#CBD7CE] rounded px-1.5 py-0.5 text-[#202A24] font-mono text-[11px]">Ctrl + Enter</kbd> to compile</span>
              </span>
            </div>
          </div>

          {/* Real Multi-Type File Attachment (Data, Migration, Reference UI) */}
          <div className="border border-dashed border-[#CBD0C4] hover:border-[#174C3C] p-6 bg-[#FFFEFA] rounded-xl transition-all shadow-card">
            <input
              ref={fileInputRef}
              type="file"
              className="hidden"
              onChange={handleFileUpload}
              accept={
                attachmentType === 'screenshot'
                  ? 'image/png,image/jpeg'
                  : '.csv,.json,text/csv,application/json'
              }
            />

            <div className="flex flex-col items-center justify-center text-center space-y-3">
              <div className="w-12 h-12 rounded-full bg-[#E4E8DF] flex items-center justify-center text-[#174C3C]">
                {isUploading ? (
                  <Loader2 className="w-6 h-6 animate-spin text-[#174C3C]" />
                ) : (
                  <UploadCloud className="w-6 h-6 text-[#174C3C]" />
                )}
              </div>

              <div>
                <p className="text-xs font-semibold text-[#202A24]">
                  Ground Gemini with domain files or screenshots
                </p>
                <p className="text-[11px] text-[#68736B] mt-0.5 max-w-sm">
                  Upload CSV records, JSON schemas, SQL migrations, or UI screenshots for Gemini to analyze and extract schema structures.
                </p>
              </div>

              {/* Attachment Category Selector */}
              <div className="flex items-center gap-2 pt-1">
                {(
                  [
                    { id: 'sample_data', label: 'Dataset (CSV/JSON)' },
                    { id: 'migration', label: 'Schema / Migration' },
                    { id: 'screenshot', label: 'UI Mockup' },
                  ] as const
                ).map((cat) => (
                  <button
                    key={cat.id}
                    type="button"
                    onClick={() => setAttachmentType(cat.id)}
                    className={`text-[11px] px-2.5 py-1 rounded-full border transition-all ${
                      attachmentType === cat.id
                        ? 'bg-[#174C3C] text-white border-[#174C3C] font-semibold'
                        : 'bg-[#F3F3EC] text-[#68736B] border-[#E3E5DD] hover:border-[#CBD0C4]'
                    }`}
                  >
                    {cat.label}
                  </button>
                ))}
              </div>

              <button
                type="button"
                onClick={() => fileInputRef.current?.click()}
                disabled={isUploading}
                className="mt-1 px-4 py-2 bg-[#F3F3EC] hover:bg-[#E4E8DF] border border-[#CBD0C4] text-[#174C3C] text-xs font-medium rounded-lg transition-all cursor-pointer"
              >
                {isUploading ? 'Uploading...' : 'Browse Local File'}
              </button>

              {uploadError && (
                <p className="text-xs text-[#B84242] flex items-center gap-1.5 font-medium">
                  <AlertCircle className="w-3.5 h-3.5 shrink-0" />
                  <span>{uploadError}</span>
                </p>
              )}

              {/* Attached Files List */}
              {attachedFiles && attachedFiles.length > 0 && (
                <div className="w-full mt-3 pt-3 border-t border-[#ECEEE7] space-y-2 text-left">
                  <span className="text-[11px] font-semibold text-[#68736B] uppercase tracking-wider">
                    Attached Project Files ({attachedFiles.length})
                  </span>
                  {attachedFiles.map((f) => (
                    <div
                      key={f.id}
                      className="flex items-center justify-between p-2.5 bg-[#F3F3EC] border border-[#E3E5DD] rounded-lg text-xs"
                    >
                      <div className="flex items-center gap-2.5 text-[#202A24]">
                        {f.type === 'screenshot' ? (
                          <ImageIcon className="w-4 h-4 text-[#426B86]" />
                        ) : (
                          <FileText className="w-4 h-4 text-[#287A50]" />
                        )}
                        <span className="font-medium">{f.name}</span>
                      </div>
                      <div className="flex items-center gap-2">
                        <span className="text-[11px] px-2 py-0.5 bg-[#E4E8DF] border border-[#CBD7CE] text-[#174C3C] rounded-full">
                          {f.type.replace('_', ' ')}
                        </span>
                        <button
                          type="button"
                          onClick={() => removeAttachedFile(f.id)}
                          title="Remove file"
                          className="p-1 text-[#68736B] hover:text-[#B84242] transition-colors rounded"
                        >
                          <X className="w-3.5 h-3.5" />
                        </button>
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </div>
          </div>

          {/* Gemini AI Prompt Formulation Principles */}
          <div className="bg-[#FFFEFA] border border-[#E3E5DD] rounded-xl p-5 shadow-card space-y-3">
            <div className="flex items-center justify-between pb-2.5 border-b border-[#ECEEE7]">
              <span className="text-xs font-semibold text-[#202A24]">
                Gemini Architecture Principles
              </span>
              <span className="text-[11px] text-[#68736B] font-mono">Real AI Pipeline</span>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 text-xs">
              <div className="p-3 bg-[#F7F5EF] border border-[#E3E5DD] rounded-lg space-y-1">
                <span className="font-semibold text-[#174C3C]">1. Data Ingestion & Triggers</span>
                <p className="text-[11px] text-[#68736B] leading-relaxed">
                  Specify input formats (CSV, JSON, Webhook) and triggers that kick off your workflow.
                </p>
              </div>

              <div className="p-3 bg-[#F7F5EF] border border-[#E3E5DD] rounded-lg space-y-1">
                <span className="font-semibold text-[#174C3C]">2. Validation & Rules</span>
                <p className="text-[11px] text-[#68736B] leading-relaxed">
                  List required fields, range limits, deduplication criteria, and rejection behaviors.
                </p>
              </div>

              <div className="p-3 bg-[#F7F5EF] border border-[#E3E5DD] rounded-lg space-y-1">
                <span className="font-semibold text-[#174C3C]">3. Business Logic & Aggregates</span>
                <p className="text-[11px] text-[#68736B] leading-relaxed">
                  Define transformations, calculations, grouping, rolling windows, and scoring formulas.
                </p>
              </div>

              <div className="p-3 bg-[#F7F5EF] border border-[#E3E5DD] rounded-lg space-y-1">
                <span className="font-semibold text-[#174C3C]">4. Outputs & Notifications</span>
                <p className="text-[11px] text-[#68736B] leading-relaxed">
                  Detail downstream destinations: reports, dashboard analytics, database tables, or alerts.
                </p>
              </div>
            </div>
          </div>

          {/* Interpretation Error Notice with Retry */}
          {compilationError && (
            <div className="p-4 bg-[#FDF2F2] border border-[#E8A4A4] rounded-xl flex items-start justify-between gap-3 text-xs text-[#B84242]">
              <div className="flex items-start gap-3">
                <AlertCircle className="w-5 h-5 shrink-0 mt-0.5 text-[#B84242]" />
                <div>
                  <div className="font-semibold">Unable to interpret instructions</div>
                  <div className="text-xs mt-1 leading-relaxed text-[#B84242]">{compilationError}</div>
                </div>
              </div>
              <button
                type="button"
                onClick={handleAnalyze}
                disabled={isCompiling}
                className="shrink-0 px-3 py-1 bg-white border border-[#E8A4A4] hover:bg-[#FDF2F2] text-[#B84242] text-xs font-medium rounded transition-colors"
              >
                Retry
              </button>
            </div>
          )}

          {/* Action Button */}
          <div className="pt-2 flex justify-end">
            <motion.button
              onClick={handleAnalyze}
              disabled={!promptInput.trim() || isCompiling}
              whileHover={!promptInput.trim() || isCompiling ? {} : { scale: 1.02, y: -1 }}
              whileTap={!promptInput.trim() || isCompiling ? {} : { scale: 0.98 }}
              className="flex items-center gap-2.5 bg-[#174C3C] hover:bg-[#103A2D] disabled:opacity-40 text-white px-7 py-3 text-xs font-semibold rounded-lg shadow-card hover:shadow-elevated transition-all cursor-pointer"
            >
              {isCompiling ? (
                <>
                  <Loader2 className="w-4 h-4 animate-spin text-[#E4E8DF]" />
                  <span>Analyzing with {providerShortName}...</span>
                </>
              ) : (
                <>
                  <span>Analyze & Compile Workflow with {providerShortName}</span>
                  <ArrowRight className="w-4 h-4 text-[#E4E8DF] transition-transform group-hover:translate-x-1" />
                </>
              )}
            </motion.button>
          </div>
        </div>

        {/* Right 1 column: Architecture Side Card */}
        <div className="border border-[#E3E5DD] p-5 bg-[#FFFEFA] rounded-xl flex flex-col justify-between h-fit space-y-5 shadow-card">
          <div>
            <div className="flex items-center gap-2 mb-4 pb-2.5 border-b border-[#ECEEE7]">
              <ShieldCheck className="w-4 h-4 text-[#174C3C]" />
              <h3 className="text-xs font-semibold text-[#202A24]">
                Workflow Verification Core
              </h3>
            </div>

            <div className="space-y-3 text-xs">
              <div className="p-3.5 bg-[#F3F3EC] border border-[#E3E5DD] rounded-lg">
                <div className="text-[11px] text-[#68736B] uppercase font-semibold">Closed Type System</div>
                <div className="text-[#202A24] font-medium mt-0.5 text-xs">
                  Table • Record • List • Date • Number
                </div>
                <p className="text-xs text-[#68736B] mt-1">
                  Ports verified and type-checked before runtime.
                </p>
              </div>

              <div className="p-3.5 bg-[#F3F3EC] border border-[#E3E5DD] rounded-lg">
                <div className="text-[11px] text-[#68736B] uppercase font-semibold">Verified AST Evaluator</div>
                <div className="text-[#202A24] font-medium mt-0.5 text-xs">
                  Zero Eval • Zero Exec
                </div>
                <p className="text-xs text-[#68736B] mt-1">
                  Dunders & private attributes blocked at AST node level.
                </p>
              </div>

              <div className="p-3.5 bg-[#F3F3EC] border border-[#E3E5DD] rounded-lg">
                <div className="text-[11px] text-[#68736B] uppercase font-semibold">Workflow Replay</div>
                <div className="text-[#202A24] font-medium mt-0.5 text-xs">
                  Bit-for-Bit State Hashes
                </div>
                <p className="text-xs text-[#68736B] mt-1">
                  Identical inputs generate identical execution state hashes.
                </p>
              </div>

              <div className="p-3.5 bg-[#F3F3EC] border border-[#E3E5DD] rounded-lg">
                <div className="text-[11px] text-[#68736B] uppercase font-semibold">Automated Test Suites</div>
                <div className="text-[#202A24] font-medium mt-0.5 text-xs">
                  {providerShortName} Dynamic Test Matrix
                </div>
                <p className="text-xs text-[#68736B] mt-1">
                  Application-specific edge cases & boundary scenarios synthesized by {providerShortName}.
                </p>
              </div>
            </div>
          </div>

          <div className="p-3 bg-[#E4E8DF] border border-[#CBD7CE] rounded-lg text-center">
            <span className="text-xs font-semibold text-[#174C3C]">
              {providerDisplayName} Powered Runtime
            </span>
          </div>
        </div>
      </div>
    </div>
  );
};
