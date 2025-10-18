'use client';

import React, { useEffect, useState } from 'react';
import { useRouter } from 'next/navigation';
import Navbar from '@/components/Navbar';
import Link from 'next/link';

type Health = {
  status: string;
  redis: boolean;
  elasticsearch: boolean;
  totals?: { certificates: number; users: number };
};

export default function AdminPage() {
  const router = useRouter();
  const [health, setHealth] = useState<Health | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string>('');
  const [tab, setTab] = useState('health');
  const [users, setUsers] = useState<any[]>([]);
  const [usersTotal, setUsersTotal] = useState(0);
  const [usersPage, setUsersPage] = useState(1);
  const [usersQuery, setUsersQuery] = useState('');
  const [analytics, setAnalytics] = useState<any | null>(null);
  const [services, setServices] = useState<{redis:boolean; elasticsearch:boolean} | null>(null);

  useEffect(() => {
    const load = async () => {
      setLoading(true);
      setError('');
      const token = localStorage.getItem('token');
      if (!token) {
        router.push('/login');
        return;
      }
      try {
        const res = await fetch(`${process.env.NEXT_PUBLIC_API_URL}/api/v1/admin/health`, {
          headers: { Authorization: `Bearer ${token}` },
        });
        const data = await res.json();
        setHealth(data);
        const [usersRes, analyticsRes, pingRes] = await Promise.all([
          fetch(`${process.env.NEXT_PUBLIC_API_URL}/api/v1/admin/users?page=1&page_size=20`, { headers: { Authorization: `Bearer ${token}` } }),
          fetch(`${process.env.NEXT_PUBLIC_API_URL}/api/v1/admin/analytics`, { headers: { Authorization: `Bearer ${token}` } }),
          fetch(`${process.env.NEXT_PUBLIC_API_URL}/api/v1/admin/ping`, { headers: { Authorization: `Bearer ${token}` } }),
        ]);
        const usersJson = await usersRes.json();
        setUsers(usersJson.results || []);
        setUsersTotal(usersJson.total || 0);
        setAnalytics(await analyticsRes.json());
        setServices(await pingRes.json());
      } catch (e: any) {
        setError(e?.message || 'Failed to load health');
      } finally {
        setLoading(false);
      }
    };
    load();
  }, []);

  return (
    <div>
      <Navbar />
      <main className="container mx-auto px-4 py-8">
        <div className="flex items-center justify-between mb-6">
          <h1 className="text-3xl font-bold">Admin Panel</h1>
          <Link href="/" className="text-blue-400 hover:text-blue-300">← Back</Link>
        </div>

        {loading && (
          <div className="bg-dark-card border border-dark-border rounded-lg p-6">Loading...</div>
        )}

        {error && (
          <div className="bg-red-900/20 border border-red-900 rounded-lg p-4 mb-6 text-red-400">{error}</div>
        )}

        {health && (
          <div>
            <div className="mb-6 flex items-center gap-2">
              <button onClick={() => setTab('health')} className={`px-3 py-1.5 rounded-full border ${tab==='health'?'border-blue-500 text-blue-300':'border-dark-border text-gray-400 hover:text-gray-200'}`}>Health</button>
              <button onClick={() => setTab('users')} className={`px-3 py-1.5 rounded-full border ${tab==='users'?'border-blue-500 text-blue-300':'border-dark-border text-gray-400 hover:text-gray-200'}`}>Users</button>
              <button onClick={() => setTab('analytics')} className={`px-3 py-1.5 rounded-full border ${tab==='analytics'?'border-blue-500 text-blue-300':'border-dark-border text-gray-400 hover:text-gray-200'}`}>Analytics</button>
              <button onClick={() => setTab('services')} className={`px-3 py-1.5 rounded-full border ${tab==='services'?'border-blue-500 text-blue-300':'border-dark-border text-gray-400 hover:text-gray-200'}`}>Services</button>
            </div>

            {tab === 'health' && (
              <>
                <div className="grid md:grid-cols-3 gap-4 mb-6">
                  <AdminCard title="API Status" value={health.status} ok={health.status === 'healthy'} />
                  <AdminCard title="Redis" value={health.redis ? 'connected' : 'disconnected'} ok={health.redis} />
                  <AdminCard title="Elasticsearch" value={health.elasticsearch ? 'connected' : 'disconnected'} ok={health.elasticsearch} />
                </div>
                {health.totals && (
                  <div className="bg-dark-card/70 backdrop-blur border border-dark-border rounded-xl p-5">
                    <div className="text-gray-400 text-sm mb-2">Totals</div>
                    <div className="grid grid-cols-2 gap-4">
                      <div>
                        <div className="text-2xl font-semibold">{health.totals.certificates.toLocaleString()}</div>
                        <div className="text-gray-400 text-sm">Certificates</div>
                      </div>
                      <div>
                        <div className="text-2xl font-semibold">{health.totals.users.toLocaleString()}</div>
                        <div className="text-gray-400 text-sm">Users</div>
                      </div>
                    </div>
                  </div>
                )}
              </>
            )}

            {tab === 'users' && (
              <div className="bg-dark-card/70 backdrop-blur border border-dark-border rounded-xl p-5">
                <div className="text-gray-300 font-semibold mb-3">Users</div>
                <div className="flex items-center gap-2 mb-3">
                  <input value={usersQuery} onChange={(e)=>setUsersQuery(e.target.value)} placeholder="Search email or username" className="bg-dark-card border border-dark-border rounded px-3 py-2 text-sm focus:outline-none" />
                  <button
                    onClick={async ()=>{
                      const token = localStorage.getItem('token');
                      if(!token) return;
                      const res = await fetch(`${process.env.NEXT_PUBLIC_API_URL}/api/v1/admin/users?q=${encodeURIComponent(usersQuery)}&page=1&page_size=20`, { headers: { Authorization: `Bearer ${token}` } });
                      const json = await res.json();
                      setUsers(json.results||[]);
                      setUsersTotal(json.total||0);
                      setUsersPage(1);
                    }}
                    className="px-3 py-2 bg-blue-600 hover:bg-blue-700 rounded text-sm"
                  >Search</button>
                </div>
                <div className="overflow-x-auto">
                  <table className="w-full text-sm">
                    <thead className="text-gray-400">
                      <tr>
                        <th className="text-left py-2">Email</th>
                        <th className="text-left py-2">Username</th>
                        <th className="text-left py-2">Active</th>
                        <th className="text-left py-2">Admin</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-dark-border/60">
                      {users.map((u) => (
                        <UserRow key={u.id} user={u} />
                      ))}
                    </tbody>
                  </table>
                </div>
                <div className="flex items-center justify-center gap-2 mt-3">
                  <button disabled={usersPage===1} onClick={async ()=>{
                    const token = localStorage.getItem('token');
                    if(!token) return;
                    const page = usersPage-1;
                    const res = await fetch(`${process.env.NEXT_PUBLIC_API_URL}/api/v1/admin/users?q=${encodeURIComponent(usersQuery)}&page=${page}&page_size=20`, { headers: { Authorization: `Bearer ${token}` } });
                    const json = await res.json();
                    setUsers(json.results||[]);
                    setUsersTotal(json.total||0);
                    setUsersPage(page);
                  }} className="px-3 py-1.5 bg-dark-card border border-dark-border rounded disabled:opacity-50">Prev</button>
                  <span className="text-sm text-gray-400">Page {usersPage} of {Math.max(1, Math.ceil(usersTotal/20))}</span>
                  <button disabled={usersPage>=Math.ceil(usersTotal/20)} onClick={async ()=>{
                    const token = localStorage.getItem('token');
                    if(!token) return;
                    const page = usersPage+1;
                    const res = await fetch(`${process.env.NEXT_PUBLIC_API_URL}/api/v1/admin/users?q=${encodeURIComponent(usersQuery)}&page=${page}&page_size=20`, { headers: { Authorization: `Bearer ${token}` } });
                    const json = await res.json();
                    setUsers(json.results||[]);
                    setUsersTotal(json.total||0);
                    setUsersPage(page);
                  }} className="px-3 py-1.5 bg-dark-card border border-dark-border rounded disabled:opacity-50">Next</button>
                </div>
              </div>
            )}

            {tab === 'analytics' && analytics && (
              <div className="grid md:grid-cols-3 gap-4">
                <AdminCard title="Users (total)" value={String(analytics?.users?.total ?? 0)} ok={true} />
                <AdminCard title="Users (7d)" value={String(analytics?.users?.new_last_7d ?? 0)} ok={true} />
                <AdminCard title="Certs (total)" value={String(analytics?.certificates?.total ?? 0)} ok={true} />
                <AdminCard title="Certs (today)" value={String(analytics?.certificates?.today ?? 0)} ok={true} />
                <AdminCard title="Certs (7d)" value={String(analytics?.certificates?.last_7d ?? 0)} ok={true} />
              </div>
            )}

            {tab === 'services' && services && (
              <div className="grid md:grid-cols-2 gap-4">
                <AdminCard title="Redis ping" value={services.redis ? 'ok' : 'down'} ok={services.redis} />
                <AdminCard title="Elasticsearch info" value={services.elasticsearch ? 'ok' : 'down'} ok={services.elasticsearch} />
              </div>
            )}
          </div>
        )}
      </main>
    </div>
  );
}

