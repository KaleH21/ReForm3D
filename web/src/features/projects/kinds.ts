import type { Kind } from '../../shared/api/projects';
export const kinds: Kind[] = ['object', 'product', 'electronics', 'character'];
export const labels = {
  object: 'Đồ vật',
  product: 'Sản phẩm',
  electronics: 'Linh kiện điện tử',
  character: 'Nhân vật',
};
export const details = {
  object: [
    'Dựng khối từ đường viền, chỉnh lỗ và độ dày.',
    'Một ảnh trực diện',
    'Đặt vật trên nền tương phản. Chụp vuông góc để dựng khối từ đường viền. Mặt khuất sẽ được ước lượng.',
  ],
  product: [
    'Dựng thân chai, đổi nhãn và tạo biến thể.',
    'Ảnh sản phẩm và kích thước',
    'Chụp toàn bộ sản phẩm và nhãn riêng. Hiện có thể chuẩn bị ảnh, tính năng dựng sản phẩm đang phát triển.',
  ],
  electronics: [
    'Căn mặt bo, đặt lỗ và điểm nối dây.',
    'Ảnh mặt bo và một số đo',
    'Chụp thẳng từ trên và đánh dấu chân đầu tiên. Hiện có thể chuẩn bị ảnh, tính năng dựng bo đang phát triển.',
  ],
  character: [
    'Chỉnh vóc dáng, trang phục và chuyển động.',
    'Ảnh toàn thân có quyền sử dụng',
    'Chọn ảnh thấy rõ các khớp và toàn thân. Hiện có thể chuẩn bị ảnh, tính năng dựng nhân vật đang phát triển.',
  ],
};
