export interface CEISAResponse {
  id: string;
  declaration_id: string;
  kode_respon: string;
  pesan_respon: string;
  nomor_daftar?: string;
  kode_jalur?: string;
  sppb_nomor?: string;
  raw_response: any;
  created_at: string;
}
