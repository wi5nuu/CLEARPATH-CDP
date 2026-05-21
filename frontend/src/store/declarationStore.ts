import { create } from 'zustand';

interface DeclarationState {
  declarations: any[];
  setDeclarations: (decls: any[]) => void;
}

export const useDeclarationStore = create<DeclarationState>((set) => ({
  declarations: [],
  setDeclarations: (decls) => set({ declarations: decls }),
}));
