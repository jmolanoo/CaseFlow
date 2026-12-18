import React from 'react';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';

interface MarkdownContentProps {
  content: string;
  className?: string;
}

export const MarkdownContent: React.FC<MarkdownContentProps> = ({ content, className = '' }) => {
  return (
    <div className={`text-xs text-primary leading-relaxed space-y-2 break-words ${className}`}>
      <ReactMarkdown
        remarkPlugins={[remarkGfm]}
        components={{
          h1: ({ children }) => <h1 className="text-base font-extrabold text-primary mt-2 mb-1">{children}</h1>,
          h2: ({ children }) => <h2 className="text-sm font-bold text-primary mt-3 mb-1 border-b border-hairline pb-1">{children}</h2>,
          h3: ({ children }) => <h3 className="text-xs font-bold text-rose-500 mt-2 mb-1">{children}</h3>,
          p: ({ children }) => <p className="leading-relaxed">{children}</p>,
          ul: ({ children }) => <ul className="list-disc pl-5 space-y-1">{children}</ul>,
          ol: ({ children }) => <ol className="list-decimal pl-5 space-y-1">{children}</ol>,
          li: ({ children }) => <li className="leading-relaxed">{children}</li>,
          strong: ({ children }) => <strong className="font-bold text-primary">{children}</strong>,
          blockquote: ({ children }) => (
            <blockquote className="border-l-2 border-rose-500/50 pl-3 py-0.5 text-secondary italic bg-surface/60 rounded-r-lg">
              {children}
            </blockquote>
          ),
          code: ({ children }) => (
            <code className="font-mono text-[11px] px-1.5 py-0.5 rounded bg-surface border border-hairline text-rose-500">
              {children}
            </code>
          ),
          pre: ({ children }) => (
            <pre className="font-mono text-[11px] p-3 rounded-xl bg-surface border border-hairline overflow-x-auto">
              {children}
            </pre>
          ),
          hr: () => <hr className="border-hairline my-2" />,
        }}
      >
        {content}
      </ReactMarkdown>
    </div>
  );
};
