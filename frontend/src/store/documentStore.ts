import { create } from 'zustand';

interface DocumentState {
  documents: any[];
  setDocuments: (docs: any[]) => void;
}

export const useDocumentStore = create<DocumentState>((set) => ({
  documents: [],
  setDocuments: (docs) => set({ documents: docs }),
}));
