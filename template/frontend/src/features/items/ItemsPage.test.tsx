import { fireEvent, render, screen } from '@testing-library/react';
import { beforeEach, describe, expect, it, vi } from 'vitest';

import { createItem, deleteItem, type Item, listItems } from '../../api/items';
import { ItemsPage } from './ItemsPage';

// Le composant ne connaît que src/api : c'est ce module qu'on remplace, pas fetch.
vi.mock('../../api/items', () => ({
  listItems: vi.fn(),
  createItem: vi.fn(),
  updateItem: vi.fn(),
  deleteItem: vi.fn(),
}));

const clavier: Item = {
  id: 'item-1',
  name: 'Clavier',
  description: 'mécanique',
  created_at: '2026-01-01T00:00:00Z',
  updated_at: '2026-01-01T00:00:00Z',
};

function page(items: Item[]) {
  return { items, total: items.length, limit: 100, offset: 0 };
}

describe('ItemsPage', () => {
  beforeEach(() => {
    vi.mocked(listItems).mockResolvedValue(page([clavier]));
  });

  it('affiche les items renvoyés par l’API', async () => {
    render(<ItemsPage />);

    expect(await screen.findByText('Clavier')).toBeTruthy();
    expect(screen.getByText('mécanique')).toBeTruthy();
    expect(screen.getByText('(1)')).toBeTruthy();
  });

  it('crée un item puis recharge la liste', async () => {
    vi.mocked(listItems).mockResolvedValueOnce(page([]));
    vi.mocked(createItem).mockResolvedValue(clavier);
    render(<ItemsPage />);
    await screen.findByText("Aucun item pour l'instant.");

    fireEvent.change(screen.getByLabelText('Nom'), { target: { value: '  Clavier ' } });
    fireEvent.click(screen.getByRole('button', { name: 'Ajouter' }));

    expect(await screen.findByText('Clavier')).toBeTruthy();
    expect(createItem).toHaveBeenCalledWith({ name: 'Clavier', description: null });
  });

  it('affiche l’erreur renvoyée par l’API', async () => {
    vi.mocked(listItems).mockRejectedValue(new Error('Service indisponible'));
    render(<ItemsPage />);

    expect((await screen.findByRole('alert')).textContent).toBe('Service indisponible');
  });

  it('demande confirmation avant de supprimer', async () => {
    const confirm = vi.spyOn(window, 'confirm').mockReturnValue(false);
    render(<ItemsPage />);

    fireEvent.click(await screen.findByRole('button', { name: 'Supprimer' }));

    expect(confirm).toHaveBeenCalledWith('Supprimer « Clavier » ?');
    expect(deleteItem).not.toHaveBeenCalled();
  });
});
