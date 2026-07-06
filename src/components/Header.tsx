import React from 'react';

interface HeaderProps {
  setSearchQuery: (query: string) => void;
}

export const Header: React.FC<HeaderProps> = ({ setSearchQuery }) => {
  return (
    <header className="fixed top-0 left-0 right-0 z-50 bg-surface/60 backdrop-blur-xl border-b border-surface-container">
      <div className="flex justify-between items-center px-4 md:px-10 py-2 w-full max-w-[800px] mx-auto h-20">
        <div className="flex items-center gap-2 group cursor-pointer" onClick={() => setSearchQuery('')}>
          <span className="font-title-md text-[20px] text-on-surface font-extrabold tracking-tight group-hover:text-primary transition-colors">SmartSale AI</span>
          <span className="w-2 h-2 rounded-full bg-secondary-container animate-pulse"></span>
        </div>
        <div className="flex items-center gap-8">
          <nav className="hidden md:flex gap-8 items-center font-label-md text-sm">
            <button className="nav-item relative text-primary font-bold cursor-pointer">Tìm kiếm</button>
            <button className="nav-item relative text-on-surface-variant hover:text-on-surface transition-colors cursor-pointer">Ưu đãi</button>
            <button className="nav-item relative text-on-surface-variant hover:text-on-surface transition-colors cursor-pointer">Lịch sử</button>
          </nav>
          <div className="flex items-center gap-5">
            <div className="hidden sm:flex items-center gap-2 font-label-md text-secondary bg-secondary/5 px-4 py-2 rounded-full border border-secondary/20 hover:bg-secondary/15 transition-all cursor-pointer">
              <span className="material-symbols-outlined text-[18px]">account_balance_wallet</span>
              <span className="font-bold text-sm">120.000đ</span>
            </div>
            <div className="w-10 h-10 rounded-full bg-surface-container-highest flex items-center justify-center cursor-pointer hover:ring-2 ring-primary/20 transition-all border border-outline-variant/30">
              <span className="material-symbols-outlined text-on-surface-variant text-[24px]">account_circle</span>
            </div>
          </div>
        </div>
      </div>
    </header>
  );
};
