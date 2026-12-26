import assert from 'node:assert/strict';
import { mkdir } from 'node:fs/promises';
import { dirname, join } from 'node:path';
import { chromium } from 'playwright-core';

const [url, front, back] = process.argv.slice(2);
const browser = await chromium.launch({
  args: [
    '--disable-webgl',
    '--disable-gpu',
    '--disable-background-networking',
    '--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1',
  ],
});
const page = await browser.newPage({
  viewport: { width: 1366, height: 768 },
  serviceWorkers: 'block',
});
const errors = [];
page.on('pageerror', (e) => errors.push(e.message));
page.setDefaultTimeout(12000);
await page.route('**/*', (route) => {
  if (new URL(route.request().url()).origin === new URL(url).origin) return route.continue();
  errors.push('external request');
  return route.abort();
});
const take = async (name) => {
  await page.evaluate(() => Promise.all(Array.from(document.images, (i) => i.decode())));
  assert.equal(
    await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth),
    true,
    name,
  );
  await page.screenshot({ path: `reports/ui/${name}.png` });
};
const button = (name) => page.getByRole('button', { name, exact: true });
try {
  await mkdir('reports/ui', { recursive: true });
  await page.goto(url);
  await page.getByRole('heading', { name: 'Dự án của tôi' }).waitFor();
  await button('Đồ vật').waitFor();
  await take('library-empty');
  for (const [width, height] of [
    [1440, 900],
    [1024, 768],
    [390, 844],
    [683, 384],
  ]) {
    await page.setViewportSize({ width, height });
    await take(`library-empty-${width}`);
  }
  await page.setViewportSize({ width: 1366, height: 768 });
  await button('Đồ vật').click();
  await page.getByLabel('Tên dự án').fill('Vòng đệm thử nghiệm');
  await take('create');
  await button('Chọn lại loại').click();
  await page.getByRole('dialog').getByRole('button', { name: 'Đồ vật' }).click();
  assert.equal(await page.getByLabel('Tên dự án').inputValue(), 'Vòng đệm thử nghiệm');
  await button('Tạo và nhập ảnh').click();
  await page.locator('input[type=file][multiple]').setInputFiles([front, back]);
  await page.getByText('Đã lưu 2 ảnh', { exact: true }).waitFor();
  await page.getByLabel('Mặt ảnh 2').selectOption('back');
  await page.getByText('Đã lưu 2 ảnh', { exact: true }).waitFor();
  await page.getByLabel('Vai trò ảnh 2').selectOption('texture');
  await page.getByText('Đã lưu 2 ảnh', { exact: true }).waitFor();
  await page.reload();
  await page.getByText('Đã lưu 2 ảnh', { exact: true }).waitFor();
  assert.equal(await page.getByLabel('Mặt ảnh 2').inputValue(), 'back');
  await take('sources');
  await page.setViewportSize({ width: 390, height: 844 });
  await take('sources-mobile');
  await page.setViewportSize({ width: 1366, height: 768 });
  await page
    .locator('input[type=file][multiple]')
    .setInputFiles({ name: 'invalid.png', mimeType: 'image/png', buffer: Buffer.from('invalid') });
  await button('Thử lại').waitFor();
  await take('source-error');
  await button('Bỏ qua').click();
  await button('Mở Studio').click();
  const ready = () => page.getByText('Đã lưu', { exact: true }).waitFor();
  const point = async (x, y) => {
    await page.getByLabel('X (px)', { exact: true }).fill(String(x));
    await page.getByLabel('Y (px)', { exact: true }).fill(String(y));
    await button('Đặt điểm').click();
  };
  await page.getByText('1 vùng · 1 lỗ').waitFor();
  await page.getByText(/Mặt sau · Ảnh 2/).waitFor();
  await page.getByLabel('Màu cạnh').fill('#ff8000');
  await ready();
  await point(80, 400);
  await point(720, 400);
  await page.getByLabel('Chiều dài chuẩn').fill('40,0');
  await button('Đặt tỷ lệ').click();
  await ready();
  await page.getByText('0,0625 mm/px').waitFor();
  await take('studio-measure');
  await button('Cọ xóa').click();
  await point(220, 400);
  await page.getByText('1 vùng · 2 lỗ').waitFor();
  await button('Hoàn tác').click();
  await page.getByText('1 vùng · 1 lỗ').waitFor();
  await button('Làm lại').click();
  await page.getByText('1 vùng · 2 lỗ').waitFor();
  await ready();
  await take('studio-mask');
  await page.reload();
  await page.getByText('1 vùng · 2 lỗ').waitFor();
  await page.getByText('0,0625 mm/px').waitFor();
  const exported = page.getByRole('link', { name: 'Tải GLB' });
  assert.equal(await page.getByLabel('Màu cạnh').inputValue(), '#ff8000');
  for (const thickness of [3, 6]) {
    const input = page.getByLabel('Độ dày (mm)');
    await input.fill(String(thickness));
    await input.press('Tab');
    await page.getByText('Đã lưu', { exact: true }).waitFor();
    assert.equal(await exported.count(), 0);
    await button('Dựng mô hình').press('Enter');
    await page.getByAltText('Xem thử CPU').waitFor();
    await exported.waitFor({ timeout: 30000 });
    if (thickness === 3) {
      await button('Mặt sau').press('Enter');
      await page.locator('img[data-angle="180,0"]').waitFor();
      const rear = await page.getByAltText('Xem thử CPU').evaluate(async (img) => {
        await img.decode();
        const canvas = document.createElement('canvas');
        canvas.width = canvas.height = 512;
        const ctx = canvas.getContext('2d');
        ctx.drawImage(img, 0, 0);
        return Array.from(ctx.getImageData(141, 142, 1, 1).data);
      });
      assert.deepEqual(rear, [30, 100, 200, 255]);
      await take('studio-back');
      await button('Phối cảnh').press('Enter');
      await page.locator('img[data-angle="35,25"]').waitFor();
      await take('studio-model');
      await button('Chia đôi').click();
      await take('studio-split');
    }
    const pending = page.waitForEvent('download');
    await exported.press('Enter');
    await (await pending).saveAs(join(dirname(back), `washer-${thickness}.glb`));
  }
  await page.reload();
  await exported.waitFor();
  await button('Mô hình').click();
  await page.getByAltText('Xem thử CPU').waitFor();
  for (const width of [1024, 390, 1366]) {
    await page.setViewportSize({ width, height: 768 });
    const orbit = button('Xoay bằng các phím mũi tên');
    await orbit.press('ArrowRight');
    await page.locator('img[data-angle="50,25"]').waitFor();
    await page.keyboard.press('Tab');
    assert.equal(
      await page.getByLabel('Zoom mô hình').evaluate((el) => el === document.activeElement),
      true,
    );
    await button('Phối cảnh').press('Enter');
    await page.locator('img[data-angle="35,25"]').waitFor();
    assert.equal(await page.getByLabel('Độ dày (mm)').inputValue(), '6');
    await take(`studio-model-${width}`);
  }
  await page.getByText('Phiên bản (2)').press('Enter');
  await button('Khôi phục #1 · 3 mm').press('Enter');
  await ready();
  await exported.waitFor();
  assert.equal(await page.getByLabel('Độ dày (mm)').inputValue(), '3');
  await button('Hoàn tác').press('Enter');
  await ready();
  assert.equal(await page.getByLabel('Độ dày (mm)').inputValue(), '6');
  await button('← Nguồn').click();
  await page.getByRole('link', { name: 'Dự án', exact: true }).click();
  await page.getByText('Vòng đệm thử nghiệm', { exact: true }).first().waitFor();
  await take('library');
  await page.getByTitle('Danh sách').click();
  await page.getByRole('table').waitFor();
  await take('library-list');
  await page.getByRole('link', { name: 'Tác vụ' }).click();
  await page.getByText('Hoàn tất').first().waitFor();
  await take('tasks');
  await page.getByRole('link', { name: 'Cài đặt' }).click();
  await page.getByText('Gói nâng cao').waitFor();
  await take('settings');
  await page.getByRole('link', { name: 'Dự án', exact: true }).click();
  await button('Tạo dự án').click();
  await page.getByRole('dialog').getByRole('button', { name: 'Đồ vật' }).click();
  await page.getByLabel('Tên dự án').fill('Tượng nhìn thẳng');
  await button('Tạo và nhập ảnh').click();
  const statue = await page.evaluate(() => {
    const c = document.createElement('canvas');
    c.width = 256;
    c.height = 256;
    const ctx = c.getContext('2d');
    ctx.fillStyle = '#254450';
    ctx.beginPath();
    ctx.ellipse(128, 70, 42, 54, 0, 0, Math.PI * 2);
    ctx.fill();
    ctx.fillRect(104, 110, 48, 52);
    ctx.beginPath();
    ctx.ellipse(128, 177, 90, 40, 0, 0, Math.PI * 2);
    ctx.fill();
    ctx.fillRect(70, 200, 116, 33);
    return c.toDataURL().split(',')[1];
  });
  await page.locator('input[type=file][multiple]').setInputFiles({
    name: 'bust.png',
    mimeType: 'image/png',
    buffer: Buffer.from(statue, 'base64'),
  });
  await page.getByText('Đã lưu 1 ảnh').waitFor();
  const choice = page.getByLabel('Dạng đồ vật');
  await choice.selectOption('volume');
  await page.getByText(/thiếu chiều sâu/).waitFor();
  assert.equal(await button('Mở Studio').count(), 0);
  await take('object-depth');
  await choice.selectOption('scan');
  await page.getByText(/Chưa thể quét/).waitFor();
  assert.equal(await page.getByText(/đã quét 360/i).count(), 0);
  await choice.selectOption('round');
  await page.getByText(/quai/).waitFor();
  await page.getByRole('link', { name: 'Dự án', exact: true }).click();
  await button('Tạo dự án').click();
  await page.getByRole('dialog').getByRole('button', { name: 'Đồ vật' }).click();
  await page.getByLabel('Tên dự án').fill('Hiệu chuẩn EXIF');
  await button('Tạo và nhập ảnh').click();
  await page.locator('input[type=file][multiple]').setInputFiles(process.argv[5]);
  await button('Mở Studio').click();
  await page.getByText(/^864 × 800 px/).waitFor();
  await page.getByText('Cắt ảnh', { exact: true }).click();
  for (const [name, value] of [
    ['Trái', 40],
    ['Trên', 30],
    ['Rộng', 720],
    ['Cao', 740],
  ]) {
    await page.getByLabel(name + ' (px)', { exact: true }).fill(String(value));
  }
  await button('Cắt theo khung').click();
  await page.getByText(/720 × 740 px/).waitFor();
  await ready();
  const cdp = await page.context().newCDPSession(page);
  await cdp.send('Emulation.setDeviceMetricsOverride', {
    width: 1366,
    height: 768,
    deviceScaleFactor: 2,
    mobile: false,
  });
  await page.reload();
  await page.getByText(/720 × 740 px/).waitFor();
  assert.equal(await page.evaluate(() => window.devicePixelRatio), 2);
  for (let i = 0; i < 4; i++) await page.getByTitle('Phóng to').click();
  await page.keyboard.down('Space');
  await page.locator('svg[role=application]').focus();
  await page.keyboard.up('Space');
  await page.keyboard.down('Space');
  await page.mouse.move(610, 390);
  await page.mouse.down();
  await page.mouse.move(627, 381);
  await page.mouse.up();
  await page.keyboard.up('Space');
  const rect = await page.locator('svg[role=application] image').first().boundingBox();
  assert(rect.width > 1100);
  const points = [
    [290, 380],
    [430, 370],
  ];
  for (const [x, y] of points) {
    await page.mouse.click(
      rect.x + ((x + 0.5) * rect.width) / 720,
      rect.y + ((y + 0.5) * rect.height) / 740,
    );
  }
  await page.getByLabel('Chiều dài chuẩn').fill('14');
  await page.route('**/draft', (r) => r.abort());
  await button('Đặt tỷ lệ').click();
  await button('Thử lại').waitFor();
  await page.unroute('**/draft');
  await button('Thử lại').click();
  await ready();
  const saved = await page.evaluate(async () =>
    (await fetch('/api/v1/projects/' + location.hash.split('/')[1])).json(),
  );
  const drift = saved.draft.scale.segment.map(([x, y], i) =>
    Math.hypot(x - points[i][0], y - points[i][1]),
  );
  assert(Math.max(...drift) <= 0.5);
  console.log('UX-01 pixel drift', drift);
  await take('studio-exif');
  assert.deepEqual(errors, []);
} finally {
  await browser.close();
}
