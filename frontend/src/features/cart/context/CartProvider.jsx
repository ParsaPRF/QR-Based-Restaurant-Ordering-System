import {
  useEffect,
  useMemo,
  useReducer,
} from 'react'

import { CartContext } from './cartContext.js'

const STORAGE_KEY = 'qr-restaurant-cart'

function readStoredCart() {
  try {
    const stored = window.sessionStorage.getItem(STORAGE_KEY)

    if (!stored) {
      return []
    }

    const parsed = JSON.parse(stored)

    return Array.isArray(parsed) ? parsed : []
  } catch {
    return []
  }
}

function normalizeAddons(addons = []) {
  return addons
    .map((addon) => ({
      ...addon,
      addonId: String(addon.addonId),
      unitPrice: Number(addon.unitPrice),
      quantity: Number(addon.quantity),
    }))
    .sort((a, b) => a.addonId.localeCompare(b.addonId))
}

function hasSameConfiguration(first = [], second = []) {
  const normalize = (addons = []) =>
    addons
      .map((addon) => ({
        addonId: String(addon.addonId),
        quantity: Number(addon.quantity),
      }))
      .sort((a, b) => a.addonId.localeCompare(b.addonId))

  return (
    JSON.stringify(normalize(first)) ===
    JSON.stringify(normalize(second))
  )
}

function cartReducer(state, action) {
  switch (action.type) {
    case 'ADD_ITEM': {
      const existingItem = state.find(
        (item) =>
          item.menuItemId === action.item.menuItemId &&
          hasSameConfiguration(item.addons, action.item.addons),
      )

      if (existingItem) {
        return state.map((item) =>
          item.lineId === existingItem.lineId
            ? {
                ...item,
                quantity: item.quantity + action.item.quantity,
              }
            : item,
        )
      }

      return [...state, action.item]
    }

    case 'UPDATE_ITEM': {
      const currentItem = state.find(
        (item) => item.lineId === action.lineId,
      )

      if (!currentItem) {
        return state
      }

      const duplicateItem = state.find(
        (item) =>
          item.lineId !== action.lineId &&
          item.menuItemId === action.item.menuItemId &&
          hasSameConfiguration(item.addons, action.item.addons),
      )

      if (duplicateItem) {
        return state
          .filter((item) => item.lineId !== action.lineId)
          .map((item) =>
            item.lineId === duplicateItem.lineId
              ? {
                  ...item,
                  quantity: item.quantity + action.item.quantity,
                }
              : item,
          )
      }

      return state.map((item) =>
        item.lineId === action.lineId
          ? {
              ...action.item,
              lineId: action.lineId,
            }
          : item,
      )
    }

    case 'UPDATE_QUANTITY':
      return state
        .map((item) =>
          item.lineId === action.lineId
            ? { ...item, quantity: action.quantity }
            : item,
        )
        .filter((item) => item.quantity > 0)

    case 'REMOVE_ITEM':
      return state.filter(
        (item) => item.lineId !== action.lineId,
      )

    case 'CLEAR_CART':
      return []

    default:
      return state
  }
}

export function CartProvider({ children }) {
  const [items, dispatch] = useReducer(
    cartReducer,
    undefined,
    readStoredCart,
  )

  useEffect(() => {
    try {
      window.sessionStorage.setItem(
        STORAGE_KEY,
        JSON.stringify(items),
      )
    } catch {
      // Cart remains available in memory when storage is unavailable.
    }
  }, [items])

  const value = useMemo(
    () => ({
      items,

      itemCount: items.reduce(
        (total, item) => total + item.quantity,
        0,
      ),

      addItem(item) {
        const addons = normalizeAddons(item.addons)

        const lineId =
          globalThis.crypto?.randomUUID?.() ??
          `${Date.now()}-${Math.random().toString(36).slice(2)}`

        dispatch({
          type: 'ADD_ITEM',
          item: {
            ...item,
            lineId,
            addons,
          },
        })
      },

      updateItem(lineId, item) {
        dispatch({
          type: 'UPDATE_ITEM',
          lineId,
          item: {
            ...item,
            addons: normalizeAddons(item.addons),
          },
        })
      },

      updateItemQuantity(lineId, quantity) {
        dispatch({
          type: 'UPDATE_QUANTITY',
          lineId,
          quantity,
        })
      },

      removeItem(lineId) {
        dispatch({
          type: 'REMOVE_ITEM',
          lineId,
        })
      },

      clearCart() {
        dispatch({ type: 'CLEAR_CART' })
      },
    }),
    [items],
  )

  return (
    <CartContext.Provider value={value}>
      {children}
    </CartContext.Provider>
  )
}