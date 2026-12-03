export interface Block {
  id: string;
  pillar: string;
  title: string;
  content: Record<string, any>;
  status: string;
  ai_generated?: boolean;
  version: number;
}

export interface AlertItem {
  id: string;
  severity: string;
  message: string;
  pillar?: string;
}

export interface Maturity {
  score: number;
  pillars: Record<string, { total: number; filled: number; score: number }>;
  module: string;
  blocks: Block[];
}

export interface Question {
  qid: string;
  module: string;
  pillar: string;
  type: string;
  field: string;
  block_id: string;
  title: string;
  placeholder?: string;
}

export interface Project {
  id: string;
  name: string;
  module: string;
  brief: string;
  client_name: string;
  maturity_score: number;
  blocks: Block[];
  answers: Record<string, any>;
  alerts: AlertItem[];
  share_token?: string | null;
  share_mode?: string | null;
}

export interface User {
  id: string;
  email: string;
  name: string;
}
