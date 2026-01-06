import React, { useMemo } from 'react';
import { useQuery } from '@tanstack/react-query';
import { base44 } from '@/api/base44Client';
import { motion } from 'framer-motion';
import { 
  LayoutDashboard, 
  Clock, 
  Ticket, 
  AlertTriangle, 
  Activity,
  RefreshCw
} from 'lucide-react';
import { Button } from '@/components/ui/button';

import StatsCard from '@/components/dashboard/StatsCard';
import PriorityChart from '@/components/dashboard/PriorityChart';
import SLAGauge from '@/components/dashboard/SLAGauge';
import MTTRChart from '@/components/dashboard/MTTRChart';
import RecentTickets from '@/components/dashboard/RecentTickets';

export default function Dashboard() {
  const { data: tickets = [], isLoading, refetch } = useQuery({
    queryKey: ['tickets'],
    queryFn: () => base44.entities.Ticket.list('-created_date', 100),
  });

  const stats = useMemo(() => {
    const openTickets = tickets.filter(t => ['ouvert', 'en_cours', 'en_attente'].includes(t.status));
    const resolvedTickets = tickets.filter(t => ['resolu', 'ferme'].includes(t.status));
    
    // Tickets par priorité (ouverts uniquement)
    const byPriority = {
      critique: openTickets.filter(t => t.priority === 'critique').length,
      haute: openTickets.filter(t => t.priority === 'haute').length,
      moyenne: openTickets.filter(t => t.priority === 'moyenne').length,
      basse: openTickets.filter(t => t.priority === 'basse').length,
    };
    
    // Calcul MTTR par priorité
    const mttrByPriority = {
      critique: 0,
      haute: 0,
      moyenne: 0,
      basse: 0
    };
    
    const resolvedByPriority = {
      critique: resolvedTickets.filter(t => t.priority === 'critique'),
      haute: resolvedTickets.filter(t => t.priority === 'haute'),
      moyenne: resolvedTickets.filter(t => t.priority === 'moyenne'),
      basse: resolvedTickets.filter(t => t.priority === 'basse'),
    };
    
    Object.keys(resolvedByPriority).forEach(priority => {
      const priorityTickets = resolvedByPriority[priority];
      if (priorityTickets.length > 0) {
        const totalHours = priorityTickets.reduce((sum, t) => {
          if (t.resolution_time_hours) return sum + t.resolution_time_hours;
          if (t.resolved_at && t.created_date) {
            const hours = (new Date(t.resolved_at) - new Date(t.created_date)) / (1000 * 60 * 60);
            return sum + hours;
          }
          return sum;
        }, 0);
        mttrByPriority[priority] = totalHours / priorityTickets.length;
      }
    });
    
    // MTTR global
    let globalMTTR = 0;
    if (resolvedTickets.length > 0) {
      const totalHours = resolvedTickets.reduce((sum, t) => {
        if (t.resolution_time_hours) return sum + t.resolution_time_hours;
        if (t.resolved_at && t.created_date) {
          const hours = (new Date(t.resolved_at) - new Date(t.created_date)) / (1000 * 60 * 60);
          return sum + hours;
        }
        return sum;
      }, 0);
      globalMTTR = totalHours / resolvedTickets.length;
    }
    
    // SLA
    const ticketsWithSLA = tickets.filter(t => t.sla_respected !== undefined);
    const slaRespected = ticketsWithSLA.filter(t => t.sla_respected === true).length;
    const slaViolated = ticketsWithSLA.filter(t => t.sla_respected === false).length;
    const slaPercentage = ticketsWithSLA.length > 0 
      ? Math.round((slaRespected / ticketsWithSLA.length) * 100) 
      : 100;
    
    // Tickets critiques
    const criticalCount = byPriority.critique;
    
    return {
      total: tickets.length,
      open: openTickets.length,
      resolved: resolvedTickets.length,
      byPriority,
      mttrByPriority,
      globalMTTR,
      slaPercentage,
      slaRespected,
      slaViolated,
      criticalCount
    };
  }, [tickets]);

  if (isLoading) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-slate-950 via-slate-900 to-slate-950 flex items-center justify-center">
        <div className="text-center">
          <RefreshCw className="w-8 h-8 text-cyan-400 animate-spin mx-auto mb-4" />
          <p className="text-slate-400">Chargement du tableau de bord...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-950 via-slate-900 to-slate-950">
      {/* Background effects */}
      <div className="fixed inset-0 overflow-hidden pointer-events-none">
        <div className="absolute top-0 left-1/4 w-96 h-96 bg-cyan-500/10 rounded-full blur-3xl" />
        <div className="absolute bottom-0 right-1/4 w-96 h-96 bg-violet-500/10 rounded-full blur-3xl" />
      </div>
      
      <div className="relative z-10 p-6 lg:p-8 max-w-7xl mx-auto">
        {/* Header */}
        <motion.div
          initial={{ opacity: 0, y: -20 }}
          animate={{ opacity: 1, y: 0 }}
          className="flex flex-col md:flex-row md:items-center justify-between mb-8"
        >
          <div className="flex items-center gap-4 mb-4 md:mb-0">
            <div className="p-3 bg-gradient-to-br from-cyan-500 to-violet-500 rounded-2xl shadow-lg shadow-cyan-500/25">
              <LayoutDashboard className="w-8 h-8 text-white" />
            </div>
            <div>
              <h1 className="text-3xl font-bold text-white">Tableau de bord</h1>
              <p className="text-slate-400">Vue d'ensemble des performances</p>
            </div>
          </div>
          
          <Button
            onClick={() => refetch()}
            variant="outline"
            className="bg-slate-800/50 border-slate-700 text-slate-300 hover:bg-slate-800 hover:text-white"
          >
            <RefreshCw className="w-4 h-4 mr-2" />
            Actualiser
          </Button>
        </motion.div>
        
        {/* Stats Cards */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
          <StatsCard
            title="MTTR Global"
            value={`${stats.globalMTTR.toFixed(1)}h`}
            subtitle="Temps moyen de résolution"
            icon={Clock}
            color="cyan"
            trend="down"
            trendValue="-12%"
          />
          <StatsCard
            title="Tickets Ouverts"
            value={stats.open}
            subtitle={`sur ${stats.total} au total`}
            icon={Ticket}
            color="violet"
          />
          <StatsCard
            title="Taux SLA"
            value={`${stats.slaPercentage}%`}
            subtitle="de conformité"
            icon={Activity}
            color="emerald"
            trend={stats.slaPercentage >= 90 ? 'up' : 'down'}
            trendValue={stats.slaPercentage >= 90 ? '+5%' : '-3%'}
          />
          <StatsCard
            title="Critiques"
            value={stats.criticalCount}
            subtitle="tickets urgents"
            icon={AlertTriangle}
            color="rose"
          />
        </div>
        
        {/* Main Charts */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-8">
          <PriorityChart data={stats.byPriority} />
          <SLAGauge 
            percentage={stats.slaPercentage} 
            respected={stats.slaRespected}
            violated={stats.slaViolated}
          />
        </div>
        
        {/* MTTR Chart & Recent Tickets */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <MTTRChart 
            mttrByPriority={stats.mttrByPriority}
            globalMTTR={stats.globalMTTR}
          />
          <RecentTickets tickets={tickets} />
        </div>
      </div>
    </div>
  );
}