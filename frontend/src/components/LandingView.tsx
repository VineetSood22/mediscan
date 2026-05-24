"use client";

import React, { useState } from "react";
import { useApp } from "@/context/AppContext";
import { motion, AnimatePresence } from "framer-motion";
import { 
  Activity, 
  Brain, 
  Shield, 
  FileText, 
  ChevronRight, 
  MessageSquare, 
  CheckCircle, 
  Moon, 
  Sun, 
  ArrowUpRight,
  Eye,
  EyeOff,
  Thermometer,
  Layers,
  Search,
  Cpu,
  Sparkles
} from "lucide-react";

interface ClinicalSample {
  id: string;
  name: string;
  badge: string;
  tabLabel: string;
  image: string;
  heatmapStyle: React.CSSProperties;
  heatmapCoords: string;
  symptoms: string;
  observation: string;
  confidence: string;
  riskLevel: "Low" | "Medium" | "High" | "Critical" | "Negative";
  riskColor: string;
  category: string;
  affectedRegion: string;
  action: string;
}

const CLINICAL_SAMPLES: Record<string, ClinicalSample> = {
  pneumonia: {
    id: "pneumonia",
    name: "Active Pneumonia",
    badge: "Lobar Consolidation",
    tabLabel: "Pneumonia",
    image: "https://images.unsplash.com/photo-1559757175-5700dde675bc?auto=format&fit=crop&q=80&w=600",
    heatmapStyle: {
      background: "radial-gradient(circle, rgba(239,68,68,0.55) 0%, rgba(245,158,11,0.3) 50%, transparent 80%)",
      top: "45%",
      left: "15%",
      width: "55%",
      height: "35%"
    },
    heatmapCoords: "Right Lower Lobe (RLL)",
    symptoms: "Acute onset dyspnea, productive cough with rust-colored sputum, fever of 39.2°C, bronchial breathing in lower zone.",
    observation: "Dense patchy airspace consolidation in the right lower lung field obscuring the diaphragm line (Positive silhouette sign).",
    confidence: "95.4%",
    riskLevel: "High",
    riskColor: "bg-red-500/20 text-red-600 dark:text-red-400 border border-red-500/30",
    category: "Bacterial Infection",
    affectedRegion: "Right Lower Lobe (RLL)",
    action: "Start antibiotics immediately. See a doctor within 24 hours."
  },
  tuberculosis: {
    id: "tuberculosis",
    name: "Pulmonary Tuberculosis",
    badge: "Cavitary Lesion",
    tabLabel: "Tuberculosis",
    image: "https://images.unsplash.com/photo-1576086213369-97a306d36557?auto=format&fit=crop&q=80&w=600",
    heatmapStyle: {
      background: "radial-gradient(circle, rgba(220,38,38,0.65) 0%, rgba(234,88,12,0.35) 60%, transparent 80%)",
      top: "15%",
      left: "50%",
      width: "35%",
      height: "30%"
    },
    heatmapCoords: "Left Upper Apex (LUA)",
    symptoms: "Chronic cough for 5 weeks, persistent low-grade night sweats, progressive weight loss, occasional hemoptysis.",
    observation: "Thick-walled cavitary lesion in the left apical region with extensive surrounding fibro-nodular infiltrates.",
    confidence: "91.8%",
    riskLevel: "High",
    riskColor: "bg-orange-500/20 text-orange-600 dark:text-orange-400 border border-orange-500/30",
    category: "Bacterial Infection (Mycobacterium)",
    affectedRegion: "Left Upper Apex (LUA)",
    action: "Isolate patient immediately. Begin DOTS therapy. Notify public health."
  },
  covid: {
    id: "covid",
    name: "COVID-19 Viral Infiltrates",
    badge: "Bilateral Ground-Glass Opacities",
    tabLabel: "COVID-19",
    image: "https://images.unsplash.com/photo-1584036561566-baf8f5f1b144?auto=format&fit=crop&q=80&w=600",
    heatmapStyle: {
      background: "radial-gradient(circle, rgba(168,85,247,0.45) 0%, rgba(239,68,68,0.3) 50%, transparent 85%)",
      top: "30%",
      left: "10%",
      width: "80%",
      height: "45%"
    },
    heatmapCoords: "Bilateral Mid & Lower Fields",
    symptoms: "Fever, dry hacking cough, severe fatigue, rapid oxygen desaturation (90% ambient) requiring nasal cannula.",
    observation: "Diffuse, peripheral, bilateral ground-glass opacities (GGO) with lower zone dominance and mild interstitial thickening.",
    confidence: "97.2%",
    riskLevel: "Critical",
    riskColor: "bg-purple-500/20 text-purple-600 dark:text-purple-400 border border-purple-500/30",
    category: "Viral Pneumonia (SARS-CoV-2)",
    affectedRegion: "Bilateral Mid & Lower Fields",
    action: "Isolate. RT-PCR test. Monitor SpO₂ — ER if drops below 94%."
  },
  lung_cancer: {
    id: "lung_cancer",
    name: "Bronchogenic Lung Cancer",
    badge: "Pulmonary Neoplasm / Mass",
    tabLabel: "Lung Cancer",
    image: "https://images.unsplash.com/photo-1579684389782-64d84b5e905d?auto=format&fit=crop&q=80&w=600",
    heatmapStyle: {
      background: "radial-gradient(circle, rgba(239,68,68,0.65) 0%, rgba(220,38,38,0.4) 40%, transparent 80%)",
      top: "30%",
      left: "55%",
      width: "30%",
      height: "25%"
    },
    heatmapCoords: "Right Upper Lobe (RUL)",
    symptoms: "Chronic persistent dry cough, progressive hemoptysis (coughing blood), dull thoracic ache, hoarseness, 15kg unexplained weight loss.",
    observation: "Spiculated soft tissue mass measuring 3.4 cm in the right upper lobe with associated hilar lymphadenopathy and focal volume loss.",
    confidence: "96.8%",
    riskLevel: "Critical",
    riskColor: "bg-red-500/20 text-red-600 dark:text-red-400 border border-red-500/30",
    category: "Pulmonary Neoplasm",
    affectedRegion: "Right Upper Lobe (RUL)",
    action: "URGENT: CT chest + biopsy within 1 week. Oncology referral."
  },
  normal: {
    id: "normal",
    name: "Normal Chest (Control Group)",
    badge: "Clear Lung Fields",
    tabLabel: "Normal",
    image: "https://images.unsplash.com/photo-1530026405186-ed1ea0ac7a63?auto=format&fit=crop&q=80&w=600",
    heatmapStyle: {},
    heatmapCoords: "None (No anomalies)",
    symptoms: "Asymptomatic. Patient presenting for routine pre-employment physical assessment.",
    observation: "Lungs are well-inflated. No pleural effusions, pneumothorax, or focal alveolar consolidation. Hila and vascular markings normal.",
    confidence: "99.1%",
    riskLevel: "Negative",
    riskColor: "bg-emerald-500/20 text-emerald-600 dark:text-emerald-400 border border-emerald-500/30",
    category: "No Active Disease",
    affectedRegion: "None — All fields clear",
    action: "No action needed. Routine annual check-up recommended."
  }
};

