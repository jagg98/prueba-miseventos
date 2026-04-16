import { create } from 'zustand';

/**
 * Estado global de UI transversal (no negocio): disponibilidad percibida del API.
 */
export interface UiStoreState {
  apiReachable: boolean;
  setApiReachable: (value: boolean) => void;
}

export const useUiStore = create<UiStoreState>((set) => ({
  apiReachable: true,
  setApiReachable: (value) => set({ apiReachable: value }),
}));
