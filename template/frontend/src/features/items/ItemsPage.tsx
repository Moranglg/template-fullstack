import { useCallback, useEffect, useState } from 'react';

import {
  createItem,
  deleteItem,
  type Item,
  type ItemInput,
  listItems,
  updateItem,
} from '../../api/items';
import { ItemForm } from './ItemForm';

function describeError(error: unknown): string {
  return error instanceof Error ? error.message : String(error);
}

export function ItemsPage() {
  const [items, setItems] = useState<Item[]>([]);
  const [total, setTotal] = useState(0);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [editingId, setEditingId] = useState<string | null>(null);

  const refresh = useCallback(async () => {
    try {
      const page = await listItems();
      setItems(page.items);
      setTotal(page.total);
      setError(null);
    } catch (e) {
      setError(describeError(e));
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void refresh();
  }, [refresh]);

  async function run(action: () => Promise<unknown>): Promise<boolean> {
    try {
      await action();
      await refresh();
      return true;
    } catch (e) {
      setError(describeError(e));
      return false;
    }
  }

  const handleCreate = (input: ItemInput) => run(() => createItem(input));

  async function handleUpdate(id: string, input: ItemInput): Promise<boolean> {
    const ok = await run(() => updateItem(id, input));
    if (ok) {
      setEditingId(null);
    }
    return ok;
  }

  function handleDelete(item: Item) {
    if (window.confirm(`Supprimer « ${item.name} » ?`)) {
      void run(() => deleteItem(item.id));
    }
  }

  return (
    <section>
      <h2>
        Items <span className="count">({total})</span>
      </h2>

      <ItemForm submitLabel="Ajouter" onSubmit={handleCreate} />

      {error && (
        <p className="error" role="alert">
          {error}
        </p>
      )}

      {loading ? (
        <p>Chargement…</p>
      ) : items.length === 0 ? (
        <p className="empty">Aucun item pour l'instant.</p>
      ) : (
        <ul className="items">
          {items.map((item) => (
            <li key={item.id}>
              {editingId === item.id ? (
                <ItemForm
                  initial={{ name: item.name, description: item.description }}
                  submitLabel="Enregistrer"
                  onSubmit={(input) => handleUpdate(item.id, input)}
                  onCancel={() => setEditingId(null)}
                />
              ) : (
                <>
                  <div className="item-text">
                    <strong>{item.name}</strong>
                    {item.description && <span>{item.description}</span>}
                  </div>
                  <div className="actions">
                    <button
                      type="button"
                      className="secondary"
                      onClick={() => setEditingId(item.id)}
                    >
                      Modifier
                    </button>
                    <button type="button" className="danger" onClick={() => handleDelete(item)}>
                      Supprimer
                    </button>
                  </div>
                </>
              )}
            </li>
          ))}
        </ul>
      )}
    </section>
  );
}
