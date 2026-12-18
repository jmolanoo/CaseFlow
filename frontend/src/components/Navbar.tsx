import React, { useEffect, useRef, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Bell, CheckCheck, KeyRound, LogOut } from 'lucide-react';
import { AnimatePresence } from 'framer-motion';
import { ThemeSelector } from './ThemeSelector';
import { CaseFlowLogo } from './CaseFlowLogo';
import { ChangePasswordModal } from './ChangePasswordModal';
import { api, AIStatus, NotificationItem, ThemeMode, User } from '../api';

interface NavbarProps {
  currentTheme: ThemeMode;
  onThemeChange: (theme: ThemeMode) => void;
  user: User | null;
  aiStatus: AIStatus | null;
  onOpenAuth: (tab: 'login' | 'register') => void;
  onLogout: () => void;
  onLogoClick?: () => void;
}

export const Navbar: React.FC<NavbarProps> = ({
  currentTheme,
  onThemeChange,
  user,
  onOpenAuth,
  onLogout,
  onLogoClick,
}) => {
  const navigate = useNavigate();
  const [openNotifs, setOpenNotifs] = useState(false);
  const [showChangePwd, setShowChangePwd] = useState(false);
  const [unreadCount, setUnreadCount] = useState(0);
  const [notifications, setNotifications] = useState<NotificationItem[]>([]);
  const panelRef = useRef<HTMLDivElement>(null);

  const loadNotifications = async () => {
    if (!user) return;
    try {
      const res = await api.getNotifications();
      setUnreadCount(res.unread_count);
      setNotifications(res.items);
    } catch {
      // silent
    }
  };

  useEffect(() => {
    if (!user) {
      setUnreadCount(0);
      setNotifications([]);
      return;
    }
    loadNotifications();
    const timer = setInterval(loadNotifications, 30000);
    return () => clearInterval(timer);
  }, [user]);

  useEffect(() => {
    const handleClickOutside = (e: MouseEvent) => {
      if (panelRef.current && !panelRef.current.contains(e.target as Node)) {
        setOpenNotifs(false);
      }
    };
    if (openNotifs) {
      document.addEventListener('mousedown', handleClickOutside);
    }
    return () => document.removeEventListener('mousedown', handleClickOutside);
  }, [openNotifs]);

  const handleOpenNotification = async (item: NotificationItem) => {
    if (!item.is_read) {
      await api.markNotificationRead(item.id).catch(() => {});
      setUnreadCount((c) => Math.max(0, c - 1));
      setNotifications((prev) => prev.map((n) => (n.id === item.id ? { ...n, is_read: true } : n)));
    }
    setOpenNotifs(false);
    if (item.desk_slug && item.ticket_code) {
      navigate(`/desks/${item.desk_slug}/tickets/${item.ticket_code}`);
    } else if (item.desk_slug) {
      navigate(`/desks/${item.desk_slug}`);
    }
  };

  const handleMarkAll = async () => {
    await api.markAllNotificationsRead().catch(() => {});
    setUnreadCount(0);
    setNotifications((prev) => prev.map((n) => ({ ...n, is_read: true })));
  };

  return (
    <header className="sticky top-0 z-30 backdrop-blur-md bg-canvas/90 border-b border-hairline transition-colors">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between">
        <CaseFlowLogo
          size="sm"
          showTagline
          taglineStyle="cursive"
          onClick={onLogoClick}
        />

        <div className="flex items-center gap-3 sm:gap-4">
          <ThemeSelector currentTheme={currentTheme} onThemeChange={onThemeChange} />

          {user ? (
            <div className="flex items-center gap-3 pl-3 border-l border-hairline">
              {/* Notifications Bell */}
              <div className="relative" ref={panelRef}>
                <button
                  type="button"
                  onClick={() => {
                    const next = !openNotifs;
                    setOpenNotifs(next);
                    if (next) loadNotifications();
                  }}
                  className="relative p-2 rounded-full text-secondary hover:text-primary hover:bg-surface border border-transparent hover:border-hairline cursor-pointer transition-all"
                  title="Notificaciones"
                  aria-label="Notificaciones"
                >
                  <Bell className="w-4 h-4" />
                  {unreadCount > 0 && (
                    <span className="absolute -top-0.5 -right-0.5 min-w-[16px] h-4 px-1 rounded-full bg-rose-500 text-white text-[10px] font-bold flex items-center justify-center">
                      {unreadCount > 9 ? '9+' : unreadCount}
                    </span>
                  )}
                </button>

                {openNotifs && (
                  <div className="absolute right-0 mt-2 w-80 sm:w-96 rounded-2xl border border-hairline bg-surface shadow-2xl overflow-hidden z-50">
                    <div className="px-4 py-3 border-b border-hairline bg-canvas flex items-center justify-between">
                      <span className="text-xs font-bold text-primary">Notificaciones ({unreadCount})</span>
                      {unreadCount > 0 && (
                        <button
                          type="button"
                          onClick={handleMarkAll}
                          className="text-[11px] font-semibold text-rose-500 hover:underline flex items-center gap-1 cursor-pointer"
                        >
                          <CheckCheck className="w-3.5 h-3.5" />
                          Marcar todo leído
                        </button>
                      )}
                    </div>
                    <div className="max-h-80 overflow-y-auto divide-y divide-hairline">
                      {notifications.length === 0 ? (
                        <div className="p-6 text-center text-xs text-secondary">
                          No tienes notificaciones recientes.
                        </div>
                      ) : (
                        notifications.map((n) => (
                          <button
                            key={n.id}
                            type="button"
                            onClick={() => handleOpenNotification(n)}
                            className={`w-full text-left px-4 py-3 hover:bg-canvas transition-colors cursor-pointer space-y-1 ${
                              !n.is_read ? 'bg-rose-500/5' : ''
                            }`}
                          >
                            <div className="flex items-center justify-between gap-2">
                              <span className="text-xs font-bold text-primary flex items-center gap-1.5">
                                {!n.is_read && <span className="w-2 h-2 rounded-full bg-rose-500 shrink-0" />}
                                {n.title}
                              </span>
                              <span className="text-[10px] text-secondary shrink-0">
                                {new Date(n.created_at).toLocaleDateString([], { month: 'short', day: 'numeric' })}
                              </span>
                            </div>
                            <p className="text-[11px] text-secondary line-clamp-2">{n.message}</p>
                          </button>
                        ))
                      )}
                    </div>
                  </div>
                )}
              </div>

              <div className="flex items-center gap-2.5">
                <div className="w-8 h-8 rounded-full bg-surface border border-hairline flex items-center justify-center text-primary text-xs font-semibold shadow-sm">
                  {user.full_name.charAt(0).toUpperCase()}
                </div>
                <div className="hidden sm:block text-left">
                  <div className="text-xs font-semibold text-primary leading-tight">{user.full_name}</div>
                  <div className="text-[10px] text-secondary leading-tight">{user.email}</div>
                </div>
              </div>
              <button
                type="button"
                onClick={() => setShowChangePwd(true)}
                className="p-2 rounded-full text-secondary hover:text-primary hover:bg-surface border border-transparent hover:border-hairline cursor-pointer transition-all duration-200 hover:scale-105 active:scale-95"
                title="Cambiar Contraseña"
                aria-label="Cambiar Contraseña"
              >
                <KeyRound className="w-4 h-4" />
              </button>
              <button
                type="button"
                onClick={onLogout}
                className="p-2 rounded-full text-secondary hover:text-rose-500 hover:bg-surface border border-transparent hover:border-hairline cursor-pointer transition-all duration-200 hover:scale-105 active:scale-95"
                title="Cerrar Sesión"
              >
                <LogOut className="w-4 h-4" />
              </button>
            </div>
          ) : (
            <div className="flex items-center gap-2.5">
              <button
                type="button"
                onClick={() => onOpenAuth('login')}
                className="craft-btn-secondary text-xs rounded-full"
              >
                Iniciar Sesión
              </button>
              <button
                type="button"
                onClick={() => onOpenAuth('register')}
                className="craft-btn-primary text-xs rounded-full"
              >
                Registrarse
              </button>
            </div>
          )}
        </div>
      </div>

      <AnimatePresence>
        {showChangePwd && user && (
          <ChangePasswordModal user={user} onClose={() => setShowChangePwd(false)} />
        )}
      </AnimatePresence>
    </header>
  );
};
