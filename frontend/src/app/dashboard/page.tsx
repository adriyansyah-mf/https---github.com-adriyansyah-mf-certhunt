'use client';

import { useEffect, useState } from 'react';
import { useRouter } from 'next/navigation';
import Navbar from '@/components/Navbar';
import { authAPI, searchAPI } from '@/lib/api';
import { FiUser, FiMail, FiClock, FiSearch } from 'react-icons/fi';
import { formatDistanceToNow } from 'date-fns';

interface User {
  id: number;
  email: string;
  username: string;
  created_at: string;
}

interface SearchHistory {
  id: number;
  query: string;
  results_count: number;
  search_time_ms: number;
  created_at: string;
}

export default function DashboardPage() {
  const router = useRouter();
  const [user, setUser] = useState<User | null>(null);
  const [searchHistory, setSearchHistory] = useState<SearchHistory[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    const token = localStorage.getItem('token');
    if (!token) {
      router.push('/login');
      return;
    }

    try {
      const [userRes, historyRes] = await Promise.all([
        authAPI.getMe(),
        searchAPI.getHistory(20),
      ]);
      setUser(userRes.data);
      setSearchHistory(historyRes.data);
    } catch (error) {
      console.error('Error loading dashboard:', error);
      localStorage.removeItem('token');
      router.push('/login');
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
    <div>
        <Navbar />
        <main className="min-h-screen flex items-center justify-center">
          <div className="text-xl">Loading...</div>
        </main>
  </div>
  );
  }

  if (!user) return null;

  return (
    <div>
      <Navbar />
      <main className="min-h-screen container mx-auto px-4 py-8">
        <div className="max-w-4xl mx-auto">
          <h1 className="text-4xl font-bold mb-8">Dashboard</h1>

          {/* User Info Card */}
          <div className="bg-dark-card border border-dark-border rounded-lg p-6 mb-8">
            <h2 className="text-2xl font-bold mb-4">Profile</h2>
            <div className="space-y-3">
              <div className="flex items-center space-x-3 text-gray-400">
                <FiUser />
                <span>Username: <span className="text-white">{user.username}</span></span>
              </div>
              <div className="flex items-center space-x-3 text-gray-400">
                <FiMail />
                <span>Email: <span className="text-white">{user.email}</span></span>
              </div>
              <div className="flex items-center space-x-3 text-gray-400">
                <FiClock />
                <span>
                  Member since{' '}
                  {formatDistanceToNow(new Date(user.created_at), { addSuffix: true })}
                </span>
              </div>
            </div>
          </div>

          {/* Search History */}
          <div className="bg-dark-card border border-dark-border rounded-lg p-6">
            <h2 className="text-2xl font-bold mb-4">Search History</h2>
            {searchHistory.length === 0 ? (
              <div className="text-gray-400 text-center py-8">
                No search history yet. Try searching for some certificates!
            </div>
            ) : (
              <div className="space-y-3">
                {searchHistory.map((item) => (
                  <div
                    key={item.id}
                    className="bg-dark-bg border border-dark-border rounded-lg p-4 hover:border-blue-500 transition"
                  >
                    <div className="flex items-start justify-between">
                      <div className="flex-1">
                        <div className="flex items-center space-x-2 mb-2">
                          <FiSearch className="text-blue-400" />
                          <code className="text-blue-400 font-mono">{item.query}</code>
                        </div>
                        <div className="text-sm text-gray-400 space-x-4">
                          <span>{item.results_count} results</span>
                          <span>{item.search_time_ms}ms</span>
                          <span>
                            {formatDistanceToNow(new Date(item.created_at), {
                              addSuffix: true,
                            })}
                          </span>
                        </div>
                      </div>
                    </div>
                </div>
                ))}
            </div>
            )}
          </div>
        </div>
      </main>
  </div>
  );
}
