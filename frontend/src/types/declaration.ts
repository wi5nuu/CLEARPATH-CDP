export type DeclarationStatus = 'DRAFT' | 'SUBMITTING' | 'APPROVED_GREEN' | 'APPROVED_YELLOW' | 'APPROVED_RED' | 'REJECTED';

export interface Declaration {
  id: string;
  user_id: string;
  nomor_aju: string;
  kode_dokumen: string;
  status: DeclarationStatus;
  payload: any;
  created_at: string;
  updated_at: string;
  responses?: any[]; // For frontend convenience
}
