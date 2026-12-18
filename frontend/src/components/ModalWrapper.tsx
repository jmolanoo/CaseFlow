import React, { useEffect } from 'react';
import { motion } from 'framer-motion';

interface ModalWrapperProps {
  onClose: () => void;
  maxWidthClass?: string;
  children: React.ReactNode;
  ariaLabel?: string;
  className?: string;
}

export const ModalWrapper: React.FC<ModalWrapperProps> = ({
  onClose,
  maxWidthClass = 'max-w-lg',
  children,
  ariaLabel = 'Diálogo',
  className = '',
}) => {
  useEffect(() => {
    const onKeyDown = (e: KeyboardEvent) => {
      if (e.key === 'Escape') {
        onClose();
      }
    };
    window.addEventListener('keydown', onKeyDown);
    return () => window.removeEventListener('keydown', onKeyDown);
  }, [onClose]);

  return (
    <motion.div
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      exit={{ opacity: 0 }}
      transition={{ duration: 0.18 }}
      onClick={onClose}
      className="fixed inset-0 z-[100] flex items-center justify-center p-4 bg-black/75 backdrop-blur-md"
    >
      <motion.div
        role="dialog"
        aria-modal="true"
        aria-label={ariaLabel}
        initial={{ opacity: 0, scale: 0.95, y: 14 }}
        animate={{ opacity: 1, scale: 1, y: 0 }}
        exit={{ opacity: 0, scale: 0.95, y: 14 }}
        transition={{ type: 'spring', duration: 0.28, bounce: 0.14 }}
        onClick={(e) => e.stopPropagation()}
        className={`relative w-full ${maxWidthClass} rounded-3xl border border-hairline bg-surface shadow-2xl transition-all ${className}`}
      >
        {children}
      </motion.div>
    </motion.div>
  );
};
