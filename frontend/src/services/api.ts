import axios from 'axios';
import type {
  GenerateRemissvarRequest,
  GenerateRemissvarResponse,
  PDFUploadResponse,
  ValidationItem,
  ChecklistSection,
  ContextData
} from '../types';

const API_BASE_URL = '/api/remissvar';

export const api = {
  // Fetch from URL (regeringen.se)
  fetchFromURL: async (url: string): Promise<PDFUploadResponse> => {
    const response = await axios.post<PDFUploadResponse>(
      `${API_BASE_URL}/fetch-url`,
      { url }
    );

    return response.data;
  },

  // Upload PDF and extract text
  uploadPDF: async (file: File): Promise<PDFUploadResponse> => {
    const formData = new FormData();
    formData.append('file', file);

    const response = await axios.post<PDFUploadResponse>(
      `${API_BASE_URL}/upload-pdf`,
      formData,
      {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      }
    );

    return response.data;
  },

  // Generate remissvar with AI
  generateRemissvar: async (
    request: GenerateRemissvarRequest
  ): Promise<GenerateRemissvarResponse> => {
    const response = await axios.post<GenerateRemissvarResponse>(
      `${API_BASE_URL}/generate`,
      request
    );

    return response.data;
  },

  // Get validation checklist
  getChecklist: async (): Promise<{ sections: ChecklistSection[]; total_items: number }> => {
    const response = await axios.get(`${API_BASE_URL}/checklist`);
    return response.data;
  },

  // Save validation results
  saveValidation: async (
    remissvarId: string,
    validationItems: ValidationItem[]
  ): Promise<any> => {
    const response = await axios.post(`${API_BASE_URL}/validate`, {
      remissvar_id: remissvarId,
      validation_items: validationItems,
    });

    return response.data;
  },

  // Export remissvar
  exportRemissvar: async (remissvarId: string, format: 'md' | 'docx'): Promise<Blob> => {
    const response = await axios.get(
      `${API_BASE_URL}/export/${remissvarId}?format=${format}`,
      {
        responseType: 'blob',
      }
    );

    return response.data;
  },

  // Export remissvar as DOCX with template formatting
  exportDOCX: async (data: {
    remissvar_text: string;
    sou_title: string;
    sou_number: string;
    department?: string;
    department_email?: string;
    er_beteckning?: string;
    datum?: string;
    arendebeteckning?: string;
  }): Promise<Blob> => {
    const response = await axios.post(
      `${API_BASE_URL}/export-docx`,
      data,
      {
        responseType: 'blob',
      }
    );

    return response.data;
  },

  // Get context template
  getContextTemplate: async (): Promise<ContextData> => {
    const response = await axios.get(`${API_BASE_URL}/context-template`);
    return response.data;
  },
};
