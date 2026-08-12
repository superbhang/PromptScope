import { useMutation } from '@tanstack/react-query';
import { sendChatRequest, type ChatRequestPayload, type ChatResponse } from '../api/gateway';

export function useChatMutation() {
  return useMutation<ChatResponse, Error, ChatRequestPayload>({
    mutationFn: (payload: ChatRequestPayload) => sendChatRequest(payload),
  });
}
