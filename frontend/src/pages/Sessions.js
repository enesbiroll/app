import React, { useState, useEffect } from 'react';
import { getSessions } from '../services/api';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { toast } from 'sonner';

const Sessions = () => {
  const [sessions, setSessions] = useState([]);
  const [loading, setLoading] = useState(true);
  const [activeOnly, setActiveOnly] = useState(true);

  useEffect(() => {
    fetchSessions();
  }, [activeOnly]);

  const fetchSessions = async () => {
    try {
      const data = await getSessions(activeOnly);
      setSessions(data);
    } catch (error) {
      toast.error('Failed to load sessions');
    } finally {
      setLoading(false);
    }
  };

  const formatDuration = (seconds) => {
    if (!seconds) return '-';
    const hours = Math.floor(seconds / 3600);
    const minutes = Math.floor((seconds % 3600) / 60);
    return `${hours}h ${minutes}m`;
  };

  const formatBytes = (bytes) => {
    if (!bytes) return '-';
    const gb = (bytes / (1024 * 1024 * 1024)).toFixed(2);
    return `${gb} GB`;
  };

  if (loading) {
    return <div className="flex items-center justify-center h-64"><div className="text-slate-400">Loading...</div></div>;
  }

  return (
    <div className="space-y-6" data-testid="sessions-page">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-3xl font-bold text-white mb-2">RADIUS Sessions</h2>
          <p className="text-slate-400">Active authentication sessions</p>
        </div>
        
        <Button
          onClick={() => setActiveOnly(!activeOnly)}
          variant="outline"
          className="border-slate-600 text-slate-300 hover:bg-slate-700"
        >
          {activeOnly ? 'Show All Sessions' : 'Show Active Only'}
        </Button>
      </div>

      <Card className="bg-slate-800/50 border-slate-700 backdrop-blur">
        <CardHeader>
          <CardTitle className="text-white">Sessions ({sessions.length})</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="overflow-x-auto">
            <table className="w-full">
              <thead>
                <tr className="border-b border-slate-700">
                  <th className="text-left py-3 px-4 text-slate-300 font-medium">Username</th>
                  <th className="text-left py-3 px-4 text-slate-300 font-medium">MAC Address</th>
                  <th className="text-left py-3 px-4 text-slate-300 font-medium">IP Address</th>
                  <th className="text-left py-3 px-4 text-slate-300 font-medium">Duration</th>
                  <th className="text-left py-3 px-4 text-slate-300 font-medium">Data Usage</th>
                  <th className="text-left py-3 px-4 text-slate-300 font-medium">Status</th>
                </tr>
              </thead>
              <tbody>
                {sessions.map((session) => (
                  <tr key={session.id} className="border-b border-slate-700/50 hover:bg-slate-700/30">
                    <td className="py-3 px-4 text-white font-medium">{session.username || '-'}</td>
                    <td className="py-3 px-4 text-slate-300 font-mono text-sm">{session.mac_address}</td>
                    <td className="py-3 px-4 text-slate-300 font-mono text-sm">{session.ip_address || '-'}</td>
                    <td className="py-3 px-4 text-slate-300">{formatDuration(session.session_duration)}</td>
                    <td className="py-3 px-4 text-slate-300">
                      {session.input_octets ? (
                        <div className="text-xs">
                          <div>↑ {formatBytes(session.output_octets)}</div>
                          <div>↓ {formatBytes(session.input_octets)}</div>
                        </div>
                      ) : '-'}
                    </td>
                    <td className="py-3 px-4">
                      <span className={`px-2 py-1 rounded-full text-xs font-medium border ${
                        session.status === 'active'
                          ? 'bg-emerald-500/20 text-emerald-400 border-emerald-500/30'
                          : 'bg-slate-500/20 text-slate-400 border-slate-500/30'
                      }`}>
                        {session.status}
                      </span>
                    </td>
                  </tr>
                ))}
                
                {sessions.length === 0 && (
                  <tr>
                    <td colSpan="6" className="py-12 text-center text-slate-400">No sessions found</td>
                  </tr>
                )}
              </tbody>
            </table>
          </div>
        </CardContent>
      </Card>
    </div>
  );
};

export default Sessions;