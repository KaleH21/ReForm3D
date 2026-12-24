import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { cleanup, render, screen } from '@testing-library/react';
import { afterEach, expect, test, vi } from 'vitest';
import { App } from './App';

function renderApp() {
  const client = new QueryClient({ defaultOptions: { queries: { retry: false } } });
  render(
    <QueryClientProvider client={client}>
      <App />
    </QueryClientProvider>,
  );
}

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

test('shows the server version once connected', async () => {
  vi.stubGlobal('fetch', async () => Response.json({ status: 'ok', version: '1.2.3' }));
  renderApp();
  expect(await screen.findByText('Đã kết nối. Phiên bản 1.2.3.')).toBeTruthy();
});

test('offers a retry when the server is down', async () => {
  vi.stubGlobal('fetch', async () => new Response(null, { status: 502 }));
  renderApp();
  expect(await screen.findByRole('button', { name: 'Thử lại' })).toBeTruthy();
});
