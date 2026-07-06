# Gói đặc tả — HomeView (Trang chủ SmartSale AI Minimalist UI)

> Tạo: 2026-07-06 · Giai đoạn: 1  
> **Nguồn tham chiếu duy nhất cho thay đổi này.**  
> Không triển khai bất kỳ nội dung nào không được viết ở đây. Các điểm chưa rõ → Open Issues.

---

## 1. Bối cảnh / Mục đích
Màn hình trang chủ hiển thị giao diện tối giản phiên bản sáng (Light Mode - Minimalist UI) của công cụ săn sale và đề xuất mã giảm giá thông minh SmartSale AI. Người dùng nhập link sản phẩm Shopee, hệ thống AI tự động quét các mã giảm giá và hoàn tiền tốt nhất hiện có, đồng thời đưa ra các thẻ giảm giá tối ưu kèm lời khuyên mua sắm cụ thể.

---

## 2. Phạm vi

### Trong phạm vi
- **Cấu trúc Layout chính**:
  - Hai đốm màu nền khuếch tán cố định (`blob-1` xanh dương nhạt ở góc trên bên phải, `blob-2` đỏ cam ở góc dưới bên trái) tạo độ sâu.
  - Khung giao diện chính với độ rộng tối đa giới hạn ở `800px` (`max-w-[800px]`) căn giữa.
- **Thanh Tìm Kiếm / Link Shopee ( Shopee Link Input )**:
  - Trạng thái hiển thị link mặc định kèm icon robot `smart_toy` và nút "Đổi link".
  - Trạng thái chỉnh sửa: cho phép người dùng thay đổi link sản phẩm Shopee trực tiếp, có hai nút "Xác nhận" và "Hủy".
- **Lưới mã giảm giá (Coupon Cards Grid)**:
  - **Voucher 1 (Khuyên dùng)**: Thẻ nổi bật có bóng đổ đỏ cam (`premium-glow`), nhãn "Khuyên dùng", mã giảm `-50k` gradient đỏ cam Shopee, nhãn xác thực `AI_VERIFIED_24`, nhãn hạn dùng `Sắp hết hạn` và nút tương tác "Dùng ngay" / "ĐÃ ÁP DỤNG".
  - **Voucher 2 (ShopeePay)**: Thẻ thanh toán ShopeePay, vòng tròn giảm `-15%`, mã `PAY15OFF` và nút tương tác "Lưu mã" / "Đã lưu".
  - **Voucher 3 (Freeship)**: Thẻ miễn phí vận chuyển, giảm `-20k`, mã `FREESHIP20` và nút tương tác "Lưu mã" / "Đã lưu".
- **Khu vực lời khuyên AI (AI Advice Section)**:
  - Khối hiển thị phân tích mua sắm bo góc tròn lớn với icon bóng đèn, ba dấu chấm nhấp nháy động (`animate-bounce`) và văn bản phân tích chi tiết.
- **Header & Footer tối giản**:
  - Header: Logo dạng văn bản `SmartSale AI` kèm chấm tròn màu xanh dương nhấp nháy, các mục điều hướng (Tìm kiếm, Ưu đãi, Lịch sử) có hiệu ứng gạch chân co giãn (`nav-item`), khu vực hiển thị Ví Hoàn Tiền (`120.000đ`) và icon avatar tài khoản.
  - Footer: Thương hiệu `SmartSale AI`, thông tin bản quyền và các liên kết phụ (Privacy Policy, Terms of Use, Support Center).
  - Tự động quét dữ liệu từ https://pub2.accesstrade.vn/campaign-v2: mỗi 1 giờ thực hiện quét 1 lần để lấy dữ liệu mới nhất lưu vào database. Ưu tiên các mã giảm giá có hạn sử dụng < 7 ngày.
  - Tự động lấy url các sàn thương mại điện tử (Shopee, Lazada, Tiki) từ tên shop mà người dùng nhập vào. Ưu tiên lấy link có gắn affiliate id của tôi (nếu có)
  - Xây dựng cơ chế để khi người dùng nhập tên shop hoặc link sản phẩm, hệ thống sẽ tự động tìm kiếm và hiển thị các mã giảm giá phù hợp với sản phẩm đó. Ưu tiên hiển thị các mã giảm giá có hạn sử dụng < 7 ngày, nếu có nhiều mã thì hiển thị tất cả, nếu không có thì hiển thị "Không tìm thấy mã giảm giá nào phù hợp với sản phẩm này" 
  - Sử dụng RAG để tích hợp tìm kiếm và sử dụng AI Geremi để search và gợi ý các mã giảm giá chuẩn

