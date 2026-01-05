export interface ContextData {
  erfarenheter: string[];
  referenser: string[];
  prioriterade_forslag: string[];
  regionala_exempel?: string[];
}

export interface GenerateRemissvarRequest {
  sou_text: string;
  context?: ContextData;
}

export interface GenerateRemissvarResponse {
  remissvar_text: string;
  metadata: {
    generated_at: string;
    model: string;
    char_count: number;
    context_provided: boolean;
  };
  validation_status?: any;
}

export interface ValidationItem {
  section: string;
  item: string;
  checked: boolean;
  comment?: string;
}

export interface ChecklistSection {
  name: string;
  items: {
    text: string;
    checked: boolean;
  }[];
}

export interface PDFUploadResponse {
  filename: string;
  text: string;
  metadata: any;
  char_count: number;
}

export interface RemissvarState {
  step: 'upload' | 'context' | 'generate' | 'preview' | 'validate' | 'export';
  souText: string;
  context: ContextData;
  remissvarText: string;
  isGenerating: boolean;
  error: string | null;
  metadata: any;
}
