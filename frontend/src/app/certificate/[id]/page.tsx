'use client';

import { useEffect, useState } from 'react';
import { useParams, useRouter } from 'next/navigation';
import Navbar from '@/components/Navbar';
import { certificatesAPI } from '@/lib/api';
import { formatDistanceToNow } from 'date-fns';
import { FiClock, FiUser, FiGlobe, FiServer, FiArrowLeft, FiCheckCircle, FiAlertCircle } from 'react-icons/fi';

interface Certificate {
  id: number;
  domain: string;
  all_domains?: string[];
  issuer: string;
  subject?: string;
  not_before?: string;
  not_after?: string;
  serial_number?: string;
  fingerprint?: string;
  is_wildcard: boolean;
  created_at: string;
  ip_address?: string;
  reverse_dns?: string[];
  domain_info?: any;
  enrichment_status?: string;
  enriched_at?: string;
}

export default function CertificateDetailPage() {
  const params = useParams();
  const router = useRouter();
  const [certificate, setCertificate] = useState<Certificate | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    const fetchCertificate = async () => {
      try {
        const id = params.id as string;
        const response = await certificatesAPI.getById(parseInt(id));
        setCertificate(response.data);
      } catch (err: any) {
        setError(err.response?.data?.detail || 'Failed to load certificate');
        console.error('Error loading certificate:', err);
      } finally {
        setLoading(false);
      }
    };

    if (params.id) {
      fetchCertificate();
    }
  }, [params.id]);

  if (loading) {
    return (
      <div>
        <Navbar />
        <main className="min-h-screen container mx-auto px-4 py-8">
          <div className="text-center py-12">
            <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-500 mx-auto"></div>
            <p className="mt-4 text-gray-400">Loading certificate...</p>
          </div>
        </main>
      </div>
    );
  }

  if (error || !certificate) {
    return (
      <div>
        <Navbar />
        <main className="min-h-screen container mx-auto px-4 py-8">
          <div className="max-w-4xl mx-auto">
            <button
              onClick={() => router.back()}
              className="flex items-center space-x-2 text-gray-400 hover:text-white mb-6"
            >
              <FiArrowLeft />
              <span>Back</span>
            </button>
            <div className="bg-red-900/20 border border-red-900 rounded-lg p-8 text-center">
              <FiAlertCircle className="text-5xl text-red-400 mx-auto mb-4" />
              <h2 className="text-2xl font-bold text-red-400 mb-2">Certificate Not Found</h2>
              <p className="text-gray-400">{error || 'The certificate you are looking for does not exist.'}</p>
            </div>
          </div>
        </main>
      </div>
    );
  }

  return (
    <div>
      <Navbar />
      <main className="min-h-screen container mx-auto px-4 py-8">
        <div className="max-w-4xl mx-auto">
          {/* Back Button */}
          <button
            onClick={() => router.back()}
            className="flex items-center space-x-2 text-gray-400 hover:text-white mb-6 transition"
          >
            <FiArrowLeft />
            <span>Back</span>
          </button>

          {/* Header */}
          <div className="bg-dark-card border border-dark-border rounded-lg p-6 mb-6">
            <div className="flex items-start justify-between mb-4">
              <div>
                <h1 className="text-3xl font-bold text-blue-400 mb-2">{certificate.domain}</h1>
                <p className="text-gray-400">Certificate ID: {certificate.id}</p>
              </div>
              {certificate.is_wildcard && (
                <span className="px-3 py-1 text-sm rounded bg-purple-900 text-purple-200">
                  Wildcard
                </span>
              )}
            </div>

            <div className="flex flex-wrap gap-4 text-sm text-gray-400">
              <div className="flex items-center space-x-2">
                <FiClock />
                <span>Added {formatDistanceToNow(new Date(certificate.created_at), { addSuffix: true })}</span>
              </div>
              <div className="flex items-center space-x-2">
                <FiUser />
                <span>{certificate.issuer || 'Unknown Issuer'}</span>
              </div>
            </div>
          </div>

          {/* Enrichment Status */}
          {certificate.enrichment_status && (
            <div className={`border rounded-lg p-4 mb-6 ${
              certificate.enrichment_status === 'completed'
                ? 'bg-green-900/20 border-green-900'
                : certificate.enrichment_status === 'failed'
                ? 'bg-red-900/20 border-red-900'
                : 'bg-yellow-900/20 border-yellow-900'
            }`}>
              <div className="flex items-center justify-between">
                <div className="flex items-center space-x-2">
                  <FiCheckCircle className={
                    certificate.enrichment_status === 'completed' ? 'text-green-400' : 'text-yellow-400'
                  } />
                  <span className="font-semibold">
                    Enrichment Status: {certificate.enrichment_status}
                  </span>
                </div>
                {certificate.enriched_at && (
                  <span className="text-sm text-gray-400">
                    {formatDistanceToNow(new Date(certificate.enriched_at), { addSuffix: true })}
                  </span>
                )}
              </div>
            </div>
          )}

          {/* IP Address & Reverse DNS */}
          {(certificate.ip_address || certificate.reverse_dns) && (
            <div className="bg-dark-card border border-dark-border rounded-lg p-6 mb-6">
              <h2 className="text-xl font-bold mb-4 flex items-center space-x-2">
                <FiServer />
                <span>Network Information</span>
              </h2>

              {certificate.ip_address && (
                <div className="mb-4">
                  <label className="text-sm text-gray-400 block mb-1">IP Address</label>
                  <div className="font-mono text-lg text-blue-400">{certificate.ip_address}</div>
                </div>
              )}

              {certificate.reverse_dns && certificate.reverse_dns.length > 0 && (
                <div>
                  <label className="text-sm text-gray-400 block mb-2">Reverse DNS</label>
                  <div className="space-y-1">
                    {certificate.reverse_dns.map((dns, idx) => (
                      <div key={idx} className="font-mono text-sm bg-dark-bg px-3 py-2 rounded">
                        {dns}
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>
          )}

          {/* All Domains */}
          {certificate.all_domains && certificate.all_domains.length > 0 && (
            <div className="bg-dark-card border border-dark-border rounded-lg p-6 mb-6">
              <h2 className="text-xl font-bold mb-4 flex items-center space-x-2">
                <FiGlobe />
                <span>All Domains ({certificate.all_domains.length})</span>
              </h2>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-2 max-h-96 overflow-y-auto">
                {certificate.all_domains.map((domain, idx) => (
                  <div key={idx} className="font-mono text-sm bg-dark-bg px-3 py-2 rounded">
                    {domain}
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Certificate Details */}
          <div className="bg-dark-card border border-dark-border rounded-lg p-6 mb-6">
            <h2 className="text-xl font-bold mb-4">Certificate Details</h2>

            <div className="space-y-4">
              <div>
                <label className="text-sm text-gray-400 block mb-1">Subject</label>
                <div className="font-mono text-sm">{certificate.subject || 'N/A'}</div>
              </div>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div>
                  <label className="text-sm text-gray-400 block mb-1">Valid From</label>
                  <div className="text-sm">
                    {certificate.not_before
                      ? new Date(certificate.not_before).toLocaleString()
                      : 'N/A'}
                  </div>
                </div>
                <div>
                  <label className="text-sm text-gray-400 block mb-1">Valid Until</label>
                  <div className="text-sm">
                    {certificate.not_after
                      ? new Date(certificate.not_after).toLocaleString()
                      : 'N/A'}
                  </div>
                </div>
              </div>

              {certificate.serial_number && (
                <div>
                  <label className="text-sm text-gray-400 block mb-1">Serial Number</label>
                  <div className="font-mono text-sm break-all">{certificate.serial_number}</div>
                </div>
              )}

              {certificate.fingerprint && (
                <div>
                  <label className="text-sm text-gray-400 block mb-1">Fingerprint</label>
                  <div className="font-mono text-sm break-all">{certificate.fingerprint}</div>
                </div>
              )}
            </div>
          </div>

          {/* Domain Info (if available) */}
          {certificate.domain_info && (
            <div className="bg-dark-card border border-dark-border rounded-lg p-6">
              <h2 className="text-xl font-bold mb-4">Additional Information</h2>
              <pre className="text-sm bg-dark-bg p-4 rounded overflow-x-auto">
                {JSON.stringify(certificate.domain_info, null, 2)}
              </pre>
            </div>
          )}
        </div>
      </main>
    </div>
  );
}