### Ngoài phạm vi
- Các logic chi tiết kết nối cơ sở dữ liệu thật cho lịch sử tìm kiếm và chi tiết tài khoản ví.
- Logic thanh toán thật trên hệ thống Shopee ngoài việc hiển thị giao diện giả lập trạng thái lưu mã.

---

## 3. Thuật ngữ

| #  | Thuật ngữ | Định nghĩa |
|----|-----------|------------|
| 1  | [HomeView.tsx](file:///d:/GAU/SmartBuy/src/features/home/HomeView.tsx) | Component trang chủ hiển thị toàn bộ layout kết quả quét mã và lời khuyên AI. |
| 2  | [Header.tsx](file:///d:/GAU/SmartBuy/src/components/Header.tsx) | Thanh điều hướng trên cùng dạng mờ trong suốt, hiển thị Logo, menu và ví tiền. |
| 3  | [Footer.tsx](file:///d:/GAU/SmartBuy/src/components/Footer.tsx) | Chân trang tối giản chế độ sáng của hệ thống. |
| 4  | bg-blob | Các tệp nền dạng vòng tròn mờ ảo khuếch tán nằm ở các góc màn hình để tăng tính thẩm mỹ. |
| 5  | shopeeLink | Biến state lưu trữ link sản phẩm Shopee hiện tại hiển thị trong thanh nhập. |
| 6  | appliedVoucher | Trạng thái xác định xem voucher "Khuyên dùng" đã được người dùng áp dụng hay chưa. |
| 7  | savedVouchers | Bản đồ state lưu trữ danh sách các voucher đã lưu thành công (`Record<number, boolean>`). |

---

## 4. Hiện trạng / Trạng thái mục tiêu

| #  | Khía cạnh | Hiện trạng | Trạng thái mục tiêu |
|----|-----------|------------|---------------------|
| 1  | Trang chủ | Sử dụng giao diện tối (Dark Mode) kiểu cũ với banner và vouchers cuộn ngang. | Chuyển đổi sang giao diện sáng tối giản (Light Mode Minimalist UI) với các thẻ voucher đổ bóng và đốm màu khuếch tán nền sang trọng. |
| 2  | Điều hướng | Sử dụng cấu trúc thanh điều hướng cũ màu đỏ của SmartBuy. | Chuyển sang thanh điều hướng kính mờ mỏng 80px với ví hoàn tiền và gạch chân co giãn. |

---

## 5. Chi tiết đặc tả

### 5.1 Cấu trúc Layout Tổng quát
- **Nền trang**: Màu nền sáng `#f9f9ff` trên thẻ `body`.
- **Đốm màu nền**:
  - `blob-1`: Màu `#50d9fe`, kích thước 600px, vị trí `top: -100px; right: -100px;`, độ mờ `blur(80px)`, opacity `0.15`.
  - `blob-2`: Màu `#ff6433`, kích thước 500px, vị trí `bottom: -50px; left: -50px;`, độ mờ `blur(80px)`, opacity `0.15`.
- **Z-Index**: Đốm màu nền được cấu hình `z-index: -1`, wrapper chính của ứng dụng không có màu nền đục để tránh che mất các đốm màu khuếch tán này.

---

### 5.2 Hộp Nhập Link & Tìm Kiếm
- **Trạng thái đọc (Read-only State)**:
  - Hiển thị giá trị link Shopee hiện tại. Font chữ in nghiêng (`italic`).
  - Ô input có thuộc tính `readonly`. Khi click vào ô hoặc nút "Đổi link" bên phải sẽ chuyển sang trạng thái chỉnh sửa.
  - Hiệu ứng đổ bóng phát sáng xanh dương nhạt (`ai-glow`) bao quanh hộp.
- **Trạng thái chỉnh sửa (Edit State)**:
  - Ô input cho phép nhập văn bản trực tiếp.
  - Phía phải hiển thị 2 nút:
    - "Xác nhận": Cập nhật link mới vào state và quay lại trạng thái đọc.
    - "Hủy": Hủy bỏ các chỉnh sửa tạm thời, khôi phục link cũ và quay lại trạng thái đọc.

---

### 5.3 Danh Sách Mã Giảm Giá & Các Tương Tác
- **Khối Vouchers**: Hiển thị theo cột dọc (flex-col) gồm 3 voucher chính:
  1. **Voucher Khuyên dùng**:
     - Viền xung quanh dày 2px màu xanh dương nhạt (`border-2 border-secondary-container`).
     - Đổ bóng cam đỏ mịn màng (`premium-glow`).
     - Nút hành động: Mặc định hiển thị "Dùng ngay" (nền màu đỏ cam `bg-primary`). Khi click sẽ đổi sang màu xanh lá cây `bg-[#10B981]` và chữ đổi thành "ĐÃ ÁP DỤNG". Bấm lại lần nữa để khôi phục.
  2. **Voucher ShopeePay**:
     - Thẻ trắng trong suốt (`bg-surface-container-lowest/80`), viền mờ.
     - Vòng tròn `-15%` màu đỏ nhạt làm tiêu điểm bên trái.
     - Nút hành động: "Lưu mã" (viền đỏ `border-primary` chữ đỏ). Khi click sẽ đổi sang nền xanh lá cây và chữ "Đã lưu".
  3. **Voucher Freeship**:
     - Thẻ trắng trong suốt, vòng tròn `-20k` màu xanh ngọc bên trái.
     - Nút hành động: Tương tác tương tự Voucher ShopeePay.

---

### 5.4 Lời Khuyên Từ AI
- **Giao diện**: Nền thẻ màu xanh dương nhạt siêu nhạt (`bg-secondary-container/5`), viền 2px xanh dương mờ (`border-2 border-secondary-container/30`).
- **Hình trang trí**: Biểu tượng robot khổng lồ nằm ẩn ở góc phải dưới dạng mờ ảo (`opacity-5`).
- **Hiệu ứng động**:
  - Icon bóng đèn nằm trong khối màu xanh da trời có vòng bảo vệ bên ngoài.
  - Chữ "SmartSale AI" đi kèm ba dấu chấm chuyển động nhấp nháy tuần tự (`animate-bounce` với delay trễ pha `0.2s` và `0.4s`) giả lập trạng thái trợ lý đang suy nghĩ.

---

## 6. Yêu cầu phi chức năng

| #  | Danh mục | Yêu cầu |
|----|----------|---------|
| 1  | Responsive | <ul><li>Trên màn hình di động, menu điều hướng ở Header sẽ ẩn đi (`hidden md:flex`), Ví tiền ẩn đi trên màn hình siêu nhỏ (`hidden sm:flex`).</li><li>Các thẻ voucher tự động co giãn theo chiều dọc trên di động và xếp ngang trên máy tính nếu cần.</li></ul> |
| 2  | Hiệu năng | Hiệu ứng chuyển trạng thái lưu mã và đổi link phản hồi tức thì dưới 10ms, không gây hiện tượng giật lag trang. |
| 3  | Thẩm mỹ UI/UX | Hiệu ứng Blur kính mờ mượt mà, độ tương phản văn bản cao đảm bảo khả năng đọc tốt trên cả môi trường sáng yếu. |

---

## 7. Tiêu chí chấp nhận

| #  | ID | Mô tả | Loại kiểm thử |
|----|----|-------|---------------|
| 1  | AC-HOME-1/v2 | Trang chủ hiển thị đúng 2 đốm màu nền khuếch tán xanh dương (phía trên phải) và đỏ cam (phía dưới trái). | E2E |
| 2  | AC-HOME-2/v2 | Click vào ô link hoặc nút "Đổi link" → Chuyển sang dạng form nhập liệu chỉnh sửa. Nhập link mới bấm "Xác nhận" → Cập nhật link thành công. | E2E |
| 3  | AC-HOME-3/v2 | Click nút "Dùng ngay" trên voucher Khuyên dùng → Nút chuyển sang trạng thái màu xanh lá hiển thị "ĐÃ ÁP DỤNG" và ngược lại. | E2E |
| 4  | AC-HOME-4/v2 | Click nút "Lưu mã" trên voucher ShopeePay/Freeship → Nút đổi sang màu xanh lá hiển thị "Đã lưu" và ngược lại. | E2E |
| 5  | AC-HOME-5/v2 | Khối Lời khuyên AI hiển thị đúng icon bóng đèn, ba dấu chấm nhấp nháy động và văn bản phân tích tối ưu. | E2E |

---

## 8. Ví dụ

### Các luồng bình thường
1. **Duyệt kết quả**: Người dùng truy cập trang chủ, thấy link sản phẩm mẫu đang được quét, hệ thống liệt kê 3 voucher thích hợp nhất kèm lời khuyên AI chi tiết bên dưới.
2. **Thay đổi link sản phẩm**: Người dùng bấm "Đổi link", nhập link một đôi giày đá bóng khác trên Shopee rồi bấm "Xác nhận", ô tìm kiếm hiển thị link mới.
3. **Áp dụng voucher thành công**: Bấm nút "Dùng ngay" của voucher 50k, nút đổi sang màu xanh lá xác nhận đã áp dụng thành công vào đơn hàng.

---

## 9. Wireframe ASCII

### Layout Minimalist UI (Chế độ Sáng)
```text
+--------------------------------------------------------------+
| [SmartSale AI] .           [Tìm kiếm] [Ưu đãi]  [Ví: 120.000đ]  | (Header h-20)
+--------------------------------------------------------------+
|   (blob-1 xanh dương nhạt ẩn góc trên phải)                  |
|                                                              |
|   +------------------------------------------------------+   |
|   | [smart_toy] https://shopee.vn/giay-the-thao...  [Đổi link] |   | (Link Input Box)
|   +------------------------------------------------------+   |
|                                                              |
|   Đã tìm thấy 5 mã giảm giá tốt nhất                         |
|   Hệ thống AI vừa quét qua 100+ mã khả dụng...               |
|                                                              |
|   +------------------------------------------------------+   |
|   | -50k | Mã giảm giá trực tiếp            [ DÙNG NGAY ] |   | (Voucher 1 - Khuyên dùng)
|   +------------------------------------------------------+   |
|   | -15% | Ưu đãi thanh toán ShopeePay        [ Lưu mã ] |   | (Voucher 2)
|   +------------------------------------------------------+   |
|   | -20k | Mã miễn phí vận chuyển             [ Lưu mã ] |   | (Voucher 3)
|   +------------------------------------------------------+   |
|                                                              |
|   +------------------------------------------------------+   |
|   | [💡] Lời khuyên từ SmartSale AI ...                   |   | (AI Advice Section)
|   +------------------------------------------------------+   |
|                                                              |
|   (blob-2 đỏ cam ẩn góc dưới trái)                           |
+--------------------------------------------------------------+
| SmartSale AI | © 2024 Invisible Intelligence  [Privacy] ... | (Footer)
+--------------------------------------------------------------+
```

---

## 10. Bảng truy vết

| #  | AC | Màn hình/Component | State / Props ảnh hưởng | Loại kiểm thử |
|----|----|--------------|-------------------------|---------------|
| 1  | AC-HOME-1/v2 | [App.tsx](file:///d:/GAU/SmartBuy/src/App.tsx) | Nền trong suốt & background blobs | E2E |
| 2  | AC-HOME-2/v2 | [HomeView.tsx](file:///d:/GAU/SmartBuy/src/features/home/HomeView.tsx) | `shopeeLink`, `isEditingLink` | E2E |
| 3  | AC-HOME-3/v2 | [HomeView.tsx](file:///d:/GAU/SmartBuy/src/features/home/HomeView.tsx) | `appliedVoucher` | E2E |
| 4  | AC-HOME-4/v2 | [HomeView.tsx](file:///d:/GAU/SmartBuy/src/features/home/HomeView.tsx) | `savedVouchers` | E2E |
| 5  | AC-HOME-5/v2 | [HomeView.tsx](file:///d:/GAU/SmartBuy/src/features/home/HomeView.tsx) | Khối lời khuyên AI | E2E |
