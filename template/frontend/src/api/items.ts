import { apiRequest } from './client';

export interface Item {
  id: string;
  name: string;
  description: string | null;
  created_at: string;
  updated_at: string;
}

export interface ItemPage {
  items: Item[];
  total: number;
  limit: number;
  offset: number;
}

export interface ItemInput {
  name: string;
  description: string | null;
}

export function listItems(limit = 100, offset = 0): Promise<ItemPage> {
  const params = new URLSearchParams({ limit: String(limit), offset: String(offset) });
  return apiRequest<ItemPage>(`/items?${params.toString()}`);
}

export function createItem(input: ItemInput): Promise<Item> {
  return apiRequest<Item>('/items', { method: 'POST', body: JSON.stringify(input) });
}

export function updateItem(id: string, input: ItemInput): Promise<Item> {
  return apiRequest<Item>(`/items/${encodeURIComponent(id)}`, {
    method: 'PUT',
    body: JSON.stringify(input),
  });
}

export function deleteItem(id: string): Promise<void> {
  return apiRequest<void>(`/items/${encodeURIComponent(id)}`, { method: 'DELETE' });
}
