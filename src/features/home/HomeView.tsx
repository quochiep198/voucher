import React, { useState, useEffect, useCallback } from 'react';

interface Coupon {
  id: string;
  code: string;
  discount: string;
  description: string;
  minOrder: number | null;
  maxDiscount: number | null;
  expiryDate: string;
  daysLeft: number;
  platform: string;
  shopName: string | null;
  shopUrl: string | null;
  affiliateUrl: string | null;
}

const BACKEND_URL = 'http://localhost:8000';

interface HomeViewProps {
  searchQuery?: string;
}

export const HomeView: React.FC<HomeViewProps> = ({ searchQuery = '' }) => {
  // Interactive States
  const [shopeeLink, setShopeeLink] = useState('https://shopee.vn/giay-the-thao-nam-nu-chat-luong-cao');
  const [isEditingLink, setIsEditingLink] = useState(false);
  const [linkInput, setLinkInput] = useState(shopeeLink);

  // Dynamic API States
  const [coupons, setCoupons] = useState<Coupon[]>([]);
  const [advice, setAdvice] = useState<string>('');
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  // States for coupon save/use buttons interaction
  const [appliedVouchers, setAppliedVouchers] = useState<Record<string, boolean>>({});
  const [savedVouchers, setSavedVouchers] = useState<Record<string, boolean>>({});

  const fetchCoupons = useCallback(async (queryParam: string) => {
    setIsLoading(true);
    setError(null);
    try {
      const response = await fetch(`${BACKEND_URL}/api/coupons/search?query=${encodeURIComponent(queryParam)}`);
      if (!response.ok) {
        throw new Error('Không thể kết nối đến hệ thống Backend');
      }
      const data = await response.json();
      setCoupons(data.coupons || []);
      setAdvice(data.advice || '');
    } catch (err: any) {
      console.error(err);
      setError('Đã xảy ra lỗi khi tìm kiếm mã giảm giá. Đang hiển thị dữ liệu dự phòng.');
      // Graceful fallback to mock data if backend fails
      setCoupons([
        {
          id: '1',
          code: 'GIAM50K',
          discount: '50k',
          description: 'Áp dụng cho đơn hàng từ 250k. Toàn bộ các sản phẩm trong gian hàng hiện tại.',
          minOrder: 250000,
          maxDiscount: 50000,
          expiryDate: new Date(Date.now() + 3 * 24 * 60 * 60 * 1000).toISOString(),
          daysLeft: 3,
          platform: 'SHOPEE',
          shopName: 'giay-the-thao-nam-nu-chat-luong-cao',
          shopUrl: 'https://shopee.vn/giay-the-thao-nam-nu-chat-luong-cao',
          affiliateUrl: null
        },
        {
          id: '2',
          code: 'PAY15OFF',
          discount: '15%',
          description: 'Giảm tối đa 30k cho người dùng mới kích hoạt ví ShopeePay trong tháng này.',
          minOrder: 0,
          maxDiscount: 30000,
          expiryDate: new Date(Date.now() + 5 * 24 * 60 * 60 * 1000).toISOString(),
          daysLeft: 5,
          platform: 'SHOPEE',
          shopName: 'giay-the-thao-nam-nu-chat-luong-cao',
          shopUrl: 'https://shopee.vn/giay-the-thao-nam-nu-chat-luong-cao',
          affiliateUrl: null
        },
        {
          id: '3',
          code: 'FREESHIP20',
          discount: '20k',
          description: 'Áp dụng cho mọi hình thức thanh toán. Hạn sử dụng còn 2 ngày.',
          minOrder: 0,
          maxDiscount: 20000,
          expiryDate: new Date(Date.now() + 2 * 24 * 60 * 60 * 1000).toISOString(),
          daysLeft: 2,
          platform: 'SHOPEE',
          shopName: null,
          shopUrl: null,
          affiliateUrl: null
        }
      ]);
      setAdvice('Mã giảm 50k sắp hết hạn trong 2 giờ tới, hãy sử dụng ngay cho đơn hàng trên 200k để đạt mức giảm tối ưu nhất. Sản phẩm của bạn hiện có giá 275k, hoàn toàn phù hợp!');
    } finally {
      setIsLoading(false);
    }
  }, []);

  // Fetch coupons when searchQuery or shopeeLink changes
  useEffect(() => {
    if (searchQuery) {
      setShopeeLink(searchQuery);
      setLinkInput(searchQuery);
      fetchCoupons(searchQuery);
    } else {
      fetchCoupons(shopeeLink);
    }
  }, [searchQuery, fetchCoupons, shopeeLink]);

  const handleLinkChange = (e: React.FormEvent) => {
    e.preventDefault();
    const cleanLink = linkInput.trim();
    if (cleanLink) {
      setShopeeLink(cleanLink);
      setIsEditingLink(false);
      fetchCoupons(cleanLink);
    }
  };

  const handleUseVoucher = (id: string, url: string | null) => {
    setAppliedVouchers((prev) => ({
      ...prev,
      [id]: !prev[id]
    }));
    if (url) {
      window.open(url, '_blank', 'noopener,noreferrer');
    }
  };

  const handleSaveVoucher = (id: string, url: string | null) => {
    setSavedVouchers((prev) => ({
      ...prev,
      [id]: !prev[id]
    }));
    if (url) {
      window.open(url, '_blank', 'noopener,noreferrer');
    }
  };

  // Helper to format discount value style
  const renderDiscountValue = (discount: string) => {
    if (discount.startsWith('-')) return discount;
    return `-${discount}`;
  };

  // Helper to determine platform gradient class
  const getPlatformGradient = (platform: string) => {
    const plat = platform.toUpperCase();
    if (plat === 'SHOPEE') return 'shopee-gradient';
    if (plat === 'LAZADA') return 'bg-gradient-to-tr from-[#0f146d] to-[#ff6433]';
    return 'bg-gradient-to-tr from-[#00677d] to-[#50d9fe]'; // Tiki
  };

  return (
    <div className="w-full">
      {/* Compact Search Bar / Query Recap */}
      <div className="mb-14">
        {isEditingLink ? (
          <form onSubmit={handleLinkChange} className="relative w-full group">
            <div className="absolute inset-y-0 left-6 flex items-center pointer-events-none">
              <span className="material-symbols-outlined text-secondary scale-110">smart_toy</span>
            </div>
            <input 
              value={linkInput}
              onChange={(e) => setLinkInput(e.target.value)}
              className="w-full bg-surface-container-lowest border border-outline-variant focus:border-secondary-container focus:ring-0 rounded-full py-5 pl-16 pr-32 text-body-md font-body-md shadow-sm transition-all ai-glow outline-none text-on-surface"
              placeholder="Nhập tên shop hoặc link sản phẩm (Shopee, Lazada, Tiki)..."
              type="text"
              autoFocus
            />
            <div className="absolute inset-y-0 right-3 flex items-center gap-2">
              <button 
                type="submit"
                className="bg-[#10B981] text-white px-6 py-2.5 rounded-full text-label-sm font-bold hover:brightness-110 active:scale-95 transition-all btn-glow cursor-pointer"
              >
                Xác nhận
              </button>
              <button 
                type="button"
                onClick={() => setIsEditingLink(false)}
                className="bg-gray-200 text-gray-700 px-4 py-2.5 rounded-full text-label-sm font-bold hover:bg-gray-300 active:scale-95 transition-all cursor-pointer"
              >
                Hủy
              </button>
            </div>
          </form>
        ) : (
          <div className="relative w-full group">
            <div className="absolute inset-y-0 left-6 flex items-center pointer-events-none">
              <span className="material-symbols-outlined text-secondary scale-110">smart_toy</span>
            </div>
            <input 
              className="w-full bg-surface-container-lowest border border-outline-variant focus:border-secondary-container focus:ring-0 rounded-full py-5 pl-16 pr-32 text-body-md font-body-md shadow-sm transition-all ai-glow group-hover:shadow-md italic text-on-surface cursor-pointer outline-none" 
              readOnly 
              onClick={() => {
                setLinkInput(shopeeLink);
                setIsEditingLink(true);
              }}
              type="text" 
              value={shopeeLink}
            />
            <div className="absolute inset-y-0 right-3 flex items-center">
              <button 
                onClick={() => {
                  setLinkInput(shopeeLink);
                  setIsEditingLink(true);
                }}
                className="bg-secondary-container text-on-secondary-container px-6 py-2.5 rounded-full text-label-sm font-bold hover:brightness-110 active:scale-95 transition-all btn-glow cursor-pointer"
              >
                Đổi link
              </button>
            </div>
          </div>
        )}
      </div>

      {/* Error Message if API fails */}
      {error && (
        <div className="mb-6 p-4 bg-amber-50 border border-amber-200 text-amber-800 rounded-xl text-sm flex items-center gap-3">
          <span className="material-symbols-outlined text-amber-600">warning</span>
          <span>{error}</span>
        </div>
      )}

      {/* Headline */}
      <div className="mb-12 text-center md:text-left">
        <h1 className="font-headline-lg-mobile md:font-headline-lg text-[24px] md:text-[32px] text-on-surface mb-3 tracking-tight font-extrabold leading-tight">
          {isLoading ? (
            <span>Đang tìm kiếm mã giảm giá...</span>
          ) : coupons.length > 0 ? (
            <>
              Đã tìm thấy <span className="text-primary underline decoration-primary/20 underline-offset-4">{coupons.length} mã giảm giá</span> tốt nhất
            </>
          ) : (
            <span>Không tìm thấy mã giảm giá nào phù hợp với sản phẩm này</span>
          )}
        </h1>
        <p className="text-on-surface-variant font-body-md text-[#5b403b] text-base">
          {isLoading 
            ? 'Trợ lý AI đang phân tích dữ liệu chiến dịch từ AccessTrade...'
            : coupons.length > 0 
              ? 'Hệ thống AI vừa quét qua 100+ mã khả dụng để tối ưu hóa giỏ hàng cho bạn.'
              : 'Hãy thử tìm kiếm với link sản phẩm khác hoặc tên shop khác nhé.'
          }
        </p>
      </div>

      {/* Loading Skeleton */}
      {isLoading && (
        <div className="space-y-6 mb-16 animate-pulse">
          <div className="h-40 bg-surface-container-highest rounded-2xl"></div>
          <div className="h-32 bg-surface-container-highest rounded-2xl"></div>
          <div className="h-32 bg-surface-container-highest rounded-2xl"></div>
        </div>
      )}

      {/* Coupon Cards Grid */}
      {!isLoading && coupons.length > 0 && (
        <div className="grid grid-cols-1 gap-8 mb-16">
          {coupons.map((coupon, index) => {
            const isFeatured = index === 0; // First coupon is featured (Khuyên dùng)
            const targetUrl = coupon.affiliateUrl || coupon.shopUrl || shopeeLink;
            
            if (isFeatured) {
              return (
                <div key={coupon.id} className="glass-card rounded-2xl p-8 flex flex-col md:flex-row gap-8 items-center border-2 border-secondary-container premium-glow relative group overflow-hidden">
                  <div className="absolute -top-1 -right-1">
                    <div className="bg-secondary-container text-on-secondary-container px-6 py-2 rounded-bl-2xl text-[11px] font-extrabold uppercase tracking-widest shadow-sm">
                      Khuyên dùng
                    </div>
                  </div>
                  <div className={`w-28 h-28 rounded-2xl ${getPlatformGradient(coupon.platform)} flex flex-col items-center justify-center text-white flex-shrink-0 shadow-lg transform group-hover:rotate-3 transition-transform`}>
                    <span className="font-display-lg text-3xl font-extrabold">
                      {renderDiscountValue(coupon.discount)}
                    </span>
                    <span className="text-[10px] font-bold uppercase opacity-80">{coupon.platform}</span>
                  </div>
                  <div className="flex-grow text-center md:text-left">
                    <h3 className="font-headline-lg-mobile text-[22px] text-on-surface mb-2 font-bold">
                      {coupon.shopName ? `Cửa hàng: ${coupon.shopName}` : 'Mã giảm giá trực tiếp'}
                    </h3>
                    <p className="text-on-surface-variant text-body-md mb-5 leading-relaxed text-sm">
                      {coupon.description}
                    </p>
                    <div className="flex flex-wrap justify-center md:justify-start gap-3">
                      <div className="flex items-center gap-2 px-4 py-2 bg-secondary-container/10 rounded-full border border-secondary-container/30">
                        <span className="material-symbols-outlined text-[16px] text-secondary">verified</span>
                        <span className="text-[12px] font-bold text-secondary uppercase tracking-wider">AI_VERIFIED_{coupon.code}</span>
                      </div>
                      {coupon.daysLeft <= 7 && (
                        <span className="px-4 py-2 bg-error-container/20 text-error font-bold rounded-full text-[12px] flex items-center gap-1.5">
                          <span className="w-1.5 h-1.5 rounded-full bg-error animate-pulse"></span>
                          Hạn còn {coupon.daysLeft} ngày
                        </span>
                      )}
                    </div>
                  </div>
                  <div className="w-full md:w-auto">
                    <button 
                      onClick={() => handleUseVoucher(coupon.id, targetUrl)}
                      className={`w-full md:w-auto px-10 py-4 rounded-full font-bold text-label-md hover:scale-105 active:scale-95 transition-all shadow-xl cursor-pointer ${
                        appliedVouchers[coupon.id] 
                          ? 'bg-[#10B981] text-white shadow-emerald-500/20' 
                          : 'bg-primary text-on-primary shadow-primary/30 hover:brightness-110'
                      }`}
                    >
                      {appliedVouchers[coupon.id] ? 'ĐÃ ÁP DỤNG' : 'Dùng ngay'}
                    </button>
                  </div>
                </div>
              );
            }

            // Normal Coupon Cards
            return (
              <div key={coupon.id} className="bg-surface-container-lowest/80 rounded-2xl p-7 flex flex-col md:flex-row gap-8 items-center border border-outline-variant hover:border-outline hover:shadow-xl transition-all group">
                <div className={`w-24 h-24 rounded-full bg-primary/5 flex items-center justify-center text-primary flex-shrink-0 group-hover:bg-primary/10 transition-colors`}>
                  <span className="font-display-lg text-2xl font-black">
                    {renderDiscountValue(coupon.discount)}
                  </span>
                </div>
                <div className="flex-grow text-center md:text-left">
                  <h3 className="font-title-md text-[20px] text-on-surface mb-2 font-bold">
                    {coupon.platform} - {coupon.code}
                  </h3>
                  <p className="text-on-surface-variant text-label-md mb-5 text-[#5b403b] text-sm">
                    {coupon.description}
                  </p>
                  <div className="flex flex-wrap justify-center md:justify-start gap-2">
                    <span className="px-4 py-1.5 bg-surface-container-high rounded-full text-[11px] font-bold text-tertiary border border-outline-variant">
                      {coupon.code}
                    </span>
                    {coupon.daysLeft <= 7 && (
                      <span className="px-3 py-1.5 bg-error-container/10 text-error font-semibold rounded-full text-[11px]">
                        Hạn còn {coupon.daysLeft} ngày
                      </span>
                    )}
                  </div>
                </div>
                <div className="w-full md:w-auto">
                  <button 
                    onClick={() => handleSaveVoucher(coupon.id, targetUrl)}
                    className={`w-full md:w-auto px-10 py-3.5 rounded-full font-bold text-label-md transition-all active:scale-95 cursor-pointer border-2 ${
                      savedVouchers[coupon.id]
                        ? 'bg-[#10B981] border-[#10B981] text-white'
                        : 'border-primary text-primary hover:bg-primary hover:text-white'
                    }`}
                  >
                    {savedVouchers[coupon.id] ? 'Đã lưu' : 'Lưu mã'}
                  </button>
                </div>
              </div>
            );
          })}
        </div>
      )}

      {/* AI Advice Section */}
      {!isLoading && coupons.length > 0 && advice && (
        <div className="mt-16 p-10 bg-secondary-container/5 rounded-[2rem] border-2 border-secondary-container/30 backdrop-blur-lg relative overflow-hidden group">
          <div className="absolute -top-10 -right-10 opacity-5 group-hover:opacity-10 transition-opacity">
            <span className="material-symbols-outlined text-[200px]" style={{ fontVariationSettings: "'FILL' 1" }}>smart_toy</span>
          </div>
          <div className="relative z-10 flex flex-col md:flex-row items-start gap-8">
            <div className="bg-[#50d9fe] text-on-secondary-container p-4 rounded-2xl shadow-lg ring-4 ring-[#50d9fe]/10">
              <span className="material-symbols-outlined block text-[32px]" style={{ fontVariationSettings: "'FILL' 1" }}>lightbulb</span>
            </div>
            <div className="flex-grow text-left">
              <div className="flex items-center gap-3 mb-3">
                <h4 className="font-headline-lg-mobile text-xl text-[#00677d] font-bold">Lời khuyên từ SmartSale AI</h4>
                <div className="flex gap-1">
                  <span className="w-1.5 h-1.5 bg-[#00677d] rounded-full animate-bounce" style={{ animationDelay: '0s' }}></span>
                  <span className="w-1.5 h-1.5 bg-[#00677d] rounded-full animate-bounce" style={{ animationDelay: '0.2s' }}></span>
                  <span className="w-1.5 h-1.5 bg-[#00677d] rounded-full animate-bounce" style={{ animationDelay: '0.4s' }}></span>
                </div>
              </div>
              <p className="text-on-surface text-body-lg leading-relaxed text-sm md:text-base">
                {advice}
              </p>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
