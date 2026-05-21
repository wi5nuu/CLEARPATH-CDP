import api from './api';

export const documentService = {
  upload: async (file: File) => {
    const formData = new FormData();
    formData.append('file', file);
    formData.append('type', 'UNKNOWN');
    const response = await api.post('/documents/', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    });
    return response.data;
  },
  
  startOCR: async (id: string) => {
    const response = await api.post(`/ocr/process/${id}`);
    return response.data;
  },
  
  getResult: async (id: string) => {
    const response = await api.get(`/ocr/result/${id}`);
    return response.data;
  }
};
