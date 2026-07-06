import React from 'react';

export const Footer: React.FC = () => {
  return (
    <footer className="bg-surface/85 border-t border-surface-container mt-auto font-sans">
      <div className="flex flex-col md:flex-row justify-between items-center py-8 px-4 md:px-10 w-full max-w-[800px] mx-auto gap-6">
        <div className="flex flex-col md:flex-row items-center gap-4 text-center md:text-left">
          <span className="font-title-md text-on-surface font-extrabold text-sm">SmartSale AI</span>
          <span className="hidden md:block w-1.5 h-1.5 rounded-full bg-on-surface-variant opacity-30"></span>
          <span className="text-label-md text-xs text-on-surface-variant opacity-70">
            © 2024 Invisible Intelligence. All rights reserved.
          </span>
        </div>
        <div className="flex gap-6 text-xs font-semibold">
          <a className="text-on-surface-variant hover:text-primary transition-colors" href="#">Privacy Policy</a>
          <a className="text-on-surface-variant hover:text-primary transition-colors" href="#">Terms of Use</a>
          <a className="text-on-surface-variant hover:text-primary transition-colors" href="#">Support Center</a>
        </div>
      </div>
    </footer>
  );
};
