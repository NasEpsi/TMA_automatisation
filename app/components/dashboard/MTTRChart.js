import React from 'react';
import { motion } from 'framer-motion';
import { BarChart, Bar, XAxis, YAxis, ResponsiveContainer, Tooltip, Cell } from 'recharts';
import { Clock, TrendingDown } from 'lucide-react';

const COLORS = {
  critique: '#ef4444',
  haute: '#f97316',
  moyenne: '#eab308',
  basse: '#22c55e'
};

const LABELS = {
  critique: 'Critique',
  haute: 'Haute',
  moyenne: 'Moyenne',
  basse: 'Basse'
};

export default function MTTRChart({ mttrByPriority, globalMTTR }) {
  const chartData = Object.entries(mttrByPriority).map(([key, value]) => ({
    name: LABELS[key],
    priority: key,
    hours: value,
    color: COLORS[key]
  }));

  const CustomTooltip = ({ active, payload }) => {
    if (active && payload && payload.length) {
      return (
        <div className="bg-slate-800/95 backdrop-blur-sm border border-slate-700 rounded-lg px-3 py-2 shadow-xl">
          <p className="text-white font-medium">{payload[0].payload.name}</p>
          <p className="text-slate-400 text-sm">{payload[0].value.toFixed(1)}h en moyenne</p>
        </div>
      );
    }
    return null;
  };

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      className="bg-gradient-to-br from-slate-800/50 to-slate-900/50 border border-slate-700/50 backdrop-blur-xl rounded-2xl p-6"
    >
      <div className="flex items-start justify-between mb-6">
        <div>
          <div className="flex items-center gap-3 mb-2">
            <div className="p-2 rounded-lg bg-cyan-500/20">
              <Clock className="w-5 h-5 text-cyan-400" />
            </div>
            <h3 className="text-lg font-semibold text-white">MTTR par priorité</h3>
          </div>
          <p className="text-slate-500 text-sm">Mean Time To Resolution</p>
        </div>
        
        <div className="text-right">
          <p className="text-slate-400 text-sm">MTTR Global</p>
          <div className="flex items-center gap-2">
            <span className="text-3xl font-bold text-cyan-400">{globalMTTR.toFixed(1)}h</span>
            <div className="flex items-center text-emerald-400 text-sm">
              <TrendingDown className="w-4 h-4" />
              <span>-12%</span>
            </div>
          </div>
        </div>
      </div>
      
      <div className="h-64">
        <ResponsiveContainer width="100%" height="100%">
          <BarChart data={chartData} layout="vertical" margin={{ left: 20, right: 20 }}>
            <XAxis 
              type="number" 
              axisLine={false}
              tickLine={false}
              tick={{ fill: '#64748b', fontSize: 12 }}
              tickFormatter={(value) => `${value}h`}
            />
            <YAxis 
              type="category" 
              dataKey="name"
              axisLine={false}
              tickLine={false}
              tick={{ fill: '#94a3b8', fontSize: 13 }}
              width={80}
            />
            <Tooltip content={<CustomTooltip />} cursor={{ fill: 'rgba(255,255,255,0.05)' }} />
            <Bar 
              dataKey="hours" 
              radius={[0, 8, 8, 0]}
              barSize={24}
            >
              {chartData.map((entry, index) => (
                <Cell key={`cell-${index}`} fill={entry.color} />
              ))}
            </Bar>
          </BarChart>
        </ResponsiveContainer>
      </div>
      
      <div className="mt-4 pt-4 border-t border-slate-700/50 grid grid-cols-4 gap-2">
        {chartData.map((item) => (
          <div key={item.priority} className="text-center">
            <div 
              className="w-2 h-2 rounded-full mx-auto mb-1"
              style={{ backgroundColor: item.color }}
            />
            <p className="text-slate-400 text-xs">{item.name}</p>
            <p className="text-white font-semibold text-sm">{item.hours.toFixed(1)}h</p>
          </div>
        ))}
      </div>
    </motion.div>
  );
}