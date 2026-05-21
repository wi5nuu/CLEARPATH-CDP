export type DocumentStatus = 'UPLOADED' | 'OCR_PROCESSING' | 'OCR_COMPLETE' | 'OCR_FAILED';

export interface Document {
  id: string;
  filename: string;
  document_type: string;
  status: DocumentStatus;
  user_id: string;
  created_at: string;
  updated_at: string;
}

export interface OCRResult {
  id: string;
  document_id: string;
  parsed_data: Record<string, any>;
  confidence_scores: Record<string, number>;
  status: string;
  created_at: string;
  updated_at: string;
}
