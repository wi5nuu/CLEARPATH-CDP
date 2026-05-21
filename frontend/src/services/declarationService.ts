import api from './api';

export const declarationService = {
  submitToCeisa: async (id: string) => {
    const response = await api.post(`/declarations/submit/${id}`);
    return response.data;
  }
};