function AdminCard({ title, value, ok }: { title: string; value: string; ok: boolean }) {
  return (
    <div className="bg-dark-card/70 backdrop-blur border border-dark-border rounded-xl p-5">
      <div className="text-gray-400 text-sm mb-1">{title}</div>
      <div className={`text-xl font-semibold ${ok ? 'text-green-400' : 'text-red-400'}`}>{value}</div>
    </div>
  );
}

function UserRow({ user }: { user: any }) {
  const [isActive, setIsActive] = useState<boolean>(user.is_active);
  const [isSuper, setIsSuper] = useState<boolean>(user.is_superuser);

  const update = async (patch: any) => {
    const token = localStorage.getItem('token');
    if (!token) return;
    await fetch(`${process.env.NEXT_PUBLIC_API_URL}/api/v1/admin/users/${user.id}`, {
      method: 'PATCH',
      headers: {
        'Content-Type': 'application/json',
        Authorization: `Bearer ${token}`,
      },
      body: JSON.stringify(patch),
    });
  };

  return (
    <tr>
      <td className="py-2 pr-4">{user.email}</td>
      <td className="py-2 pr-4">{user.username}</td>
      <td className="py-2 pr-4">
        <input
          type="checkbox"
          checked={isActive}
          onChange={async (e) => {
            const v = e.target.checked;
            setIsActive(v);
            await update({ is_active: v });
          }}
        />
      </td>
      <td className="py-2 pr-4">
        <input
          type="checkbox"
          checked={isSuper}
          onChange={async (e) => {
            const v = e.target.checked;
            setIsSuper(v);
            await update({ is_superuser: v });
          }}
        />
      </td>
    </tr>
  );
}


