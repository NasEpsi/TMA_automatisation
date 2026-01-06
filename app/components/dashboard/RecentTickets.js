import React from 'react';
import { motion } from 'framer-motion';
import { Ticket, AlertTriangle, Clock, CheckCircle2 } from 'lucide-react';
import { format } from 'date-fns';
import { fr } from 'date-fns/locale';

const priorityConfig = {
  critique: { color: 'bg-red-500', text: 'text-red-400', label: 'Critique' },
  haute: { color: 'bg-orange-500', text: 'text-orange-400', label: 'Haute' },
  moyenne: { color: 'bg-yellow-500', text: 'text-yellow-400', label: 'Moyenne' },
  basse: { color: 'bg-green-500', text: 'text-green-400', label: 'Basse' }
};

const statusConfig = {
  ouvert: { icon: AlertTriangle, color: 'text-amber-400', bg: 'bg-amber-500/20' },
  en_cours: { icon: Clock, color: 'text-cyan-400', bg: 'bg-cyan-500/20' },
  en_attente: { icon: Clock, color: 'text-slate-400', bg: 'bg-slate-500/20' },
  resolu: { icon: CheckCircle2, color: 'text-emerald-400', bg: 'bg-emerald-500/20' },
  ferme: { icon: CheckCircle2, color: 'text-slate-400', bg: 'bg-slate-500/20' }
};

export default function RecentTickets({ tickets }) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      className="bg-gradient-to-br from-slate-800/50 to-slate-900/50 border border-slate-700/50 backdrop-blur-xl rounded-2xl p-6"
    >
      <div className="flex items-center justify-between mb-6">
        <div className="flex items-center gap-3">
          <div className="p-2 rounded-lg bg-violet-500/20">
            <Ticket className="w-5 h-5 text-violet-400" />
          </div>
          <h3 className="text-lg font-semibold text-white">Tickets récents</h3>
        </div>
        <button className="text-sm text-cyan-400 hover:text-cyan-300 transition-colors">
          Voir tout
        </button>
      </div>
      
      <div className="space-y-3">
        {tickets.slice(0, 5).map((ticket, index) => {
          const priority = priorityConfig[ticket.priority] || priorityConfig.moyenne;
          const status = statusConfig[ticket.status] || statusConfig.ouvert;
          const StatusIcon = status.icon;
          
          return (
            <motion.div
              key={ticket.id}
              initial={{ opacity: 0, x: -20 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ delay: index * 0.1 }}
              className="flex items-center gap-4 p-4 bg-slate-800/30 rounded-xl hover:bg-slate-800/50 transition-colors cursor-pointer group"
            >
              <div className={`p-2 rounded-lg ${status.bg}`}>
                <StatusIcon className={`w-4 h-4 ${status.color}`} />
              </div>
              
              <div className="flex-1 min-w-0">
                <div className="flex items-center gap-2 mb-1">
                  <span className="text-slate-500 text-xs">#{ticket.id?.slice(-6)}</span>
                  <div className={`w-2 h-2 rounded-full ${priority.color}`} />
                </div>
                <p className="text-white font-medium truncate group-hover:text-cyan-400 transition-colors">
                  {ticket.title}
                </p>
                <p className="text-slate-500 text-sm truncate">{ticket.requester}</p>
              </div>
              
              <div className="text-right">
                <span className={`text-xs px-2 py-1 rounded-full ${priority.text} bg-slate-800`}>
                  {priority.label}
                </span>
                <p className="text-slate-500 text-xs mt-1">
                  {ticket.created_date && format(new Date(ticket.created_date), 'dd MMM', { locale: fr })}
                </p>
              </div>
            </motion.div>
          );
        })}
        
        {tickets.length === 0 && (
          <div className="text-center py-8">
            <Ticket className="w-12 h-12 text-slate-600 mx-auto mb-3" />
            <p className="text-slate-500">Aucun ticket récent</p>
          </div>
        )}
      </div>
    </motion.div>
  );
}