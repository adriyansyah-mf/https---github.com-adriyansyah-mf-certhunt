'use client';

import { useEffect, useState } from 'react';
import Link from 'next/link';
import Navbar from '@/components/Navbar';
import { certificatesAPI } from '@/lib/api';
import TiltCard from '@/components/TiltCard';
import { FiSearch, FiDatabase, FiUsers, FiTrendingUp, FiGlobe, FiShield } from 'react-icons/fi';
import { formatDistanceToNow } from 'date-fns';

interface Stats {
  total_certificates: number;
  total_users: number;
  certificates_today: number;
  certificates_this_week: number;
  unique_domains: number;
  wildcard_certificates: number;
}

interface Certificate {
  id: number;
  domain: string;
  issuer: string;
  is_wildcard: boolean;
  created_at: string;
}

export default function Home() {
  const [stats, setStats] = useState<Stats | null>(null);
  const [latestCerts, setLatestCerts] = useState<Certificate[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadData();
  }, []);

  async function loadData() {
    try {
      const [statsRes, certsRes] = await Promise.all([
        certificatesAPI.getStats(),
        certificatesAPI.getLatest(10),
      ]);
      setStats(statsRes.data);
      setLatestCerts(certsRes.data);
    } catch (error) {
      console.error('Error loading data:', error);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div>
      <Navbar />
      <main className="min-h-screen">
        <section className="relative overflow-hidden">
          {/* Animated gradient blobs for depth */}
          <div className="absolute -top-24 -left-24 h-72 w-72 rounded-full bg-blue-600/30 blur-3xl animate-pulse" />
          <div className="absolute -bottom-24 -right-24 h-72 w-72 rounded-full bg-purple-600/30 blur-3xl animate-pulse" />
          {/* Subtle radial backdrop */}
          <div className="absolute inset-0 opacity-20 pointer-events-none bg-[radial-gradient(ellipse_at_top,_var(--tw-gradient-stops))] from-blue-600 via-purple-600 to-transparent" />
          <div className="container mx-auto px-4 py-20">
            <div className="text-center max-w-4xl mx-auto">
              <h1 className="text-5xl font-extrabold tracking-tight mb-6 bg-gradient-to-r from-blue-500 to-purple-500 bg-clip-text text-transparent">
                Certificate Transparency Log Search
              </h1>
              <p className="text-xl text-gray-400 mb-10">
                Monitor and search certificate transparency logs in real-time with advanced query operators
              </p>

              {/* Glass demo cards with subtle 3D feel */}
              <div className="mx-auto mb-8 grid grid-cols-1 md:grid-cols-3 gap-4 max-w-4xl">
                <TiltCard>
                  <div className="bg-white/5 border border-white/10 rounded-2xl px-5 py-4 backdrop-blur transform-gpu will-change-transform">
                    <div className="text-sm text-gray-400 mb-1">Try</div>
                    <code className="text-blue-300">domain:example.com</code>
                  </div>
                </TiltCard>
                <TiltCard>
                  <div className="bg-white/5 border border-white/10 rounded-2xl px-5 py-4 backdrop-blur transform-gpu will-change-transform">
                    <div className="text-sm text-gray-400 mb-1">Filter</div>
                    <code className="text-purple-300">issuer:"Let's Encrypt"</code>
                  </div>
                </TiltCard>
                <TiltCard>
                  <div className="bg-white/5 border border-white/10 rounded-2xl px-5 py-4 backdrop-blur transform-gpu will-change-transform">
                    <div className="text-sm text-gray-400 mb-1">Range</div>
                    <code className="text-pink-300">date:2024-01-01..2024-12-31</code>
                  </div>
                </TiltCard>
              </div>

              <div className="flex items-center justify-center gap-3">
                <Link
                  href="/search"
                  className="inline-flex items-center space-x-2 bg-blue-600 hover:bg-blue-700 px-6 py-3 rounded-xl font-semibold transition transform-gpu hover:-translate-y-0.5 hover:shadow-lg"
                >
                  <FiSearch />
                  <span>Start Searching</span>
                </Link>
                <Link
                  href="#operators"
                  className="inline-flex items-center space-x-2 bg-white/5 border border-white/10 hover:bg-white/10 px-6 py-3 rounded-xl font-semibold transition"
                >
                  <span>Learn Operators</span>
                </Link>
              </div>
            </div>
          </div>
        </section>

        {stats && (
          <section className="container mx-auto px-4 py-12">
            <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-4">
              <StatCard icon={<FiDatabase />} label="Total Certificates" value={stats.total_certificates.toLocaleString()} />
              <StatCard icon={<FiUsers />} label="Users" value={stats.total_users.toLocaleString()} />
              <StatCard icon={<FiTrendingUp />} label="Today" value={stats.certificates_today.toLocaleString()} />
              <StatCard icon={<FiTrendingUp />} label="This Week" value={stats.certificates_this_week.toLocaleString()} />
              <StatCard icon={<FiGlobe />} label="Unique Domains" value={stats.unique_domains.toLocaleString()} />
              <StatCard icon={<FiShield />} label="Wildcard Certs" value={stats.wildcard_certificates.toLocaleString()} />
            </div>
          </section>
        )}

        {/* Features section removed for a cleaner, modern hero focus */}

        {/* Search Operators section removed */}

        {latestCerts.length > 0 && (
          <section className="container mx-auto px-4 py-12">
            <h2 className="text-2xl font-bold mb-6">Latest Certificates</h2>
            <div className="bg-dark-card/70 backdrop-blur border border-dark-border rounded-2xl overflow-hidden shadow-[0_10px_30px_rgba(0,0,0,0.25)]">
              <div className="overflow-x-auto">
                <table className="w-full">
                  <thead className="bg-dark-hover/60">
                    <tr>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-400 uppercase tracking-wider">
                        Domain
                      </th>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-400 uppercase tracking-wider">
                        Issuer
                      </th>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-400 uppercase tracking-wider">
                        Type
                      </th>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-400 uppercase tracking-wider">
                        Added
                      </th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-dark-border/60">
                    {latestCerts.map((cert) => (
                      <tr key={cert.id} className="transition transform-gpu hover:-translate-y-0.5 hover:bg-dark-hover/60">
                        <td className="px-6 py-4 whitespace-nowrap">
                          <Link href={`/certificate/${cert.id}`} className="text-blue-400 hover:text-blue-300">
                            {cert.domain}
                          </Link>
                        </td>
                        <td className="px-6 py-4 text-gray-400">{cert.issuer || 'Unknown'}</td>
                        <td className="px-6 py-4">
                          {cert.is_wildcard && (
                            <span className="px-2 py-1 text-xs rounded bg-purple-900 text-purple-200">
                              Wildcard
                            </span>
                          )}
                        </td>
                        <td className="px-6 py-4 text-gray-400">
                          {formatDistanceToNow(new Date(cert.created_at), { addSuffix: true })}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
            <div className="mt-4 text-center">
              <Link href="/search" className="text-blue-400 hover:text-blue-300">
                View All Certificates →
              </Link>
            </div>
          </section>
        )}
      </main>
    </div>
  );
}

function StatCard({ icon, label, value }: { icon: React.ReactNode; label: string; value: string }) {
  return (
    <div className="bg-dark-card border border-dark-border rounded-lg p-4 animate-fadeIn">
      <div className="flex items-center space-x-2 text-gray-400 mb-2">
        {icon}
        <span className="text-sm">{label}</span>
      </div>
      <div className="text-2xl font-bold">{value}</div>
    </div>
  );
}

function FeatureCard({ title, description, icon }: { title: string; description: string; icon: string }) {
  return (
    <div className="bg-dark-card border border-dark-border rounded-lg p-6 hover:border-blue-500 transition">
      <div className="text-4xl mb-4">{icon}</div>
      <h3 className="text-xl font-bold mb-2">{title}</h3>
      <p className="text-gray-400">{description}</p>
    </div>
  );
}

function OperatorExample({ operator, description }: { operator: string; description: string }) {
  return (
    <div className="flex items-start space-x-3">
      <code className="px-3 py-1 bg-dark-hover rounded text-blue-400 font-mono text-sm whitespace-nowrap">
        {operator}
      </code>
      <span className="text-gray-400 text-sm">{description}</span>
    </div>
  );
}