export const LandingView: React.FC = () => {
  const { toggleTheme, theme, setView, setAuthTab } = useApp();
  const [activeCase, setActiveCase] = useState<string>("pneumonia");
  const [showHeatmap, setShowHeatmap] = useState<boolean>(true);

  const currentCase = CLINICAL_SAMPLES[activeCase];

  const features = [
    {
      icon: <Brain className="w-6 h-6 text-blue-500" />,
      title: "ConvNet CNN Classification",
      desc: "Deep learning neural network built to detect pulmonary infiltrates, chest consolidations, and active pneumonia with state-of-the-art precision."
    },
    {
      icon: <Activity className="w-6 h-6 text-indigo-500" />,
      title: "Grad-CAM Explainability",
      desc: "Explainable AI (XAI) overlays that visually paint the pixel regions influencing the network's final decision, offering diagnostic transparency."
    },
    {
      icon: <FileText className="w-6 h-6 text-teal-500" />,
      title: "Clinical PDF Reporting",
      desc: "Instantly build downloadable, professional reports compiling patient criteria, side-by-side radiograph comparisons, and clinical directives."
    },
    {
      icon: <MessageSquare className="w-6 h-6 text-purple-500" />,
      title: "Gemini Consultation Bot",
      desc: "Direct integration with generative LLMs serving as decision-support partners to query symptoms, precautions, and pharmacology guides."
    }
  ];

  const stats = [
    { value: "9",      label: "Lung Diseases Detected" },
    { value: "< 2s",   label: "Scan Analysis Time" },
    { value: "Gemini", label: "AI Consultation Engine" },
    { value: "PDF",    label: "Instant Clinical Report" }
  ];

  const pipelineSteps = [
    {
      step: "01",
      icon: <Layers className="w-6 h-6 text-blue-500" />,
      title: "DICOM & Image Standardization",
      desc: "Ingested medical radiographs undergo histogram equalization and spatial normalization to compensate for patient variance."
    },
    {
      step: "02",
      icon: <Cpu className="w-6 h-6 text-indigo-500" />,
      title: "Convolutional Classifier",
      desc: "A custom ConvNet architecture extracts deep spatial features and outputs a differential probability diagnostic matrix."
    },
    {
      step: "03",
      icon: <Search className="w-6 h-6 text-teal-500" />,
      title: "Grad-CAM Heatmap Synthesis",
      desc: "The final conv-layer gradient is mapped to localize specific pixels that activated the diagnostic output, displaying visual highlights."
    },
    {
      step: "04",
      icon: <Sparkles className="w-6 h-6 text-purple-500" />,
      title: "GenAI Consultation Partner",
      desc: "The findings feed a generative LLM model to provide context-aware differential queries, medication descriptions, and PDF reports."
    }
  ];

  return (
    <div className="min-h-screen bg-slate-50 dark:bg-slate-950 transition-colors duration-300 font-sans">
      {/* 1. Glassmorphic Navigation Header */}
      <header className="sticky top-0 z-50 w-full glass-panel border-b border-slate-200/50 dark:border-slate-800/30">
        <div className="max-w-7xl mx-auto px-6 h-16 flex items-center justify-between">
          <div className="flex items-center gap-2.5">
            <div className="p-2 bg-blue-600 rounded-lg text-white animate-pulse-glow">
              <Activity className="w-5 h-5" />
            </div>
            <span className="font-outfit text-xl font-bold tracking-tight text-slate-900 dark:text-white">
              MediScan<span className="text-blue-500">AI</span>
            </span>
          </div>

          <div className="flex items-center gap-4">
            <button 
              onClick={toggleTheme}
              className="p-2 rounded-lg bg-slate-200/60 dark:bg-slate-900 hover:bg-slate-300/60 dark:hover:bg-slate-800 text-slate-700 dark:text-slate-300 transition-colors"
            >
              {theme === "light" ? <Moon className="w-4 h-4" /> : <Sun className="w-4 h-4" />}
            </button>
            <button 
              onClick={() => { setAuthTab("signin"); setView("auth"); }}
              className="text-sm font-semibold text-slate-700 dark:text-slate-300 hover:text-blue-600 dark:hover:text-blue-400 transition-colors"
            >
              Sign In
            </button>
            <button 
              onClick={() => { setAuthTab("signup"); setView("auth"); }}
              className="px-4 py-2 text-sm font-semibold text-white bg-blue-600 hover:bg-blue-500 rounded-lg transition-all shadow-md shadow-blue-500/20"
            >
              Register Portal
            </button>
          </div>
        </div>
      </header>

      {/* 2. Hero Section */}
      <section className="relative max-w-7xl mx-auto px-6 pt-12 pb-24 grid lg:grid-cols-12 gap-12 items-center">
        {/* Modern radial grid overlay */}
        <div className="absolute inset-0 bg-[linear-gradient(to_right,#e2e8f0_1px,transparent_1px),linear-gradient(to_bottom,#e2e8f0_1px,transparent_1px)] dark:bg-[linear-gradient(to_right,#0f172a_0.8px,transparent_0.8px),linear-gradient(to_bottom,#0f172a_0.8px,transparent_0.8px)] bg-[size:4rem_4rem] [mask-image:radial-gradient(ellipse_60%_50%_at_50%_40%,#000_70%,transparent_100%)] opacity-30 dark:opacity-40 pointer-events-none z-0" />

        {/* Background Ambient Glows */}
        <div className="absolute top-1/4 left-1/4 -translate-x-1/2 -translate-y-1/2 w-[400px] h-[400px] bg-blue-500/10 dark:bg-blue-600/10 rounded-full blur-[120px] pointer-events-none animate-pulse" />
        <div className="absolute top-1/3 right-1/4 translate-x-1/2 translate-y-1/2 w-[400px] h-[400px] bg-purple-500/10 dark:bg-purple-600/10 rounded-full blur-[120px] pointer-events-none animate-pulse" />

        <div className="lg:col-span-7 space-y-6 text-left relative z-10">
          <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-blue-50 dark:bg-blue-900/30 border border-blue-200/50 dark:border-blue-800/30 text-blue-600 dark:text-blue-400 text-xs font-semibold">
            <Shield className="w-3.5 h-3.5" /> Next-Generation Clinical Decision Support
          </div>
          <h1 className="font-outfit text-4xl sm:text-5xl lg:text-6xl font-extrabold tracking-tight leading-tight text-slate-900 dark:text-white">
            Predict Respiratory Health with <span className="bg-gradient-to-r from-blue-600 via-indigo-500 to-purple-500 bg-clip-text text-transparent">AI Precision</span>
          </h1>
          <p className="text-slate-600 dark:text-slate-300 text-lg leading-relaxed max-w-2xl">
            An advanced diagnostic workstation platform empowering medical practitioners. Upload raw chest radiographs, extract real-time pathogenetic densities, and toggle explainable XAI Grad-CAM activation heatmaps.
          </p>

          <div className="flex flex-col sm:flex-row items-stretch sm:items-center gap-4 pt-2">
            <button 
              onClick={() => { setAuthTab("signup"); setView("auth"); }}
              className="px-6 py-3.5 text-base font-semibold text-white bg-blue-600 hover:bg-blue-500 rounded-xl transition-all shadow-lg shadow-blue-500/25 flex items-center justify-center gap-2 group hover:scale-[1.02] active:scale-[0.98]"
            >
              Get Started Free <ChevronRight className="w-4 h-4 group-hover:translate-x-1 transition-transform" />
            </button>
            <button 
              onClick={() => { setAuthTab("signin"); setView("auth"); }}
              className="px-6 py-3.5 text-base font-semibold bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 hover:bg-slate-50 dark:hover:bg-slate-800/60 rounded-xl transition-all text-slate-800 dark:text-slate-200 flex items-center justify-center gap-2 hover:scale-[1.02] active:scale-[0.98]"
            >
              Access Demo Portal <ArrowUpRight className="w-4 h-4" />
            </button>
          </div>

          <div className="flex items-center gap-6 pt-4 text-xs text-slate-500 dark:text-slate-400 font-medium border-t border-slate-200/50 dark:border-slate-800/50 max-w-lg">
            <div className="flex items-center gap-1.5">
              <CheckCircle className="w-4 h-4 text-emerald-500" /> HIPAA Compliant Data
            </div>
            <div className="flex items-center gap-1.5">
              <CheckCircle className="w-4 h-4 text-emerald-500" /> HL7 Interoperable
            </div>
            <div className="flex items-center gap-1.5">
              <CheckCircle className="w-4 h-4 text-emerald-500" /> DICOM Meta Parsing
            </div>
          </div>
        </div>

        {/* 2b. Interactive Diagnostic Quick-Check Widget (Clinical Simulator) */}
        <div className="lg:col-span-5 flex flex-col items-stretch relative z-10">
          <div className="w-full rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 shadow-2xl p-4 space-y-4">
            
            {/* Widget Title & Heatmap Toggle */}
            <div className="flex items-center justify-between border-b border-slate-100 dark:border-slate-800 pb-3">
              <div className="flex items-center gap-1.5 text-slate-800 dark:text-white">
                <Thermometer className="w-4 h-4 text-blue-500" />
                <span className="text-sm font-bold font-outfit uppercase tracking-wider">X-Ray Simulator</span>
              </div>
              <button 
                onClick={() => setShowHeatmap(!showHeatmap)}
                disabled={activeCase === "normal"}
                className={`flex items-center gap-1.5 px-2.5 py-1 rounded-lg text-xs font-semibold border transition-all ${
                  activeCase === "normal"
                    ? "opacity-40 cursor-not-allowed bg-slate-100 dark:bg-slate-805 text-slate-400 border-transparent"
                    : showHeatmap
                    ? "bg-red-500/10 text-red-500 border-red-500/20 shadow-sm"
                    : "bg-slate-100 dark:bg-slate-800 text-slate-600 dark:text-slate-400 border-transparent"
                }`}
              >
                {showHeatmap && activeCase !== "normal" ? (
                  <>
                    <EyeOff className="w-3.5 h-3.5" />
                    <span>Grad-CAM On</span>
                  </>
                ) : (
                  <>
                    <Eye className="w-3.5 h-3.5" />
                    <span>Grad-CAM Off</span>
                  </>
                )}
              </button>
            </div>

            {/* Simulated Imaging Screen */}
            <div className="relative aspect-[4/3] rounded-xl overflow-hidden bg-slate-950 border border-slate-800 shadow-inner group">
              <AnimatePresence mode="wait">
                <motion.div
                  key={currentCase.id}
                  initial={{ opacity: 0.6 }}
                  animate={{ opacity: 1 }}
                  exit={{ opacity: 0.6 }}
                  transition={{ duration: 0.3 }}
                  className="w-full h-full relative"
                >
                  {/* Chest X-ray Image base */}
                  <div 
                    className="w-full h-full bg-cover bg-center transition-all duration-300"
                    style={{ 
                      backgroundImage: `url('${currentCase.image}')`,
                      filter: "brightness(0.9) contrast(1.1) grayscale(1)"
                    }}
                  />

                  {/* Grad-CAM Highlight Overlay */}
                  {showHeatmap && currentCase.id !== "normal" && (
                    <motion.div 
                      initial={{ scale: 0.9, opacity: 0 }}
                      animate={{ scale: 1, opacity: 1 }}
                      transition={{ duration: 0.4 }}
                      className="absolute rounded-full transition-all pointer-events-none z-10"
                      style={currentCase.heatmapStyle}
                    />
                  )}

                  {/* Radiography HUD */}
                  <div className="absolute top-2 left-2 px-2 py-0.5 bg-slate-950/80 backdrop-blur-md rounded border border-slate-800 text-[9px] font-mono text-slate-300 uppercase tracking-wider z-20">
                    MOD: CXR AP / PORTABLE
                  </div>
                  
                  {showHeatmap && currentCase.id !== "normal" && (
                    <div className="absolute top-2 right-2 px-2 py-0.5 bg-red-600/90 text-white rounded text-[9px] font-mono font-bold uppercase tracking-wider z-20">
                      XAI Region Locked
                    </div>
                  )}

                  {/* Glowing Laser Scan beam overlay */}
                  <div className="absolute left-0 right-0 h-0.5 bg-cyan-400/80 shadow-[0_0_10px_#22d3ee] pointer-events-none z-20" />
                </motion.div>
              </AnimatePresence>
            </div>

            {/* Diagnostic Interactive Tabs */}
            <div className="grid grid-cols-5 gap-1">
              {Object.values(CLINICAL_SAMPLES).map((sample) => (
                <button
                  key={sample.id}
                  onClick={() => {
                    setActiveCase(sample.id);
                    if (sample.id === "normal") {
                      setShowHeatmap(false);
                    } else {
                      setShowHeatmap(true);
                    }
                  }}
                  className={`py-1.5 px-0.5 rounded-lg text-[9px] sm:text-xs font-bold transition-all text-center border font-outfit ${
                    activeCase === sample.id
                      ? "bg-blue-600 text-white border-blue-600 shadow-md shadow-blue-500/20 scale-[1.02]"
                      : "bg-slate-100 dark:bg-slate-800 hover:bg-slate-200 dark:hover:bg-slate-800 text-slate-700 dark:text-slate-300 border-transparent"
                  }`}
                >
                  {sample.tabLabel}
                </button>
              ))}
            </div>

            {/* Live Diagnosis drawer (Interactive Data Panel) */}
            <div className="rounded-xl bg-slate-50 dark:bg-slate-950 border border-slate-100 dark:border-slate-900 p-3 text-left space-y-3 font-sans">
              <div className="flex items-center justify-between">
                <div>
                  <span className="text-[10px] tracking-wider font-mono text-slate-400 block">AI CLASSIFICATION RESULT</span>
                  <span className="text-sm font-bold text-slate-900 dark:text-white font-outfit leading-none">
                    {currentCase.name}
                  </span>
                </div>
                <span className={`px-2 py-0.5 rounded text-[10px] font-extrabold uppercase font-mono tracking-wider ${currentCase.riskColor}`}>
                  {currentCase.riskLevel} RISK
                </span>
              </div>

              {/* Case Medical Presentation Summary */}
              <div className="grid grid-cols-2 gap-3 text-xs border-y border-slate-200/50 dark:border-slate-800/40 py-2 font-mono">
                <div className="space-y-1">
                  <span className="text-slate-400 block text-[9px]">CLINICAL PRESENTATION</span>
                  <span className="text-slate-700 dark:text-slate-300 font-sans block leading-relaxed line-clamp-2 text-[11px]">
                    {currentCase.symptoms}
                  </span>
                </div>
                <div className="space-y-1">
                  <span className="text-slate-400 block text-[9px]">PRIMARY RADIOGRAPHIC FINDING</span>
                  <span className="text-slate-700 dark:text-slate-300 font-sans block leading-relaxed line-clamp-2 text-[11px]">
                    {currentCase.observation}
                  </span>
                </div>
              </div>

              {/* Practical Info Panel — replaces CTR/EI/Inspiration */}
              <div className="grid grid-cols-3 gap-2">
                <div className="p-2 bg-slate-100/50 dark:bg-slate-900/60 rounded-lg text-center border border-slate-200/30 dark:border-slate-800/30">
                  <span className="text-[9px] text-slate-400 block font-mono">CONFIDENCE</span>
                  <span className="text-xs sm:text-sm font-extrabold text-blue-500 font-mono">
                    {currentCase.confidence}
                  </span>
                </div>
                <div className="p-2 bg-slate-100/50 dark:bg-slate-900/60 rounded-lg text-center border border-slate-200/30 dark:border-slate-800/30 col-span-2">
                  <span className="text-[9px] text-slate-400 block font-mono">DISEASE CATEGORY</span>
                  <span className="text-[10px] sm:text-xs font-bold text-slate-800 dark:text-slate-200 truncate block mt-0.5 font-mono">
                    {currentCase.category}
                  </span>
                </div>
              </div>

              {/* Affected Region */}
              <div className="p-2 bg-blue-50 dark:bg-blue-900/20 rounded-lg border border-blue-200/30 dark:border-blue-800/30">
                <span className="text-[9px] text-blue-400 block font-mono mb-0.5">📍 AFFECTED REGION</span>
                <span className="text-[10px] sm:text-xs font-semibold text-blue-700 dark:text-blue-300">
                  {currentCase.affectedRegion}
                </span>
              </div>

              {/* Immediate Action */}
              <div className={`p-2 rounded-lg border ${
                currentCase.riskLevel === 'Negative'
                  ? 'bg-emerald-50 dark:bg-emerald-900/20 border-emerald-200/30 dark:border-emerald-800/30'
                  : currentCase.riskLevel === 'Critical'
                  ? 'bg-red-50 dark:bg-red-900/20 border-red-200/30 dark:border-red-800/30'
                  : 'bg-amber-50 dark:bg-amber-900/20 border-amber-200/30 dark:border-amber-800/30'
              }`}>
                <span className={`text-[9px] block font-mono mb-0.5 ${
                  currentCase.riskLevel === 'Negative' ? 'text-emerald-400'
                  : currentCase.riskLevel === 'Critical' ? 'text-red-400' : 'text-amber-400'
                }`}>⚡ RECOMMENDED ACTION</span>
                <span className={`text-[10px] sm:text-xs font-semibold leading-relaxed ${
                  currentCase.riskLevel === 'Negative' ? 'text-emerald-700 dark:text-emerald-300'
                  : currentCase.riskLevel === 'Critical' ? 'text-red-700 dark:text-red-300' : 'text-amber-700 dark:text-amber-300'
                }`}>
                  {currentCase.action}
                </span>
              </div>
            </div>

          </div>
        </div>
      </section>

      {/* 3. Statistics Bar */}
      <section className="bg-slate-100 dark:bg-slate-900/50 py-10 border-y border-slate-200/60 dark:border-slate-900">
        <div className="max-w-7xl mx-auto px-6 grid grid-cols-2 lg:grid-cols-4 gap-8">
          {stats.map((s, idx) => (
            <div key={idx} className="text-center space-y-1">
              <div className="font-outfit text-3xl sm:text-4xl font-extrabold text-blue-600 dark:text-blue-400">
                {s.value}
              </div>
              <div className="text-xs sm:text-sm text-slate-500 dark:text-slate-400 font-medium">
                {s.label}
              </div>
            </div>
          ))}
        </div>
      </section>

      {/* 4. Practical Clinical Pipeline Flow (VIVA PRESENTATION AID) */}
      <section className="max-w-7xl mx-auto px-6 py-24 space-y-16">
        <div className="text-center space-y-4">
          <div className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-indigo-50 dark:bg-indigo-900/30 border border-indigo-200/50 dark:border-indigo-800/30 text-indigo-600 dark:text-indigo-400 text-xs font-semibold">
            <Cpu className="w-3.5 h-3.5" /> End-to-End Deep Learning Architecture
          </div>
          <h2 className="font-outfit text-3xl sm:text-4xl font-extrabold text-slate-900 dark:text-white">
            The MediScan Diagnostic Processing Pipeline
          </h2>
          <p className="text-slate-500 dark:text-slate-400 max-w-2xl mx-auto text-sm sm:text-base">
            How MediScan AI transforms a raw digital radiograph scan into an actionable, fully-explained clinical diagnosis within seconds. Perfect pipeline support for clinical review board queries.
          </p>
        </div>

        <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-6 relative">
          {/* Connecting absolute lines */}
          <div className="absolute top-1/2 left-12 right-12 h-0.5 bg-gradient-to-r from-blue-500 via-teal-400 to-purple-500 opacity-20 pointer-events-none hidden lg:block -translate-y-1/2 z-0" />

          {pipelineSteps.map((step, idx) => (
            <div 
              key={idx} 
              className="glass-card glass-card-hover p-6 rounded-2xl flex flex-col items-start gap-4 text-left border border-slate-200/60 dark:border-slate-800/40 relative z-10 bg-white/60 dark:bg-slate-900/60 hover:border-blue-500/30 transition-all group"
            >
              <div className="flex items-center justify-between w-full">
                <div className="p-3 bg-slate-100 dark:bg-slate-800 rounded-xl group-hover:bg-blue-600/10 group-hover:text-blue-500 transition-colors">
                  {step.icon}
                </div>
                <span className="font-mono text-2xl font-extrabold text-slate-200 dark:text-slate-800 tracking-tighter">
                  {step.step}
                </span>
              </div>
              <h3 className="font-outfit text-lg font-bold text-slate-900 dark:text-white mt-2">
                {step.title}
              </h3>
              <p className="text-xs sm:text-sm text-slate-500 dark:text-slate-400 leading-relaxed">
                {step.desc}
              </p>
            </div>
          ))}
        </div>
      </section>

      {/* 5. Health IT Standards Integration Badges */}
      <section className="bg-slate-100/50 dark:bg-slate-900/30 border-y border-slate-200/40 dark:border-slate-900/60 py-12">
        <div className="max-w-7xl mx-auto px-6 space-y-8">
          <div className="text-center">
            <span className="text-[10px] tracking-widest font-mono text-blue-600 dark:text-blue-400 uppercase font-bold">EMR / EHR CLINICAL COMPLIANCE</span>
            <h3 className="font-outfit text-xl font-bold text-slate-900 dark:text-white mt-1">Ready for Institutional Deployment</h3>
          </div>
          
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4 max-w-4xl mx-auto">
            <div className="p-4 bg-white dark:bg-slate-900/60 rounded-xl border border-slate-200/50 dark:border-slate-800/40 flex flex-col items-center text-center space-y-2">
              <div className="px-2 py-0.5 rounded bg-blue-100 dark:bg-blue-900/30 text-blue-600 dark:text-blue-400 text-[10px] font-bold font-mono">PROTOCOL</div>
              <span className="font-outfit font-extrabold text-slate-800 dark:text-slate-200 text-sm">HL7 Interoperable</span>
              <p className="text-[10px] text-slate-400">Enables standardized messaging to sync diagnoses with major Epic/Cerner systems.</p>
            </div>
            
            <div className="p-4 bg-white dark:bg-slate-900/60 rounded-xl border border-slate-200/50 dark:border-slate-800/40 flex flex-col items-center text-center space-y-2">
              <div className="px-2 py-0.5 rounded bg-indigo-100 dark:bg-indigo-900/30 text-indigo-600 dark:text-indigo-400 text-[10px] font-bold font-mono">IMAGING</div>
              <span className="font-outfit font-extrabold text-slate-800 dark:text-slate-200 text-sm">DICOM Compliant</span>
              <p className="text-[10px] text-slate-400">Directly parses high-fidelity clinical medical images and captures patient metadata headers.</p>
            </div>

            <div className="p-4 bg-white dark:bg-slate-900/60 rounded-xl border border-slate-200/50 dark:border-slate-800/40 flex flex-col items-center text-center space-y-2">
              <div className="px-2 py-0.5 rounded bg-teal-100 dark:bg-teal-900/30 text-teal-600 dark:text-teal-400 text-[10px] font-bold font-mono">SECURITY</div>
              <span className="font-outfit font-extrabold text-slate-800 dark:text-slate-200 text-sm">HIPAA Compliant</span>
              <p className="text-[10px] text-slate-400">Strict patient data anonymization and secure local AES-256 session logging standards.</p>
            </div>

            <div className="p-4 bg-white dark:bg-slate-900/60 rounded-xl border border-slate-200/50 dark:border-slate-800/40 flex flex-col items-center text-center space-y-2">
              <div className="px-2 py-0.5 rounded bg-purple-100 dark:bg-purple-900/30 text-purple-600 dark:text-purple-400 text-[10px] font-bold font-mono">REGULATORY</div>
              <span className="font-outfit font-extrabold text-slate-800 dark:text-slate-200 text-sm">ISO 13485 Standards</span>
              <p className="text-[10px] text-slate-400">Architected matching international standards for medical device software quality.</p>
            </div>
          </div>
        </div>
      </section>

      {/* 6. Features Grid Section */}
      <section className="max-w-7xl mx-auto px-6 py-24 space-y-16">
        <div className="text-center space-y-4">
          <h2 className="font-outfit text-3xl sm:text-4xl font-extrabold text-slate-900 dark:text-white">
            Equipped with Advanced Diagnostic Capabilities
          </h2>
          <p className="text-slate-500 dark:text-slate-400 max-w-2xl mx-auto">
            MediScan AI integrates clinical image processing, deep convolutional neural networks, and standard generative models into a unified SaaS experience.
          </p>
        </div>

        <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-6">
          {features.map((f, idx) => (
            <div 
              key={idx} 
              className="glass-card glass-card-hover p-6 rounded-2xl flex flex-col items-start gap-4 text-left border border-slate-200/60 dark:border-slate-800/40"
            >
              <div className="p-3 bg-slate-100 dark:bg-slate-900 rounded-xl">
                {f.icon}
              </div>
              <h3 className="font-outfit text-lg font-bold text-slate-900 dark:text-white">
                {f.title}
              </h3>
              <p className="text-sm text-slate-500 dark:text-slate-400 leading-relaxed">
                {f.desc}
              </p>
            </div>
          ))}
        </div>
      </section>

      {/* 7. Disease Detection Showcase */}
      <section className="max-w-5xl mx-auto px-6 pb-24">
        <div className="text-center mb-10 space-y-2">
          <span className="text-[10px] tracking-widest font-mono text-blue-600 dark:text-blue-400 uppercase font-bold">What We Detect</span>
          <h2 className="font-outfit text-2xl sm:text-3xl font-extrabold text-slate-900 dark:text-white">
            9 Chest & Lung Diseases — All In One Scan
          </h2>
          <p className="text-slate-500 dark:text-slate-400 text-sm max-w-xl mx-auto">
            Upload a single chest X-ray and MediScan AI will instantly screen for all of these conditions, with ICD-10 codes, causes, recommendations, and a downloadable clinical report.
          </p>
        </div>

        <div className="grid grid-cols-2 sm:grid-cols-3 gap-4">
          {[
            { name: "Pneumonia",              icd: "J18.9",  icon: "🫁", risk: "Medium",    color: "blue" },
            { name: "Pulmonary Tuberculosis", icd: "A15.0",  icon: "🦠", risk: "High",      color: "orange" },
            { name: "Pleural Effusion",       icd: "J90",    icon: "💧", risk: "Urgent",    color: "cyan" },
            { name: "Pneumothorax",           icd: "J93.9",  icon: "⚠️", risk: "Emergency", color: "red" },
            { name: "Cardiomegaly",           icd: "I51.7",  icon: "❤️", risk: "Important", color: "pink" },
            { name: "Atelectasis",            icd: "J98.11", icon: "📉", risk: "Moderate",  color: "amber" },
            { name: "COVID-19 Pneumonia",     icd: "U07.1",  icon: "🔬", risk: "High",      color: "purple" },
            { name: "Lung Cancer",            icd: "C34.90", icon: "🔴", risk: "Critical",  color: "red" },
            { name: "Normal (Clear)",         icd: "Z00.00", icon: "✅", risk: "Clear",     color: "emerald" },
          ].map((d, i) => (
            <div
              key={i}
              className="p-4 bg-white dark:bg-slate-900/60 rounded-xl border border-slate-200/50 dark:border-slate-800/40 hover:border-blue-400/40 hover:shadow-lg hover:shadow-blue-500/5 transition-all group cursor-default"
            >
              <div className="flex items-start justify-between mb-2">
                <span className="text-2xl">{d.icon}</span>
                <span className={`text-[9px] font-mono font-bold px-1.5 py-0.5 rounded ${
                  d.risk === 'Emergency' || d.risk === 'Critical' ? 'bg-red-100 dark:bg-red-900/30 text-red-600 dark:text-red-400' :
                  d.risk === 'High' ? 'bg-orange-100 dark:bg-orange-900/30 text-orange-600 dark:text-orange-400' :
                  d.risk === 'Clear' ? 'bg-emerald-100 dark:bg-emerald-900/30 text-emerald-600 dark:text-emerald-400' :
                  'bg-blue-100 dark:bg-blue-900/30 text-blue-600 dark:text-blue-400'
                }`}>{d.risk}</span>
              </div>
              <h3 className="font-outfit font-bold text-slate-900 dark:text-white text-sm leading-tight">{d.name}</h3>
              <p className="text-[10px] font-mono text-slate-400 mt-1">ICD-10: {d.icd}</p>
            </div>
          ))}
        </div>

        <div className="mt-8 text-center">
          <button
            onClick={() => { setAuthTab("signup"); setView("auth"); }}
            className="px-8 py-3.5 text-base font-semibold text-white bg-blue-600 hover:bg-blue-500 rounded-xl transition-all shadow-lg shadow-blue-500/25 inline-flex items-center gap-2 hover:scale-[1.02]"
          >
            Start Free Diagnosis <ChevronRight className="w-4 h-4" />
          </button>
        </div>
      </section>

      {/* 8. Footer */}
      <footer className="bg-slate-100 dark:bg-slate-950 py-12 border-t border-slate-200 dark:border-slate-900 text-sm text-slate-500 dark:text-slate-400 text-center">
        <div className="max-w-7xl mx-auto px-6 flex flex-col md:flex-row justify-between items-center gap-6">
          <div className="flex items-center gap-2">
            <div className="p-1.5 bg-blue-600 rounded text-white">
              <Activity className="w-4 h-4" />
            </div>
            <span className="font-outfit font-bold text-slate-800 dark:text-white">
              MediScan<span className="text-blue-500">AI</span>
            </span>
          </div>
          <div>
            © 2026 MediScan AI Healthcare Platform. All rights reserved. Complies with HL7 and HIPAA standards.
          </div>
          <div className="flex gap-4">
            <span className="hover:text-blue-500 cursor-pointer">Privacy Policy</span>
            <span className="hover:text-blue-500 cursor-pointer">Terms of Service</span>
            <span className="hover:text-blue-500 cursor-pointer">Support</span>
          </div>
        </div>
      </footer>
    </div>
  );
};
