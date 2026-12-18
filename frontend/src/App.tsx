import React, { useEffect, useState } from 'react';
import { Navigate, Route, Routes, useNavigate, useParams, useSearchParams } from 'react-router-dom';
import { AnimatePresence } from 'framer-motion';
import { Navbar } from './components/Navbar';
import { LandingPage } from './components/LandingPage';
import { Dashboard } from './components/Dashboard';
import { WorkspaceView } from './components/WorkspaceView';
import { AuthModal } from './components/AuthModal';
import { CaseFlowIcon } from './components/CaseFlowLogo';
import { api, AIStatus, HelpDeskListItem, ThemeMode, User } from './api';

const JoinRedirectHandler: React.FC<{
  user: User | null;
  onOpenAuth: (tab: 'login' | 'register') => void;
}> = ({ user, onOpenAuth }) => {
  const { code } = useParams<{ code: string }>();
  const navigate = useNavigate();

  useEffect(() => {
    if (code) {
      sessionStorage.setItem('caseflow_pending_join', code);
      if (user) {
        navigate(`/dashboard?join=${encodeURIComponent(code)}`, { replace: true });
      } else {
        onOpenAuth('register');
        navigate('/', { replace: true });
      }
    }
  }, [code, user, navigate, onOpenAuth]);

  return null;
};

export const App: React.FC = () => {
  const navigate = useNavigate();
  const [searchParams] = useSearchParams();

  const [theme, setTheme] = useState<ThemeMode>(() => {
    const saved = localStorage.getItem('caseflow_theme');
    if (saved === 'light' || saved === 'dark' || saved === 'oled') return saved;
    return 'dark';
  });

  const [user, setUser] = useState<User | null>(null);
  const [aiStatus, setAIStatus] = useState<AIStatus | null>(null);
  const [authModal, setAuthModal] = useState<{ isOpen: boolean; tab: 'login' | 'register' }>({
    isOpen: false,
    tab: 'login',
  });
  const [initializing, setInitializing] = useState(true);

  useEffect(() => {
    const root = document.documentElement;
    root.classList.remove('dark', 'oled');
    if (theme === 'dark') {
      root.classList.add('dark');
    } else if (theme === 'oled') {
      root.classList.add('dark', 'oled');
    }
    localStorage.setItem('caseflow_theme', theme);
  }, [theme]);

  // Preserve ?join=code before authentication
  useEffect(() => {
    const joinParam = searchParams.get('join');
    if (joinParam) {
      sessionStorage.setItem('caseflow_pending_join', joinParam);
      if (!user && !initializing) {
        setAuthModal({ isOpen: true, tab: 'register' });
      }
    }
  }, [searchParams, user, initializing]);

  const checkSession = async () => {
    const token = localStorage.getItem('caseflow_token');
    if (!token) {
      setInitializing(false);
      return;
    }

    try {
      const userData = await api.getMe();
      setUser(userData);
      const aiData = await api.getAIStatus().catch(() => null);
      setAIStatus(aiData);
    } catch {
      localStorage.removeItem('caseflow_token');
      setUser(null);
      setAIStatus(null);
    } finally {
      setInitializing(false);
    }
  };

  useEffect(() => {
    checkSession();
  }, []);

  const handleLogout = () => {
    localStorage.removeItem('caseflow_token');
    setUser(null);
    setAIStatus(null);
    navigate('/');
  };

  const handleAuthSuccess = (loggedUser: User) => {
    setUser(loggedUser);
    setAuthModal({ isOpen: false, tab: 'login' });
    const pendingJoin = sessionStorage.getItem('caseflow_pending_join');
    if (pendingJoin) {
      navigate(`/dashboard?join=${encodeURIComponent(pendingJoin)}`);
    } else {
      navigate('/dashboard');
    }
  };

  if (initializing) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-canvas text-secondary text-xs">
        <div className="flex flex-col items-center gap-3">
          <CaseFlowIcon size={52} animated className="animate-pulse" />
          <span className="font-semibold tracking-wide text-primary">Iniciando CaseFlow...</span>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-canvas text-primary transition-colors duration-200">
      <Navbar
        currentTheme={theme}
        onThemeChange={setTheme}
        user={user}
        aiStatus={aiStatus}
        onOpenAuth={(tab) => setAuthModal({ isOpen: true, tab })}
        onLogout={handleLogout}
        onLogoClick={() => navigate(user ? '/dashboard' : '/')}
      />

      <main>
        <Routes>
          <Route
            path="/"
            element={
              user ? (
                <Navigate to="/dashboard" replace />
              ) : (
                <LandingPage onOpenAuth={(tab) => setAuthModal({ isOpen: true, tab })} />
              )
            }
          />
          <Route
            path="/join/:code"
            element={
              <JoinRedirectHandler
                user={user}
                onOpenAuth={(tab) => setAuthModal({ isOpen: true, tab })}
              />
            }
          />
          <Route
            path="/dashboard"
            element={
              user ? (
                <Dashboard
                  user={user}
                  onSelectDesk={(desk: HelpDeskListItem) => navigate(`/desks/${desk.slug}`)}
                />
              ) : (
                <Navigate to="/" replace />
              )
            }
          />
          <Route
            path="/desks/:slug"
            element={
              user ? (
                <WorkspaceView
                  currentUser={user}
                  onBackToDashboard={() => navigate('/dashboard')}
                />
              ) : (
                <Navigate to="/" replace />
              )
            }
          />
          <Route
            path="/desks/:slug/tickets/:ticketCode"
            element={
              user ? (
                <WorkspaceView
                  currentUser={user}
                  onBackToDashboard={() => navigate('/dashboard')}
                />
              ) : (
                <Navigate to="/" replace />
              )
            }
          />
          <Route
            path="/desks/:slug/:tab"
            element={
              user ? (
                <WorkspaceView
                  currentUser={user}
                  onBackToDashboard={() => navigate('/dashboard')}
                />
              ) : (
                <Navigate to="/" replace />
              )
            }
          />
          <Route path="*" element={<Navigate to={user ? '/dashboard' : '/'} replace />} />
        </Routes>
      </main>

      <AnimatePresence>
        {authModal.isOpen && (
          <AuthModal
            initialTab={authModal.tab}
            onClose={() => setAuthModal({ ...authModal, isOpen: false })}
            onSuccess={handleAuthSuccess}
          />
        )}
      </AnimatePresence>
    </div>
  );
};

export default App;
