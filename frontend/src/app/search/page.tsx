'use client';

import { useState } from 'react';
import Navbar from '@/components/Navbar';
import { searchAPI } from '@/lib/api';
import { FiSearch, FiLoader } from 'react-icons/fi';
import { formatDistanceToNow } from 'date-fns';
import Link from 'next/link';

interface Certificate {
  id: number;
  domain: string;
  all_domains?: string[];
  issuer: string;
  is_wildcard: boolean;
  created_at: string;
}

interface SearchResult {
  total: number;
  page: number;
  page_size: number;
  results: Certificate[];
  search_time_ms: number;
}

export default function SearchPage() {
  const [query, setQuery] = useState('');
  const [results, setResults] = useState<SearchResult | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const handleSearch = async (e?: React.FormEvent, page = 1) => {
    e?.preventDefault();
    if (!query.trim()) return;

    setLoading(true);
    setError('');

    try {
      const response = await searchAPI.search({
        query,
        page,
        page_size: 20,
      });
      setResults(response.data);
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Search failed. Please try again.');
      console.error('Search error:', err);
    } finally {
      setLoading(false);
    }
  };

  const handlePageChange = (newPage: number) => {
    handleSearch(undefined, newPage);
  };

  return (
    <div>
      <Navbar />
      <main className="min-h-screen container mx-auto px-4 py-8">
        <div className="max-w-4xl mx-auto">
          <h1 className="text-4xl font-bold mb-8">Search Certificates</h1>

          {/* Search Form */}
          <form onSubmit={handleSearch} className="mb-8">
            <div className="flex gap-2">
              <input
                type="text"
                value={query}
                onChange={(e) => setQuery(e.target.value)}
                placeholder="Try: domain:example.com or issuer:LetsEncrypt"
                className="flex-1 bg-dark-card border border-dark-border rounded-lg px-4 py-3 focus:outline-none focus:border-blue-500"
              />
              <button
                type="submit"
                disabled={loading}
                className="bg-blue-600 hover:bg-blue-700 px-6 py-3 rounded-lg font-semibold transition disabled:opacity-50 flex items-center space-x-2"
              >
                {loading ? <FiLoader className="animate-spin" /> : <FiSearch />}
                <span>Search</span>
              </button>
            </div>
          </form>

          {/* Search Operators Help */}
          <div className="bg-dark-card border border-dark-border rounded-lg p-4 mb-8">
            <h3 className="font-semibold mb-2">Search Operators:</h3>
            <div className="flex flex-wrap gap-2 text-sm">
              <span className="operator-badge">domain:example.com</span>
              <span className="operator-badge">subdomain:*.example.com</span>
              <span className="operator-badge">issuer:"Let's Encrypt"</span>
              <span className="operator-badge">wildcard:true</span>
              <span className="operator-badge">date:2024-01-01..2024-12-31</span>
            </div>
          </div>

          {/* Error Message */}
          {error && (
            <div className="bg-red-900/20 border border-red-900 rounded-lg p-4 mb-8 text-red-400">
              {error}
            </div>
          )}

          {/* Results */}
          {results && (
            <div className="animate-fadeIn">
              <div className="flex items-center justify-between mb-4">
                <div className="text-gray-400">
                  Found {results.total.toLocaleString()} results in {results.search_time_ms}ms
                </div>
              </div>

              {results.results.length === 0 ? (
                <div className="bg-dark-card border border-dark-border rounded-lg p-8 text-center text-gray-400">
                  No results found. Try a different query.
                </div>
              ) : (
                <div>
                  <div className="space-y-4 mb-8">
                    {results.results.map((cert) => (
                      <div
                        key={cert.id}
                        className="bg-dark-card border border-dark-border rounded-lg p-4 hover:border-blue-500 transition"
                      >
                        <div className="flex items-start justify-between mb-2">
                          <Link
                            href={`/certificate/${cert.id}`}
                            className="text-xl font-semibold text-blue-400 hover:text-blue-300"
                          >
                            {cert.domain}
                          </Link>
                          {cert.is_wildcard && (
                            <span className="px-2 py-1 text-xs rounded bg-purple-900 text-purple-200">
                              Wildcard
                            </span>
                          )}
                        </div>
                        <div className="text-sm text-gray-400 space-y-1">
                          <div>Issuer: {cert.issuer || 'Unknown'}</div>
                          {cert.all_domains && cert.all_domains.length > 1 && (
                            <div>
                              Also includes: {cert.all_domains.slice(1, 4).join(', ')}
                              {cert.all_domains.length > 4 && ` +${cert.all_domains.length - 4} more`}
                            </div>
                          )}
                          <div>
                            Added {formatDistanceToNow(new Date(cert.created_at), { addSuffix: true })}
                          </div>
                        </div>
                      </div>
                    ))}
                  </div>

                  {/* Pagination */}
                  {results.total > results.page_size && (
                    <div className="flex items-center justify-center space-x-2">
                      <button
                        onClick={() => handlePageChange(results.page - 1)}
                        disabled={results.page === 1}
                        className="px-4 py-2 bg-dark-card border border-dark-border rounded-lg hover:border-blue-500 disabled:opacity-50 disabled:cursor-not-allowed"
                      >
                        Previous
                      </button>
                      <span className="px-4 py-2">
                        Page {results.page} of {Math.ceil(results.total / results.page_size)}
                      </span>
                      <button
                        onClick={() => handlePageChange(results.page + 1)}
                        disabled={results.page >= Math.ceil(results.total / results.page_size)}
                        className="px-4 py-2 bg-dark-card border border-dark-border rounded-lg hover:border-blue-500 disabled:opacity-50 disabled:cursor-not-allowed"
                      >
                        Next
                      </button>
                    </div>
                  )}
                </div>
              )}
            </div>
          )}
        </div>
      </main>
    </div>
  );
}
