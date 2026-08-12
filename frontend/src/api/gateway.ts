import client from './client';

export interface ChatMessage {
  role: string;
  content: string;
}

export interface ChatRequestPayload {
  model: string;
  messages: ChatMessage[];
  endpoint?: string;
}

export interface TokenUsage {
  prompt_tokens: number;
  completion_tokens: number;
  total_tokens: number;
}

export interface ChatResponse {
  id: string;
  model: string;
  provider: string;
  content: string;
  usage: TokenUsage;
  latency_ms: number;
  estimated_cost: number;
}

export const sendChatRequest = async (payload: ChatRequestPayload): Promise<ChatResponse> => {
  const { data } = await client.post<ChatResponse>('/chat', payload);
  return data;
};
