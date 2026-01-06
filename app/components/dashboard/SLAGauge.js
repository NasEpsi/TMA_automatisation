import React from 'react';
import { motion } from 'framer-motion';
import { Shield, CheckCircle2, XCircle } from 'lucide-react';

export default function SLAGauge({ percentage, respected, violated }) {
  const circumference = 2 * Math.PI * 70;
  const strokeDashoffset = circumference - (percentage / 100) * circumference;
  
  const getColor = () => {
    if (percentage >= 90) return { stroke: '#22c55e', text: 'text-emerald-400', bg: 'bg-emerald-500/20' };
    if (percentage >= 70) return { stroke: '#eab308', text: 'text-amber-400', bg: 'bg-amber-500/20' };
    return { stroke: '#ef4444', text: 'text-rose-400', bg: 'bg-rose-500/20' };
  };

  const colors = getColor();

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      className="bg-gradient-to-br from-slate-800/50 to-slate-900/50 border border-slate-700/50 backdrop-blur-xl rounded-2xl p-6"
    >
      <div className="flex items-center gap-3 mb-6">
        <div className={`p-2 rounded-lg ${colors.bg}`}>
          <Shield className={`w-5 h-5 ${colors.text}`} />
        </div>
        <h3 className="text-lg font-semibold text-white">Taux de respect SLA</h3>
      </div>
      
      <div className="flex items-center justify-center mb-6">
        <div className="relative">
          <svg width="180" height="180" className="transform -rotate-90">
            <circle
              cx="90"
              cy="90"
              r="70"
              fill="none"
              stroke="#1e293b"
              strokeWidth="12"
            />
            <motion.circle
              cx="90"
              cy="90"
              r="70"
              fill="none"
              stroke={colors.stroke}
              strokeWidth="12"
              strokeLinecap="round"
              strokeDasharray={circumference}
              initial={{ strokeDashoffset: circumference }}
              animate={{ strokeDashoffset }}
              transition={{ duration: 1.5, ease: "easeOut" }}
            />
          </svg>
          <div className="absolute inset-0 flex flex-col items-center justify-center">
            <motion.span
              initial={{ opacity: 0, scale: 0.5 }}
              animate={{ opacity: 1, scale: 1 }}
              transition={{ delay: 0.5 }}
              className={`text-4xl font-bold ${colors.text}`}
            >
              {percentage}%
            </motion.span>
            <span className="text-slate-500 text-sm">conformité</span>
          </div>
        </div>
      </div>
      
      <div className="grid grid-cols-2 gap-4">
        <div className="bg-slate-800/50 rounded-xl p-4">
          <div className="flex items-center gap-2 mb-2">
            <CheckCircle2 className="w-4 h-4 text-emerald-400" />
            <span className="text-slate-400 text-sm">Respectés</span>
          </div>
          <p className="text-2xl font-bold text-emerald-400">{respected}</p>
        </div>
        
        <div className="bg-slate-800/50 rounded-xl p-4">
          <div className="flex items-center gap-2 mb-2">
            <XCircle className="w-4 h-4 text-rose-400" />
            <span className="text-slate-400 text-sm">Violés</span>
          </div>
          <p className="text-2xl font-bold text-rose-400">{violated}</p>
        </div>
      </div>
    </motion.div>
  );
}