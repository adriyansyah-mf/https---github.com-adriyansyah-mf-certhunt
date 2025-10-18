'use client';

import Link from 'next/link';
import Navbar from '@/components/Navbar';

export default function DocsPage() {
  return (
    <div>
      <Navbar />
      <main className="container mx-auto px-4 py-12">
        <div className="max-w-4xl mx-auto">
          <h1 className="text-4xl font-bold mb-6">Search Syntax</h1>
          <p className="text-gray-400 mb-8">
            CertHunt supports powerful operators to help you find exactly what you need. You can combine operators and use quotes
            for exact matches. Examples below can be pasted directly into the search box.
          </p>

          <section className="mb-10">
            <h2 className="text-2xl font-semibold mb-4">Core Operators</h2>
            <div className="space-y-3">
              <DocRow op="domain:example.com" desc="Match leaf/common name domains" />
              <DocRow op="subdomain:*.example.com" desc="Match subdomains using wildcard prefix" />
              <DocRow op={'issuer:"Let\'s Encrypt"'} desc="Filter by issuing Certificate Authority" />
              <DocRow op={'org:"Company Name"'} desc="Filter by Subject Organization (O)" />
              <DocRow op={'country:"US"'} desc="Filter by Subject Country (C)" />
              <DocRow op={'wildcard:true'} desc="Only show wildcard certificates" />
            </div>
          </section>

          <section className="mb-10">
            <h2 className="text-2xl font-semibold mb-4">Date and Range</h2>
            <div className="space-y-3">
              <DocRow op={'date:2024-01-01..2024-12-31'} desc="Creation date between two days (inclusive)" />
              <DocRow op={'date:>=2024-01-01'} desc="Creation date on or after a day" />
              <DocRow op={'date:<=2024-06-30'} desc="Creation date on or before a day" />
            </div>
          </section>

          <section className="mb-10">
            <h2 className="text-2xl font-semibold mb-4">Combining Operators</h2>
            <div className="space-y-3">
              <DocRow op={'domain:example.com issuer:"Let\'s Encrypt"'} desc="AND by default when space-separated" />
              <DocRow op={'domain:example.com OR domain:example.org'} desc="Use OR to broaden matches" />
              <DocRow op={'domain:example.com -wildcard:true'} desc="Minus to exclude terms or filters" />
            </div>
          </section>

          <section className="mb-10">
            <h2 className="text-2xl font-semibold mb-4">Wildcards & Exact</h2>
            <div className="space-y-3">
              <DocRow op={'"mail.example.com"'} desc="Exact match a full string with quotes" />
              <DocRow op={'subdomain:*.internal.example.com'} desc="Prefix wildcard for subdomain matching" />
            </div>
          </section>

          <div className="mt-10">
            <Link href="/search" className="text-blue-400 hover:text-blue-300">Go to Search →</Link>
          </div>
        </div>
      </main>
    </div>
  );
}

function DocRow({ op, desc }: { op: string; desc: string }) {
  return (
    <div className="flex items-start gap-3">
      <code className="px-3 py-1 bg-dark-hover border border-dark-border rounded text-blue-400 font-mono text-sm whitespace-pre">
        {op}
      </code>
      <span className="text-gray-400 text-sm leading-7">{desc}</span>
    </div>
  );
}


