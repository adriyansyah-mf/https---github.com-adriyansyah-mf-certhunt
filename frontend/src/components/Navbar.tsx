'use client';

import Link from 'next/link';
import { usePathname, useRouter } from 'next/navigation';
import { FiSearch, FiHome, FiLogIn, FiLogOut, FiUser } from 'react-icons/fi';
import { useEffect, useState } from 'react';

export default function Navbar() {
  const pathname = usePathname();
  const router = useRouter();
  const [isLoggedIn, setIsLoggedIn] = useState(false);
  const [isAdmin, setIsAdmin] = useState(false);
  const [isScrolled, setIsScrolled] = useState(false);

  useEffect(() => {
    const token = localStorage.getItem('token');
    setIsLoggedIn(!!token);
    if (token) {
      try {
        const payload = JSON.parse(atob(token.split('.')[1] || ''));
        setIsAdmin(!!payload.is_superuser);
      } catch {
        setIsAdmin(false);
      }
    } else {
      setIsAdmin(false);
    }
  }, [pathname]);

  useEffect(() => {
    const onScroll = () => setIsScrolled(window.scrollY > 4);
    onScroll();
    window.addEventListener('scroll', onScroll, { passive: true });
    return () => window.removeEventListener('scroll', onScroll);
  }, []);

  const handleLogout = () => {
    localStorage.removeItem('token');
    setIsLoggedIn(false);
    router.push('/');
  };

  return (
    <nav className={`sticky top-0 z-50 backdrop-blur supports-[backdrop-filter]:bg-dark-card/60 bg-dark-card/80 border-b border-dark-border transition-shadow ${
      isScrolled ? 'shadow-[0_8px_30px_rgba(0,0,0,0.25)]' : ''
    }`}>
      <div className="container mx-auto px-4">
        <div className="flex items-center justify-between h-16">
          {/* Logo */}
          <Link href="/" className="flex items-center space-x-2">
            <div className="text-2xl font-extrabold tracking-tight">
              <span className="bg-gradient-to-r from-blue-500 to-purple-500 bg-clip-text text-transparent">Cert</span>
              <span className="text-gray-100">Hunt</span>
            </div>
          </Link>

          {/* Navigation Links */}
          <div className="flex items-center space-x-2 bg-white/5 border border-white/10 rounded-full px-2 py-1 backdrop-saturate-150">
            <Link
              href="/"
              className={`flex items-center space-x-2 rounded-full px-3 py-1.5 transition ${
                pathname === '/' ? 'bg-white/10 text-white' : 'hover:bg-white/10 hover:text-blue-300'
              }`}
            >
              <FiHome />
              <span>Home</span>
            </Link>

            <Link
              href="/search"
              className={`flex items-center space-x-2 rounded-full px-3 py-1.5 transition ${
                pathname === '/search' ? 'bg-white/10 text-white' : 'hover:bg-white/10 hover:text-blue-300'
              }`}
            >
              <FiSearch />
              <span>Search</span>
            </Link>

            <Link
              href="/docs"
              className={`flex items-center space-x-2 rounded-full px-3 py-1.5 transition ${
                pathname === '/docs' ? 'bg-white/10 text-white' : 'hover:bg-white/10 hover:text-blue-300'
              }`}
            >
              <span>Docs</span>
            </Link>

            {isLoggedIn ? (
              <div className="flex items-center space-x-2">
                <Link
                  href="/dashboard"
                  className={`flex items-center space-x-2 rounded-full px-3 py-1.5 transition ${
                    pathname === '/dashboard' ? 'bg-white/10 text-white' : 'hover:bg-white/10 hover:text-blue-300'
                  }`}
                >
                  <FiUser />
                  <span>Dashboard</span>
                </Link>
                {isAdmin && (
                  <Link
                    href="/admin"
                    className={`hidden md:flex items-center space-x-2 rounded-full px-3 py-1.5 transition ${
                      pathname === '/admin' ? 'bg-white/10 text-white' : 'hover:bg-white/10 hover:text-blue-300'
                    }`}
                  >
                    <span>Admin</span>
                  </Link>
                )}
                <button
                  onClick={handleLogout}
                  className="flex items-center space-x-2 rounded-full px-3 py-1.5 hover:bg-red-500/10 text-red-300 transition"
                >
                  <FiLogOut />
                  <span>Logout</span>
                </button>
              </div>
            ) : (
              <Link
                href="/login"
                className={`flex items-center space-x-2 rounded-full px-3 py-1.5 transition ${
                  pathname === '/login' ? 'bg-white/10 text-white' : 'hover:bg-white/10 hover:text-blue-300'
                }`}
              >
                <FiLogIn />
                <span>Login</span>
              </Link>
            )}
          </div>

          {/* CTA */}
          <div className="hidden md:block">
            <Link
              href="/search"
              className="inline-flex items-center space-x-2 rounded-full px-4 py-2 border border-white/10 bg-white/5 hover:bg-white/10 transition"
            >
              <FiSearch />
              <span className="font-semibold">Get Started</span>
            </Link>
          </div>
        </div>
      </div>
    </nav>
  );
}
