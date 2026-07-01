import React, { useState, useEffect } from 'react';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';
import { Activity, ShieldAlert, ShieldCheck, Server } from 'lucide-react';
import './index.css';

const API_BASE_URL = 'http://127.0.0.1:8000';

function App() {
  const [stats, setStats] = useState({ total: 0, malicious: 0, normal: 0 });
  const [logs, setLogs] = useState([]);
  const [chartData, setChartData] = useState([]);

  // Poll API for real-time updates
  useEffect(() => {
    const fetchData = async () => {
      try {
        const [statsRes, logsRes] = await Promise.all([
          fetch(`${API_BASE_URL}/stats`),
          fetch(`${API_BASE_URL}/logs`)
        ]);
        
        if (statsRes.ok) {
          const statsData = await statsRes.json();
          setStats(statsData);
          
          // Update chart data
          setChartData(prev => {
            const newData = [...prev, { time: new Date().toLocaleTimeString(), malicious: statsData.malicious, normal: statsData.normal }];
            return newData.slice(-15); // Keep last 15 data points
          });
        }
        
        if (logsRes.ok) {
          const logsData = await logsRes.json();
          setLogs(logsData.logs.slice(0, 8)); // Show top 8 logs
        }
      } catch (err) {
        console.error("Error fetching data from API", err);
      }
    };

    fetchData();
    const interval = setInterval(fetchData, 1000);
    return () => clearInterval(interval);
  }, []);

  return (
    <div className="min-h-screen bg-[#0f172a] text-slate-200 p-8">
      {/* Header */}
      <header className="flex items-center justify-between mb-8">
        <div>
          <h1 className="text-4xl font-bold text-transparent bg-clip-text bg-gradient-to-r from-blue-400 to-indigo-500 flex items-center gap-3">
            <ShieldAlert className="w-10 h-10 text-blue-500 animate-pulse-slow" />
            NIDS Sentinel
          </h1>
          <p className="text-slate-400 mt-2 ml-1">AI-Powered Network Intrusion Detection</p>
        </div>
        <div className="flex items-center gap-4">
          <div className="flex items-center gap-2 glass-panel px-4 py-2 rounded-full">
            <div className="w-3 h-3 rounded-full bg-emerald-500 animate-pulse"></div>
            <span className="text-sm font-medium">System Online</span>
          </div>
        </div>
      </header>

      {/* Stats Cards */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
        <div className="glass-panel p-6 rounded-2xl flex items-center justify-between border border-slate-700/50 hover:border-blue-500/50 transition-colors">
          <div>
            <p className="text-sm text-slate-400 mb-1">Total Packets Analyzed</p>
            <h3 className="text-3xl font-bold text-white glow-text">{stats.total.toLocaleString()}</h3>
          </div>
          <div className="w-12 h-12 rounded-full bg-blue-500/20 flex items-center justify-center">
            <Activity className="w-6 h-6 text-blue-400" />
          </div>
        </div>
        
        <div className="glass-panel p-6 rounded-2xl flex items-center justify-between border border-slate-700/50 hover:border-emerald-500/50 transition-colors">
          <div>
            <p className="text-sm text-slate-400 mb-1">Normal Traffic</p>
            <h3 className="text-3xl font-bold text-emerald-400">{stats.normal.toLocaleString()}</h3>
          </div>
          <div className="w-12 h-12 rounded-full bg-emerald-500/20 flex items-center justify-center">
            <ShieldCheck className="w-6 h-6 text-emerald-400" />
          </div>
        </div>

        <div className={`glass-panel p-6 rounded-2xl flex items-center justify-between border transition-all duration-300 ${stats.malicious > 0 ? 'border-red-500/50 glow-destructive' : 'border-slate-700/50 hover:border-red-500/50'}`}>
          <div>
            <p className="text-sm text-slate-400 mb-1">Threats Detected</p>
            <h3 className="text-3xl font-bold text-red-500">{stats.malicious.toLocaleString()}</h3>
          </div>
          <div className="w-12 h-12 rounded-full bg-red-500/20 flex items-center justify-center">
            <ShieldAlert className="w-6 h-6 text-red-500" />
          </div>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        {/* Chart */}
        <div className="lg:col-span-2 glass-panel p-6 rounded-2xl border border-slate-700/50">
          <h2 className="text-xl font-semibold mb-6 flex items-center gap-2">
            <Activity className="w-5 h-5 text-indigo-400" />
            Live Traffic Analysis
          </h2>
          <div className="h-80 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={chartData}>
                <CartesianGrid strokeDasharray="3 3" stroke="#334155" vertical={false} />
                <XAxis dataKey="time" stroke="#94a3b8" fontSize={12} tickMargin={10} />
                <YAxis stroke="#94a3b8" fontSize={12} />
                <Tooltip 
                  contentStyle={{ backgroundColor: '#1e293b', border: '1px solid #334155', borderRadius: '8px' }}
                  itemStyle={{ color: '#f8fafc' }}
                />
                <Line type="monotone" dataKey="normal" stroke="#10b981" strokeWidth={3} dot={false} name="Normal" />
                <Line type="monotone" dataKey="malicious" stroke="#ef4444" strokeWidth={3} dot={false} name="Malicious" />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Live Alerts Feed */}
        <div className="glass-panel p-6 rounded-2xl border border-slate-700/50 flex flex-col h-[420px]">
          <h2 className="text-xl font-semibold mb-4 flex items-center gap-2">
            <Server className="w-5 h-5 text-blue-400" />
            Recent Intercepts
          </h2>
          <div className="flex-1 overflow-y-auto pr-2 space-y-3 custom-scrollbar">
            {logs.length === 0 ? (
              <div className="h-full flex items-center justify-center text-slate-500">Waiting for traffic...</div>
            ) : (
              logs.map((log, i) => (
                <div key={i} className={`p-4 rounded-xl border animate-slide-in ${
                  log.prediction === 'Malicious' 
                    ? 'bg-red-500/10 border-red-500/30' 
                    : 'bg-emerald-500/5 border-emerald-500/20'
                }`}>
                  <div className="flex justify-between items-start mb-2">
                    <span className={`text-xs font-bold px-2 py-1 rounded-md ${
                      log.prediction === 'Malicious' ? 'bg-red-500/20 text-red-400' : 'bg-emerald-500/20 text-emerald-400'
                    }`}>
                      {log.prediction.toUpperCase()}
                    </span>
                    <span className="text-xs text-slate-400">
                      {new Date(log.timestamp).toLocaleTimeString()}
                    </span>
                  </div>
                  <div className="text-sm font-mono text-slate-300">
                    Protocol: {log.features.protocol_type} <br/>
                    Service: {log.features.service} <br/>
                    Flag: {log.features.flag} <br/>
                    Bytes: {log.features.src_bytes} → {log.features.dst_bytes}
                  </div>
                </div>
              ))
            )}
          </div>
        </div>
      </div>
    </div>
  );
}

export default App;
